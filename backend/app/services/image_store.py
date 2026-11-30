"""Ad images in GridFS bucket `images` and attaching them to DRAFT campaigns (spec 07 §7)."""

from bson import ObjectId
from bson.errors import InvalidId
from gridfs import AsyncGridFSBucket
from pymongo import ReturnDocument

from app.clock import Clock
from app.config import Settings
from app.domain.ad_campaign import missing_fields
from app.domain.ad_states import AdState
from app.domain.media import ImageRejected, check_instagram_image, check_linkedin_image
from app.domain.platform_specs import get_spec
from app.errors import AppError, NotFound
from app.media.images import (
    ImageGenerationFailed,
    ImageGenerator,
    build_prompt,
    normalize_image,
    target_size_for_platform,
)
from app.services.ad_campaigns import get_platform_ad, require_editable

BUCKET = "images"


class ImageInvalid(AppError):
    status, code = 422, "IMAGE_REJECTED"


async def store_image(
    db, data: bytes, *, user_id, campaign_id, source: str, prompt: str, content_type: str, filename: str
) -> str:
    metadata = {
        "user_id": user_id,
        "campaign_id": campaign_id,
        "source": source,
        "prompt": prompt,
        "content_type": content_type,
    }
    bucket = AsyncGridFSBucket(db, bucket_name=BUCKET)
    return str(await bucket.upload_from_stream(filename, data, metadata=metadata))


async def owned_image(db, image_id: str, user_id) -> dict:
    try:
        oid = ObjectId(image_id)
    except (InvalidId, TypeError):
        raise NotFound("Image not found") from None
    file = await db[f"{BUCKET}.files"].find_one({"_id": oid, "metadata.user_id": user_id})
    if file is None:
        raise NotFound("Image not found")
    return file


async def load_image(db, image_id: str, user_id) -> tuple[bytes, str]:
    file = await owned_image(db, image_id, user_id)
    stream = await AsyncGridFSBucket(db, bucket_name=BUCKET).open_download_stream(file["_id"])
    return await stream.read(), file["metadata"]["content_type"]


class ImageInUse(AppError):
    status, code = 409, "IMAGE_IN_USE"


async def list_images(db, user_id) -> list[dict]:
    cursor = db[f"{BUCKET}.files"].find({"metadata.user_id": user_id}).sort([("uploadDate", -1), ("_id", -1)])
    files = [f async for f in cursor]
    camp_ids = []
    for f in files:
        cid = f.get("metadata", {}).get("campaign_id")
        if cid:
            try:
                camp_ids.append(ObjectId(cid) if isinstance(cid, str) else cid)
            except Exception:
                pass
    camp_map = {}
    if camp_ids:
        camps = await db.campaigns.find({"_id": {"$in": camp_ids}}, {"title": 1}).to_list(len(camp_ids))
        camp_map = {str(c["_id"]): c.get("title", "") for c in camps}

    return [
        {
            "id": str(f["_id"]),
            "filename": f["filename"],
            "source": f["metadata"]["source"],
            "prompt": f["metadata"].get("prompt", ""),
            "created_at": f["uploadDate"].isoformat(),
            "source_campaign": camp_map.get(str(f["metadata"].get("campaign_id"))),
        }
        for f in files
    ]


async def delete_image(db, image_id: str, user_id) -> None:
    file = await owned_image(db, image_id, user_id)
    str_id = str(file["_id"])
    used = await db.campaigns.find_one(
        {
            "user_id": user_id,
            "$or": [
                {"image_id": str_id},
                {"platform_ads.instagram.image_id": str_id},
                {"platform_ads.facebook.image_id": str_id},
                {"platform_ads.linkedin.image_id": str_id},
            ],
        }
    )
    if used:
        raise ImageInUse("Cannot delete an image that is used by a campaign")
    bucket = AsyncGridFSBucket(db, bucket_name=BUCKET)
    await bucket.delete(file["_id"])


