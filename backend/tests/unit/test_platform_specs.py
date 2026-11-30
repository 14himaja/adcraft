import pytest

from app.config import Settings
from app.domain.platform_specs import (
    BudgetSpec,
    DaysSpec,
    ImageSpec,
    MediaSpec,
    PlatformSpec,
    StyleSpec,
    TextLimit,
    TextSpecs,
    VariantsSpec,
    VideoSpec,
    get_spec,
    list_specs,
    register_spec,
    text_limits,
    unregister_spec,
    validate_platform_ad,
)
from app.integrations.linkedin.adapter import LinkedInAdapter


def test_list_and_get_specs():
    specs = list_specs()
    ids = [s.id for s in specs]
    assert "instagram" in ids
    assert "facebook" in ids
    assert "linkedin" in ids

    ig = get_spec("instagram")
    assert ig.name == "Instagram"
    assert ig.publish_support == "full"
    assert ig.status == "available"
    assert ig.media.required is True
    assert ig.media.image.default_ratio == "4:5"
    assert ig.text.headline.max == 40
    assert ig.text.primary_text.max == 125
    assert ig.text.description.max == 30
    assert ig.last_verified == "2026-11-30"

    fb = get_spec("facebook")
    assert fb.name == "Facebook"
    assert fb.publish_support == "draft_only"
    assert fb.media.image.default_ratio == "4:5"
    assert fb.text.headline.recommended == 27
    assert fb.text.headline.max == 40
    assert fb.text.description.recommended == 27
    assert fb.text.description.max == 30

    li = get_spec("linkedin")
    assert li.name == "LinkedIn"
    assert li.publish_support == "draft_only"
    assert li.media.image.default_ratio == "1.91:1"
    assert li.text.headline.recommended == 70
    assert li.text.headline.max == 200
    assert li.text.primary_text.recommended == 150
    assert li.text.primary_text.max == 600
    assert li.text.description.recommended == 100
    assert li.text.description.max == 300


def test_unknown_platform_raises():
    with pytest.raises(ValueError, match="Unknown platform 'unknown_xyz'"):
        get_spec("unknown_xyz")


def test_text_limits_helper():
    ig_limits = text_limits("instagram")
    assert ig_limits.headline.max == 40
    assert ig_limits.primary_text.max == 125


def test_dynamic_registration_and_unregistration():
    fake_spec = PlatformSpec(
        id="tiktok",
        name="TikTok",
        status="coming_soon",
        publish_support="draft_only",
        objectives={"TRAFFIC": "TRAFFIC"},
        media=MediaSpec(
            required=True,
            allowed=("video",),
            generate_now=(),
            image=ImageSpec(
                default_ratio="9:16",
                allowed_ratios=("9:16",),
                sizes={"9:16": "1080x1920"},
                min_width=720,
                max_mb=10,
                formats=("JPEG",),
            ),
            video=VideoSpec(
                ratios=("9:16",),
                min_seconds=5,
                max_seconds=60,
                recommended_seconds=15,
                max_mb=100,
                formats=("MP4",),
                captions_advised=True,
            ),
        ),
        text=TextSpecs(
            headline=TextLimit(recommended=20, max=40),
            primary_text=TextLimit(recommended=100, max=150),
            description=TextLimit(recommended=0, max=0),
        ),
        cta_options=("LEARN_MORE",),
        variants=VariantsSpec(min=2, max=3),
        budget=BudgetSpec(min_daily_source="50 USD", max_daily_setting=500, currency_note="USD"),
        days=DaysSpec(min=1, max_setting=30),
        style=StyleSpec(
            goal_for_clicks="Punchy video hook",
            goal_for_reach="Viral reach",
            tone="Energetic",
            hook_patterns=("Hook in first 2 seconds",),
            do=("Use native sound",),
            dont=("Don't be boring",),
        ),
        post_rules_note="TikTok requires video.",
        sources=("https://ads.tiktok.com",),
    )

    try:
        register_spec(fake_spec)
        assert get_spec("tiktok").name == "TikTok"
        assert any(s.id == "tiktok" for s in list_specs())
    finally:
        unregister_spec("tiktok")
        with pytest.raises(ValueError):
            get_spec("tiktok")


def test_linkedin_post_versus_ad_image_rules():
    """LinkedIn normal posts do not require an image, while LinkedIn ads do."""
    settings = Settings(
        _env_file=None,
        app_env="test",
        mongodb_uri="mongodb://localhost:27017",
        jwt_secret="t" * 32,
        token_encryption_key="k" * 32,
    )
    adapter = LinkedInAdapter()
    caps = adapter.definition(settings).capabilities
    assert caps.requires_image is False, "LinkedIn normal posts should not require an image"

    ad_spec = get_spec("linkedin")
    assert ad_spec.media.required is True, "LinkedIn ads must require media (image or video)"


def test_validator_headline_limits():
    # Facebook: rec 27, max 40
    ad_ok = {
        "variants": [
            {
                "headline": "Short title",
                "primary_text": "Good text",
                "call_to_action": "LEARN_MORE",
            }
        ],
        "image_id": "img123",
    }
    problems, checks = validate_platform_ad("facebook", ad_ok)
    assert not problems
    h_check = next(c for c in checks if c.name == "headline")
    assert h_check.status == "ok"

    # Above rec (35 chars), <= max (40) -> warn
    ad_warn = {
        "variants": [
            {
                "headline": "A" * 35,
                "primary_text": "Good text",
                "call_to_action": "LEARN_MORE",
            }
        ],
        "image_id": "img123",
    }
    problems, checks = validate_platform_ad("facebook", ad_warn)
    assert not problems
    h_check = next(c for c in checks if c.name == "headline")
    assert h_check.status == "warn"

    # Above max (45 chars) -> error
    ad_err = {
        "variants": [
            {
                "headline": "A" * 45,
                "primary_text": "Good text",
                "call_to_action": "LEARN_MORE",
            }
        ],
        "image_id": "img123",
    }
    problems, checks = validate_platform_ad("facebook", ad_err)
    assert any("Headline is 45 characters" in p for p in problems)
    assert any("Shorten it by 5" in p for p in problems)


def test_validator_media_required():
    ad_no_media = {
        "variants": [
            {
                "headline": "Test Title",
                "primary_text": "Test body",
                "call_to_action": "LEARN_MORE",
            }
        ],
        "image_id": None,
    }
    problems, checks = validate_platform_ad("linkedin", ad_no_media)
    assert any("LinkedIn ads need a picture or video" in p for p in problems)
    media_check = next(c for c in checks if c.name == "media_present")
    assert media_check.status == "error"


def test_validator_cta_buttons():
    ad_invalid_cta = {
        "variants": [
            {
                "headline": "Test Title",
                "primary_text": "Test body",
                "call_to_action": "BUY_TICKETS_NOW",
            }
        ],
        "image_id": "img123",
    }
    problems, checks = validate_platform_ad("instagram", ad_invalid_cta)
    assert any("Button 'BUY_TICKETS_NOW' is not allowed" in p for p in problems)
    cta_check = next(c for c in checks if c.name == "call_to_action")
    assert cta_check.status == "error"


def test_validator_aspect_ratio():
    ad_invalid_ratio = {
        "variants": [
            {
                "headline": "Test Title",
                "primary_text": "Test body",
                "call_to_action": "LEARN_MORE",
            }
        ],
        "image_id": "img123",
        "ratio": "16:9",
    }
    problems, checks = validate_platform_ad("instagram", ad_invalid_ratio)
    assert any("Image ratio '16:9' is not allowed for Instagram" in p for p in problems)
