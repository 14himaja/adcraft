from datetime import date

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
    register_spec,
    unregister_spec,
)
from tests.api_helpers import connect_fake_meta, login

IDEA = "Promote my Python course for college students in Bangalore, https://synxa.ai/python"


async def test_get_platform_specs_authenticated(client):
    await login(client)
    res = await client.get("/campaigns/platform-specs")
    assert res.status_code == 200, res.text
    specs = res.json()
    ids = [s["id"] for s in specs]
    assert "instagram" in ids
    assert "facebook" in ids
    assert "linkedin" in ids

    ig = next(s for s in specs if s["id"] == "instagram")
    assert ig["publish_support"] == "full"
    assert "Image or video required" in ig["requirement_chips"]
    assert ig["text"]["headline"]["max"] == 40

    fb = next(s for s in specs if s["id"] == "facebook")
    assert fb["publish_support"] == "draft_only"
    assert fb["text"]["headline"]["recommended"] == 27
    assert fb["text"]["headline"]["max"] == 40

    li = next(s for s in specs if s["id"] == "linkedin")
    assert li["publish_support"] == "draft_only"
    assert li["media"]["image"]["default_ratio"] == "1.91:1"
    assert "Normal LinkedIn posts do not need an image. Ads do." in li["post_rules_note"]


