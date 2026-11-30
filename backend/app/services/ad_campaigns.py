"""AI Ad Studio campaigns: create, read, edit and serialize DRAFTs (spec 07 §1, §2, §4, §5)."""

from bson import ObjectId
from bson.errors import InvalidId
from gridfs import AsyncGridFSBucket
from pymongo import ReturnDocument

from app import audit
from app.clock import Clock
from app.config import Settings
from app.domain.ad_campaign import (
    field_errors,
    from_minor,
    missing_fields,
    special_category_reason,
    to_minor,
)
from app.domain.ad_states import EDITABLE, AdState
from app.domain.rules import OBJECTIVES
from app.errors import AppError, NotFound
from app.services.transitions import ConcurrentModification, IllegalTransition

SCHEMA_VERSION = 3
DEFAULT_AUDIENCE = {
    "countries": [],
    "cities": [],
    "age_min": 18,
    "age_max": 65,
    "genders": "ALL",
    "interests": [],
}
PUBLIC_KEYS = (
    "schema_version",
    "status",
    "idea",
    "title",
    "objective",
    "landing_url",
    "audience",
    "daily_budget_minor",
    "currency",
    "start_date",
    "end_date",
    "platforms",
    "platform_ads",
    "platform_status",
    "variants",
    "selected_variant",
    "chat",
    "not_special_category",
    "image_prompt",
    "image_id",
    "meta",
    "publish",
    "insights",
    "posted",
    "publishing_destinations",
    "selected_hashtags",
    "custom_hashtags",
    "ai_recommended_hashtags",
    "rev",
    "created_at",
    "updated_at",
)


def get_platform_ad(doc: dict, platform: str) -> dict:
    platform_ads = doc.get("platform_ads") or {}
    if platform in platform_ads:
        return platform_ads[platform]
    if platform == "instagram":
        return {
            "variants": doc.get("variants") or [],
            "selected_variant": doc.get("selected_variant", 0),
            "image_id": doc.get("image_id"),
            "image_prompt": doc.get("image_prompt", ""),
            "media_type": "image",
            "ratio": doc.get("ratio", "4:5"),
            "overrides": {},
            "notes": [],
        }
    default_ratio = "4:5"
    try:
        from app.domain.platform_specs import get_spec

        spec = get_spec(platform)
        default_ratio = spec.media.image.default_ratio
    except Exception:
        pass
    return {
        "variants": [],
        "selected_variant": 0,
        "image_id": None,
        "image_prompt": "",
        "media_type": "image",
        "ratio": default_ratio,
        "overrides": {},
        "notes": [],
    }


def compute_platform_status(doc: dict) -> dict[str, dict]:
    from app.domain.platform_specs import validate_platform_ad

    status: dict[str, dict] = {}
    platforms = doc.get("platforms") or ["instagram"]
    for p in platforms:
        ad = get_platform_ad(doc, p)
        try:
            problems, checks = validate_platform_ad(p, ad, campaign=doc)
            status[p] = {
                "ready": len(problems) == 0,
                "problems": problems,
                "checks": [c.to_dict() for c in checks],
            }
        except Exception as exc:
            status[p] = {
                "ready": False,
                "problems": [str(exc)],
                "checks": [],
            }
    return status


class InvalidCampaign(AppError):
    status, code = 422, "VALIDATION_FAILED"


class ObjectiveUnsupported(AppError):
    status, code = 422, "OBJECTIVE_UNSUPPORTED"


def _check(doc: dict, changed: set[str], settings: Settings, clock: Clock) -> None:
    if "objective" in changed and doc.get("objective") not in OBJECTIVES:
        raise ObjectiveUnsupported(
            f"Objective {doc.get('objective')!r} is not supported yet; use TRAFFIC or AWARENESS",
            {"supported": sorted(OBJECTIVES)},
        )
    problems = field_errors(
        doc,
        changed,
        today=clock.now().date(),
        max_daily_budget_inr=settings.max_daily_budget_inr,
        max_days=settings.max_campaign_days,
    )
    if problems:
        raise InvalidCampaign("; ".join(problems), {"problems": problems})