async def _attach_platform(
    db, campaign_id, image_id: str, *, platform: str, settings: Settings, clock: Clock, actor: str
) -> dict:
    fresh = await db.campaigns.find_one({"_id": campaign_id})
    if fresh is None:
        raise NotFound("Campaign not found")

    p_ads = dict(fresh.get("platform_ads") or {})
    ad = dict(get_platform_ad(fresh, platform))
    ad["image_id"] = image_id
    p_ads[platform] = ad

    changes = {f"platform_ads.{platform}.image_id": image_id}
    if platform == "instagram":
        changes["image_id"] = image_id

    simulated = {**fresh, "platform_ads": p_ads}
    if platform == "instagram":
        simulated["image_id"] = image_id
    simulated["missing_fields"] = missing_fields(simulated)
    changes["missing_fields"] = simulated["missing_fields"]
    changes["updated_at"] = clock.now()

    updated = await db.campaigns.find_one_and_update(
        {"_id": campaign_id, "status": AdState.DRAFT.value, "rev": fresh.get("rev", 0)},
        {"$set": changes, "$inc": {"rev": 1}},
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise AppError("The campaign was changed by another request; reload and try again")
    return updated


async def generate_campaign_image(
    db,
    campaign: dict,
    generator: ImageGenerator,
    *,
    extra: str = "",
    platform: str = "instagram",
    settings: Settings,
    clock: Clock,
) -> dict:
    require_editable(campaign)
    p_ad = get_platform_ad(campaign, platform)
    prompt_base = (
        p_ad.get("image_prompt") or campaign.get("image_prompt") or campaign.get("title") or "Product photo"
    )
    prompt = build_prompt(prompt_base, extra, platform=platform)

    ratio = p_ad.get("ratio")
    if not ratio:
        try:
            ratio = get_spec(platform).media.image.default_ratio
        except Exception:
            ratio = "4:5"
    target_size = target_size_for_platform(platform, ratio=ratio)

    try:
        raw_bytes = await generator.generate(prompt)
        data = normalize_image(raw_bytes, target_size=target_size, platform=platform)
    except ImageRejected as exc:
        raise ImageGenerationFailed(f"The image model returned an unusable image: {exc}") from exc

    image_id = await store_image(
        db,
        data,
        user_id=campaign["user_id"],
        campaign_id=campaign["_id"],
        source="generated",
        prompt=prompt,
        content_type="image/jpeg",
        filename=f"generated-{platform}-{campaign['_id']}.jpg",
    )
    return await _attach_platform(
        db, campaign["_id"], image_id, platform=platform, settings=settings, clock=clock, actor="agent"
    )


async def upload_campaign_image(
    db,
    campaign: dict,
    data: bytes,
    *,
    filename: str,
    platform: str = "instagram",
    settings: Settings,
    clock: Clock,
) -> dict:
    require_editable(campaign)
    try:
        if platform == "linkedin":
            check_linkedin_image(data)
        else:
            check_instagram_image(data)
        p_ad = get_platform_ad(campaign, platform)
        ratio = p_ad.get("ratio")
        target_size = target_size_for_platform(platform, ratio=ratio)
        data = normalize_image(data, target_size=target_size, platform=platform)
    except ImageRejected as exc:
        raise ImageInvalid(str(exc)) from exc

    image_id = await store_image(
        db,
        data,
        user_id=campaign["user_id"],
        campaign_id=campaign["_id"],
        source="uploaded",
        prompt="",
        content_type="image/jpeg",
        filename=f"{filename.rsplit('.', 1)[0]}.jpg",
    )
    return await _attach_platform(
        db, campaign["_id"], image_id, platform=platform, settings=settings, clock=clock, actor="user"
    )


async def use_library_image(
    db, campaign: dict, image_id: str, *, platform: str = "instagram", settings: Settings, clock: Clock
) -> dict:
    require_editable(campaign)
    await owned_image(db, image_id, campaign["user_id"])
    return await _attach_platform(
        db, campaign["_id"], image_id, platform=platform, settings=settings, clock=clock, actor="user"
    )