async def test_draft_rejects_empty_or_unknown_or_coming_soon(client):
    await login(client)

    # Empty platforms list
    res = await client.post("/campaigns/draft", json={"idea": IDEA, "platforms": []})
    assert res.status_code == 422
    assert "At least one platform must be selected" in res.text

    # Unknown platform
    res = await client.post("/campaigns/draft", json={"idea": IDEA, "platforms": ["myspace"]})
    assert res.status_code == 422
    assert "Unknown platform 'myspace'" in res.text

    # Coming soon platform
    fake = PlatformSpec(
        id="tiktok_soon",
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
    register_spec(fake)
    try:
        res = await client.post("/campaigns/draft", json={"idea": IDEA, "platforms": ["tiktok_soon"]})
        assert res.status_code == 422
        assert "coming soon" in res.text
    finally:
        unregister_spec("tiktok_soon")


async def test_draft_multi_platform_generation_and_specs(client, image_generator):
    await login(client)
    await connect_fake_meta(client)

    res = await client.post(
        "/campaigns/draft",
        json={
            "idea": IDEA,
            "platforms": ["instagram", "facebook", "linkedin"],
            "details": {
                "goal": "TRAFFIC",
                "daily_budget": 350.0,
                "duration_days": 10,
            },
        },
    )
    assert res.status_code == 200, res.text
    data = res.json()

    assert data["platforms"] == ["instagram", "facebook", "linkedin"]
    p_ads = data["platform_ads"]
    assert "instagram" in p_ads
    assert "facebook" in p_ads
    assert "linkedin" in p_ads

    # Instagram specs verification
    ig_ad = p_ads["instagram"]
    assert len(ig_ad["variants"]) >= 2
    assert ig_ad["image_id"] is not None
    assert ig_ad["ratio"] == "4:5"
    assert ig_ad["variants"][0]["angle"] != ""
    assert ig_ad["variants"][0]["why"] != ""

    # Facebook specs verification
    fb_ad = p_ads["facebook"]
    assert len(fb_ad["variants"]) >= 2
    assert fb_ad["image_id"] is not None
    assert fb_ad["ratio"] == "4:5"
    # Facebook headlines are under 40 chars
    for v in fb_ad["variants"]:
        assert len(v["headline"]) <= 40

    # LinkedIn specs verification
    li_ad = p_ads["linkedin"]
    assert len(li_ad["variants"]) >= 2
    assert li_ad["image_id"] is not None
    assert li_ad["ratio"] == "1.91:1"
    for v in li_ad["variants"]:
        assert len(v["headline"]) <= 200
        assert len(v["primary_text"]) <= 600

    # Check status per platform
    p_status = data["platform_status"]
    assert p_status["instagram"]["ready"] is True
    assert p_status["facebook"]["ready"] is True
    assert p_status["linkedin"]["ready"] is True

    # Shared fields applied
    assert data["daily_budget"] == 350.0

    # Instagram can publish through existing pipeline
    assert data["can_publish"] is True


async def test_update_platform_ad_and_validation(client):
    await login(client)
    res = await client.post(
        "/campaigns/draft",
        json={"idea": IDEA, "platforms": ["instagram", "facebook"]},
    )
    camp_id = res.json()["id"]

    # Valid update on Facebook ad
    put_res = await client.put(
        f"/campaigns/{camp_id}/platforms/facebook",
        json={
            "call_to_action": "SHOP_NOW",
            "selected_variant": 1,
        },
    )
    assert put_res.status_code == 200, put_res.text
    updated = put_res.json()
    assert updated["platform_ads"]["facebook"]["call_to_action"] == "SHOP_NOW"
    assert updated["platform_ads"]["facebook"]["selected_variant"] == 1

    # Invalid update: headline exceeds Facebook max (40 chars)
    invalid_res = await client.put(
        f"/campaigns/{camp_id}/platforms/facebook",
        json={
            "variants": [
                {
                    "headline": "A" * 55,
                    "primary_text": "Valid body text for Facebook ad.",
                    "description": "Short desc",
                    "call_to_action": "LEARN_MORE",
                }
            ]
        },
    )
    assert invalid_res.status_code == 422
    assert "Headline is 55 characters" in invalid_res.text
    assert "Facebook allows up to 40" in invalid_res.text


async def test_regenerate_platform_ad(client):
    await login(client)
    res = await client.post(
        "/campaigns/draft",
        json={"idea": IDEA, "platforms": ["instagram", "linkedin"]},
    )
    camp_id = res.json()["id"]

    regen_res = await client.post(f"/campaigns/{camp_id}/platforms/linkedin/regenerate")
    assert regen_res.status_code == 200, regen_res.text
    data = regen_res.json()
    assert "linkedin" in data["platform_ads"]
    assert len(data["platform_ads"]["linkedin"]["variants"]) >= 2


async def test_generate_platform_image(client):
    await login(client)
    res = await client.post(
        "/campaigns/draft",
        json={"idea": IDEA, "platforms": ["instagram", "linkedin"]},
    )
    camp_id = res.json()["id"]

    img_res = await client.post(f"/campaigns/{camp_id}/platforms/linkedin/image/generate")
    assert img_res.status_code == 200, img_res.text
    data = img_res.json()
    assert data["platform_ads"]["linkedin"]["image_id"] is not None


async def test_chat_platform_scoped(client):
    await login(client)
    res = await client.post(
        "/campaigns/draft",
        json={"idea": IDEA, "platforms": ["instagram", "linkedin"]},
    )
    camp_id = res.json()["id"]

    chat_res = await client.post(
        f"/campaigns/{camp_id}/chat",
        json={
            "message": "Update the daily budget to 200",
            "platform": "all",
        },
    )
    assert chat_res.status_code == 200, chat_res.text
    chat_data = chat_res.json()
    assert "campaign" in chat_data
    assert "reply" in chat_data


async def test_schema_version_2_compatibility(client, db):
    await login(client)
    # Insert a v2 style document without platforms or platform_ads
    user = await db.users.find_one({})
    now = date(2026, 11, 30).isoformat()
    old_doc = {
        "user_id": user["_id"],
        "schema_version": 2,
        "status": "DRAFT",
        "title": "Legacy Campaign",
        "objective": "TRAFFIC",
        "landing_url": "https://synxa.ai",
        "audience": {
            "countries": ["IN"],
            "cities": [],
            "age_min": 18,
            "age_max": 65,
            "genders": "ALL",
            "interests": [],
        },
        "daily_budget_minor": 20000,
        "currency": "INR",
        "start_date": now,
        "end_date": date(2026, 12, 5).isoformat(),
        "variants": [
            {
                "headline": "Legacy Python",
                "primary_text": "Join our legacy class today",
                "description": "Learn fast",
                "call_to_action": "LEARN_MORE",
            }
        ],
        "selected_variant": 0,
        "image_id": "fake_img_123",
        "rev": 0,
    }
    inserted = await db.campaigns.insert_one(old_doc)
    camp_id = str(inserted.inserted_id)

    res = await client.get(f"/campaigns/{camp_id}")
    assert res.status_code == 200, res.text
    camp = res.json()
    assert camp["platforms"] == ["instagram"]
    assert "instagram" in camp["platform_ads"]
    assert camp["platform_ads"]["instagram"]["variants"][0]["headline"] == "Legacy Python"
    assert "platform_status" in camp
    assert "instagram" in camp["platform_status"]