async def create_draft(
    db,
    *,
    user_id,
    fields: dict,
    settings: Settings,
    clock: Clock,
    actor: str = "user",
    extra: dict | None = None,
) -> dict:
    """`fields` are user-editable values; `extra` (idea, image_prompt, warnings) is stored as is."""
    now = clock.now()
    doc = {
        "user_id": user_id,
        "schema_version": SCHEMA_VERSION,
        "status": AdState.DRAFT.value,
        "idea": "",
        "title": "",
        "objective": None,
        "landing_url": "",
        "audience": dict(DEFAULT_AUDIENCE),
        "daily_budget_minor": None,
        "currency": "INR",
        "start_date": None,
        "end_date": None,
        "platforms": ["instagram"],
        "platform_ads": {},
        "variants": [],
        "selected_variant": 0,
        "image_prompt": "",
        "image_id": None,
        "warnings": [],
        "meta": {},
        "publish": None,
        "insights": None,
        "posted": {},
        "publishing_destinations": None,
        "selected_hashtags": [],
        "custom_hashtags": [],
        "rev": 0,
        "created_at": now,
        "updated_at": now,
        **(extra or {}),
        **fields,
    }
    platforms = doc.get("platforms") or ["instagram"]
    doc["platforms"] = platforms
    platform_ads = doc.get("platform_ads") or {}
    if "instagram" in platforms and "instagram" not in platform_ads:
        platform_ads["instagram"] = get_platform_ad(doc, "instagram")
    doc["platform_ads"] = platform_ads

    if "instagram" in platform_ads:
        ig = platform_ads["instagram"]
        if "variants" in ig and ig["variants"]:
            doc["variants"] = ig["variants"]
        if "selected_variant" in ig:
            doc["selected_variant"] = ig["selected_variant"]
        if "image_id" in ig:
            doc["image_id"] = ig["image_id"]
        if "image_prompt" in ig:
            doc["image_prompt"] = ig["image_prompt"]

    _check(doc, set(fields), settings, clock)
    doc["missing_fields"] = missing_fields(doc)
    doc["_id"] = (await db.campaigns.insert_one(doc)).inserted_id
    await audit.record(
        db,
        actor=actor,
        event_type="CAMPAIGN_CREATED",
        payload={"fields": sorted(fields)},
        user_id=user_id,
        campaign_id=doc["_id"],
    )
    return doc


async def get_owned(db, campaign_id: str, user_id) -> dict:
    try:
        oid = ObjectId(campaign_id)
    except (InvalidId, TypeError):
        raise NotFound("Campaign not found") from None
    doc = await db.campaigns.find_one({"_id": oid, "user_id": user_id})
    if doc is None:
        raise NotFound("Campaign not found")
    return doc


def require_editable(campaign: dict) -> None:
    status = campaign.get("status")
    if status not in EDITABLE:
        raise IllegalTransition(f"Only a DRAFT can be edited; this campaign is {status}", {"from": status})


async def update_draft(
    db, campaign: dict, changes: dict, *, settings: Settings, clock: Clock, actor: str = "user"
) -> dict:
    require_editable(campaign)
    changes = dict(changes)
    doc = {**campaign, **changes}
    if "selected_variant" not in changes and doc.get("selected_variant", 0) >= len(
        doc.get("variants") or [1]
    ):
        changes["selected_variant"] = doc["selected_variant"] = 0  # variants shrank

    # Sync platform_ads and top-level fields for Instagram
    if "platform_ads" in changes and isinstance(changes["platform_ads"], dict):
        ig = changes["platform_ads"].get("instagram")
        if ig and isinstance(ig, dict):
            for k in ("variants", "image_id", "image_prompt"):
                if k in ig and k not in changes:
                    changes[k] = doc[k] = ig[k]
            if "selected_variant" in ig and "selected_variant" not in changes:
                changes["selected_variant"] = doc["selected_variant"] = ig["selected_variant"]
    elif any(k in changes for k in ("variants", "selected_variant", "image_id", "image_prompt")):
        p_ads = dict(doc.get("platform_ads") or {})
        ig = dict(p_ads.get("instagram") or get_platform_ad(doc, "instagram"))
        for k in ("variants", "selected_variant", "image_id", "image_prompt"):
            if k in changes:
                ig[k] = changes[k]
        p_ads["instagram"] = ig
        changes["platform_ads"] = doc["platform_ads"] = p_ads

    _check(doc, set(changes), settings, clock)
    updated = await db.campaigns.find_one_and_update(
        {"_id": campaign["_id"], "status": AdState.DRAFT.value, "rev": campaign.get("rev", 0)},
        {
            "$set": {**changes, "missing_fields": missing_fields(doc), "updated_at": clock.now()},
            "$inc": {"rev": 1},
        },
        return_document=ReturnDocument.AFTER,
    )
    if updated is None:
        raise ConcurrentModification("The campaign was changed by another request; reload and try again")
    await audit.record(
        db,
        actor=actor,
        event_type="CAMPAIGN_UPDATED",
        payload={"fields": sorted(changes), "rev": updated["rev"]},
        user_id=campaign["user_id"],
        campaign_id=campaign["_id"],
    )
    return updated


