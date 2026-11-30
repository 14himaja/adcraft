"""Idea -> AI draft (+ image) and AI copy rewrite for DRAFT campaigns (spec 07 §6)."""

from app.agents.ad_drafter import CHAT_KEEP, chat_edit, draft_ad, improve_copy
from app.agents.errors import TurnFailed
from app.agents.hashtag_agent import generate_ad_hashtags
from app.container import Container
from app.media.images import ImageGenerationFailed
from app.meta.connections import MetaNotConnected, require_connection
from app.meta.errors import MetaAuthExpired
from app.meta.ports import AdsReader
from app.services.ad_campaigns import (
    create_draft,
    get_platform_ad,
    require_editable,
    update_draft,
    update_platform_ad,
)
from app.services.image_store import generate_campaign_image
from app.services.user_ai import settings_for_user


async def _reader(db, user_id, container: Container) -> AdsReader | None:
    try:
        connection = await require_connection(db, user_id, clock=container.clock)
    except (MetaNotConnected, MetaAuthExpired):
        return None  # the drafter adds a "connect Meta" warning
    return container.gateway_for(connection)[0]


async def draft_campaign(
    db,
    *,
    user_id,
    idea: str,
    platforms: list[str] | None = None,
    details: dict | None = None,
    container: Container,
) -> dict:
    settings, clock = await settings_for_user(db, user_id, container.settings), container.clock
    reader = await _reader(db, user_id, container)
    chosen_platforms = platforms or ["instagram"]
    draft = await draft_ad(
        idea,
        platforms=chosen_platforms,
        details=details,
        settings=settings,
        clock=clock,
        reader=reader,
    )
    v0 = (draft.fields.get("variants") or [{}])[0]
    ai_hashtags = await generate_ad_hashtags(
        {
            "idea": idea,
            "title": draft.fields.get("title", ""),
            "headline": v0.get("headline", ""),
            "primary_text": v0.get("primary_text", ""),
            "description": v0.get("description", ""),
            "image_prompt": draft.extra.get("image_prompt", ""),
            "audience": draft.fields.get("audience", {}),
            "objective": draft.fields.get("objective", ""),
        },
        settings=settings,
    )
    if not draft.fields.get("selected_hashtags"):
        draft.fields["selected_hashtags"] = ai_hashtags[:5]
    draft.extra["ai_recommended_hashtags"] = ai_hashtags[:5]

    campaign = await create_draft(
        db,
        user_id=user_id,
        fields=draft.fields,
        extra=draft.extra,
        settings=settings,
        clock=clock,
        actor="agent",
    )

    # Generate image for each chosen platform
    updated = campaign
    for p in chosen_platforms:
        try:
            updated = await generate_campaign_image(
                db, updated, container.image_generator, extra="", platform=p, settings=settings, clock=clock
            )
        except ImageGenerationFailed as exc:
            warning = f"Image generation failed: {exc.message}. Use Regenerate image or upload your own."
            updated = await update_draft(
                db,
                updated,
                {"warnings": [*updated.get("warnings", []), warning]},
                settings=settings,
                clock=clock,
                actor="system",
            )
    return updated


async def chat_campaign(
    db, campaign: dict, message: str, *, platform: str = "all", container: Container
) -> tuple[dict, str, list[str]]:
    """One chat turn: the AI turns the message into field changes, saved like a manual edit."""
    require_editable(campaign)
    settings, clock = await settings_for_user(db, campaign["user_id"], container.settings), container.clock
    reader = await _reader(db, campaign["user_id"], container)
    edit = await chat_edit(
        campaign, message, platform=platform, settings=settings, clock=clock, reader=reader
    )
    turn = [{"role": "user", "text": message}, {"role": "assistant", "text": edit.reply}]
    chat = [*(campaign.get("chat") or []), *turn][-CHAT_KEEP:]
    doc = await update_draft(
        db, campaign, {**edit.changes, "chat": chat}, settings=settings, clock=clock, actor="agent"
    )

    # If image_prompt changed, regenerate image for the affected platform(s)
    if "image_prompt" in edit.changes or "platform_ads" in edit.changes:
        target_platforms = [platform] if platform != "all" else (doc.get("platforms") or ["instagram"])
        for p in target_platforms:
            try:
                doc = await generate_campaign_image(
                    db, doc, container.image_generator, extra="", platform=p, settings=settings, clock=clock
                )
            except ImageGenerationFailed as exc:
                edit.warnings.append(f"Image generation for {p} failed: {exc.message}.")

    return doc, edit.reply, edit.warnings


async def improve_campaign_copy(
    db, campaign: dict, instruction: str, *, platform: str = "instagram", container: Container
) -> dict:
    require_editable(campaign)
    settings = await settings_for_user(db, campaign["user_id"], container.settings)
    p_ad = get_platform_ad(campaign, platform)
    variants = p_ad.get("variants") or campaign.get("variants") or []
    new_variants = await improve_copy(variants, instruction, platform=platform, settings=settings)
    return await update_platform_ad(
        db,
        campaign,
        platform,
        {"variants": new_variants},
        settings=settings,
        clock=container.clock,
        actor="agent",
    )


async def regenerate_platform_ads(db, campaign: dict, platform: str, *, container: Container) -> dict:
    require_editable(campaign)
    settings, clock = await settings_for_user(db, campaign["user_id"], container.settings), container.clock
    reader = await _reader(db, campaign["user_id"], container)
    idea = campaign.get("idea") or campaign.get("title") or "Campaign ad"
    draft = await draft_ad(
        idea,
        platforms=[platform],
        settings=settings,
        clock=clock,
        reader=reader,
    )
    p_ad = draft.fields.get("platform_ads", {}).get(platform)
    if not p_ad or not p_ad.get("variants"):
        raise TurnFailed(f"Could not regenerate ads for {platform}", {})

    updated = await update_platform_ad(
        db,
        campaign,
        platform,
        {
            "variants": p_ad["variants"],
            "selected_variant": 0,
            "image_prompt": p_ad.get("image_prompt", ""),
        },
        settings=settings,
        clock=clock,
        actor="agent",
    )
    # Regenerate platform image
    try:
        updated = await generate_campaign_image(
            db,
            updated,
            container.image_generator,
            extra="",
            platform=platform,
            settings=settings,
            clock=clock,
        )
    except ImageGenerationFailed:
        pass
    return updated