async def update_platform_ad(
    db,
    campaign: dict,
    platform: str,
    ad_changes: dict,
    *,
    settings: Settings,
    clock: Clock,
    actor: str = "user",
) -> dict:
    require_editable(campaign)
    from app.domain.platform_specs import get_spec, validate_platform_ad

    get_spec(platform)

    p_ads = dict(campaign.get("platform_ads") or {})
    current_ad = dict(get_platform_ad(campaign, platform))

    for k, v in ad_changes.items():
        if k == "overrides" and isinstance(v, dict):
            cur_overrides = dict(current_ad.get("overrides") or {})
            cur_overrides.update(v)
            current_ad["overrides"] = cur_overrides
        else:
            current_ad[k] = v

    problems, _ = validate_platform_ad(platform, current_ad, campaign=campaign)
    if problems:
        raise InvalidCampaign("; ".join(problems), {"problems": problems})

    p_ads[platform] = current_ad
    updates = {"platform_ads": p_ads}
    return await update_draft(db, campaign, updates, settings=settings, clock=clock, actor=actor)


async def list_owned(db, user_id) -> list[dict]:
    return await db.campaigns.find({"user_id": user_id}).sort("created_at", -1).to_list(100)


async def duplicate_campaign(
    db, campaign: dict, *, settings: Settings, clock: Clock, actor: str = "user"
) -> dict:
    """Copy campaign content into a DRAFT, including its shared image, without Meta state."""
    now = clock.now()
    title = f"{campaign.get('title') or 'Untitled'} (copy)" if campaign.get("title") else "(copy)"
    variants = [dict(v) for v in (campaign.get("variants") or [])]
    audience = dict(campaign.get("audience") or DEFAULT_AUDIENCE)
    doc = {
        "user_id": campaign["user_id"],
        "schema_version": SCHEMA_VERSION,
        "status": AdState.DRAFT.value,
        "idea": campaign.get("idea", ""),
        "title": title,
        "objective": campaign.get("objective"),
        "landing_url": campaign.get("landing_url", ""),
        "audience": audience,
        "daily_budget_minor": campaign.get("daily_budget_minor"),
        "currency": campaign.get("currency", "INR"),
        "start_date": campaign.get("start_date"),
        "end_date": campaign.get("end_date"),
        "variants": variants,
        "selected_variant": campaign.get("selected_variant", 0),
        "image_prompt": campaign.get("image_prompt", ""),
        "image_id": campaign.get("image_id"),
        "not_special_category": campaign.get("not_special_category", False),
        "selected_hashtags": list(campaign.get("selected_hashtags") or []),
        "custom_hashtags": list(campaign.get("custom_hashtags") or []),
        "ai_recommended_hashtags": list(campaign.get("ai_recommended_hashtags") or []),
        "publishing_destinations": campaign.get("publishing_destinations"),
        "warnings": [],
        "meta": {},
        "publish": None,
        "insights": None,
        "rev": 0,
        "created_at": now,
        "updated_at": now,
    }
    doc["missing_fields"] = missing_fields(doc)
    doc["_id"] = (await db.campaigns.insert_one(doc)).inserted_id
    await audit.record(
        db,
        actor=actor,
        event_type="CAMPAIGN_DUPLICATED",
        payload={"source_id": str(campaign["_id"])},
        user_id=campaign["user_id"],
        campaign_id=doc["_id"],
    )
    return doc


async def delete_owned(db, campaign: dict, *, container=None) -> None:
    from app.services.social_knowledge import deactivate_campaign_knowledge

    await deactivate_campaign_knowledge(
        db, campaign["_id"], clock=container.clock if container else None, status="deleted"
    )
    if container is not None:
        from app.services.ad_lifecycle import delete_meta_objects

        await delete_meta_objects(db, campaign, container, actor="user")
        bucket = AsyncGridFSBucket(db, bucket_name="images")
        files = db["images.files"].find(
            {
                "metadata.campaign_id": {"$in": [campaign["_id"], str(campaign["_id"])]},
                "metadata.user_id": campaign["user_id"],
                "metadata.source": "generated",
            }
        )
        async for f in files:
            other = await db.campaigns.find_one({"_id": {"$ne": campaign["_id"]}, "image_id": str(f["_id"])})
            if not other:
                await bucket.delete(f["_id"])
    await db.campaigns.delete_one({"_id": campaign["_id"], "user_id": campaign["user_id"]})
    await audit.record(
        db,
        actor="user",
        event_type="CAMPAIGN_DELETED",
        payload={"status": campaign.get("status")},
        user_id=campaign["user_id"],
        campaign_id=campaign["_id"],
    )


def _legacy_view(doc: dict) -> dict:
    """Old studio documents (READY_PAUSED, flat budget, `creative`, interest names) -> best-effort v2."""
    audience = doc.get("audience") or {}
    creative = doc.get("creative") or {}
    budget = doc.get("daily_budget")
    objective = doc.get("objective")
    return {
        **doc,
        "status": AdState.DRAFT.value,
        "objective": next((k for k, v in OBJECTIVES.items() if v["objective"] == objective), objective),
        "audience": {
            "countries": [audience["country"]] if audience.get("country") else audience.get("countries", []),
            "cities": [
                {"key": "", "name": c} if isinstance(c, str) else c for c in audience.get("cities", [])
            ],
            "age_min": audience.get("age_min", 18),
            "age_max": audience.get("age_max", 65),
            "genders": audience.get("gender", "ALL"),
            "interests": [
                {"id": "", "name": i} if isinstance(i, str) else i for i in audience.get("interests", [])
            ],
        },
        "daily_budget_minor": to_minor(budget) if budget is not None else None,
        "variants": [
            {
                "headline": creative.get("headline", ""),
                "primary_text": creative.get("primary_text", ""),
                "description": creative.get("description", ""),
                "call_to_action": creative.get("call_to_action", "LEARN_MORE"),
            }
        ]
        if creative
        else [],
        "rev": doc.get("rev", 0),
    }


def special_reason(doc: dict) -> str | None:
    """Why the ad looks like a Meta special category, unless the advertiser has confirmed it is not one."""
    return None if doc.get("not_special_category") else special_category_reason(campaign_text(doc))


def campaign_text(doc: dict) -> str:
    parts = [doc.get("idea") or "", doc.get("title") or ""]
    for variant in doc.get("variants") or []:
        parts += [
            variant.get("headline", ""),
            variant.get("primary_text", ""),
            variant.get("description", ""),
        ]
    return " ".join(parts)


def _iso(value):
    return value.isoformat() if hasattr(value, "isoformat") else value


def serialize(doc: dict, settings: Settings) -> dict:
    if doc.get("schema_version") in (2, 3):
        view = doc
    else:
        view = _legacy_view(doc)
    status = view.get("status")
    reason = special_reason(view)
    warnings = list(view.get("warnings") or []) + ([f"Special ad category: {reason}"] if reason else [])
    missing = missing_fields(view)
    minor = view.get("daily_budget_minor")
    image_id = view.get("image_id")
    platforms = view.get("platforms") or ["instagram"]
    platform_ads = {
        p: {
            **get_platform_ad(view, p),
            "image_url": f"/api/v1/images/{get_platform_ad(view, p).get('image_id')}"
            if get_platform_ad(view, p).get("image_id")
            else None,
        }
        for p in platforms
    }
    platform_status = compute_platform_status(view)
    return {
        "id": str(doc["_id"]),
        **{
            key: view.get(key)
            for key in PUBLIC_KEYS
            if key not in ("platforms", "platform_ads", "platform_status")
        },
        "platforms": platforms,
        "platform_ads": platform_ads,
        "platform_status": platform_status,
        "created_at": _iso(view.get("created_at")),
        "updated_at": _iso(view.get("updated_at")),
        "daily_budget": from_minor(minor) if minor is not None else None,
        "image_url": f"/api/v1/images/{image_id}" if image_id else None,
        "missing_fields": missing,
        "warnings": warnings,
        "can_publish": status == AdState.DRAFT and not missing and reason is None,
        "live_delivery_enabled": settings.spend_allowed,
        "special_category_reason": reason,
        "can_activate": status in (AdState.PAUSED_ON_META, AdState.PAUSED) and settings.spend_allowed,
    }
