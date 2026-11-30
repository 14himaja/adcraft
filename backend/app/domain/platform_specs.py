from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal


@dataclass(frozen=True)
class TextLimit:
    recommended: int
    max: int

    def to_dict(self) -> dict[str, int]:
        return {"recommended": self.recommended, "max": self.max}


@dataclass(frozen=True)
class TextSpecs:
    headline: TextLimit
    primary_text: TextLimit
    description: TextLimit

    def to_dict(self) -> dict[str, dict[str, int]]:
        return {
            "headline": self.headline.to_dict(),
            "primary_text": self.primary_text.to_dict(),
            "description": self.description.to_dict(),
        }


@dataclass(frozen=True)
class ImageSpec:
    default_ratio: str
    allowed_ratios: tuple[str, ...]
    sizes: dict[str, str]
    min_width: int
    max_mb: int
    formats: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "default_ratio": self.default_ratio,
            "allowed_ratios": list(self.allowed_ratios),
            "sizes": dict(self.sizes),
            "min_width": self.min_width,
            "max_mb": self.max_mb,
            "formats": list(self.formats),
        }


@dataclass(frozen=True)
class VideoSpec:
    ratios: tuple[str, ...]
    min_seconds: int
    max_seconds: int
    recommended_seconds: int
    max_mb: int
    formats: tuple[str, ...]
    captions_advised: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "ratios": list(self.ratios),
            "min_seconds": self.min_seconds,
            "max_seconds": self.max_seconds,
            "recommended_seconds": self.recommended_seconds,
            "max_mb": self.max_mb,
            "formats": list(self.formats),
            "captions_advised": self.captions_advised,
        }


@dataclass(frozen=True)
class MediaSpec:
    required: bool
    allowed: tuple[str, ...]
    generate_now: tuple[str, ...]
    image: ImageSpec
    video: VideoSpec

    def to_dict(self) -> dict[str, Any]:
        return {
            "required": self.required,
            "allowed": list(self.allowed),
            "generate_now": list(self.generate_now),
            "image": self.image.to_dict(),
            "video": self.video.to_dict(),
        }


@dataclass(frozen=True)
class VariantsSpec:
    min: int = 2
    max: int = 3

    def to_dict(self) -> dict[str, int]:
        return {"min": self.min, "max": self.max}


@dataclass(frozen=True)
class BudgetSpec:
    min_daily_source: str
    max_daily_setting: int
    currency_note: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "min_daily_source": self.min_daily_source,
            "max_daily_setting": self.max_daily_setting,
            "currency_note": self.currency_note,
        }


@dataclass(frozen=True)
class DaysSpec:
    min: int = 1
    max_setting: int = 30

    def to_dict(self) -> dict[str, int]:
        return {"min": self.min, "max": self.max_setting}


@dataclass(frozen=True)
class StyleSpec:
    goal_for_clicks: str
    goal_for_reach: str
    tone: str
    hook_patterns: tuple[str, ...]
    do: tuple[str, ...]
    dont: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "goal_for_clicks": self.goal_for_clicks,
            "goal_for_reach": self.goal_for_reach,
            "tone": self.tone,
            "hook_patterns": list(self.hook_patterns),
            "do": list(self.do),
            "dont": list(self.dont),
        }


@dataclass(frozen=True)
class PlatformCheck:
    name: str
    status: Literal["ok", "warn", "error"]
    message: str
    field: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "name": self.name,
            "status": self.status,
            "message": self.message,
            "field": self.field,
        }


@dataclass(frozen=True)
class PlatformSpec:
    id: str
    name: str
    status: Literal["available", "coming_soon"]
    publish_support: Literal["full", "draft_only"]
    objectives: dict[str, str]
    media: MediaSpec
    text: TextSpecs
    cta_options: tuple[str, ...]
    variants: VariantsSpec
    budget: BudgetSpec
    days: DaysSpec
    style: StyleSpec
    post_rules_note: str
    sources: tuple[str, ...]
    content_type: str = "ad"
    requirement_chips: tuple[str, ...] = ()
    last_verified: str = "2026-11-30"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "status": self.status,
            "publish_support": self.publish_support,
            "content_type": self.content_type,
            "objectives": dict(self.objectives),
            "media": self.media.to_dict(),
            "text": self.text.to_dict(),
            "cta_options": list(self.cta_options),
            "variants": self.variants.to_dict(),
            "budget": self.budget.to_dict(),
            "days": self.days.to_dict(),
            "style": self.style.to_dict(),
            "post_rules_note": self.post_rules_note,
            "sources": list(self.sources),
            "requirement_chips": list(self.requirement_chips),
            "last_verified": self.last_verified,
        }


# Registry of platform specs
_PLATFORM_SPECS: dict[str, PlatformSpec] = {}


def register_spec(spec: PlatformSpec) -> None:
    _PLATFORM_SPECS[spec.id] = spec


def unregister_spec(platform_id: str) -> None:
    _PLATFORM_SPECS.pop(platform_id, None)


def get_spec(platform_id: str) -> PlatformSpec:
    spec = _PLATFORM_SPECS.get(platform_id)
    if not spec:
        available = list(_PLATFORM_SPECS.keys())
        raise ValueError(f"Unknown platform '{platform_id}'. Available platforms: {available}")
    return spec


def list_specs() -> list[PlatformSpec]:
    return list(_PLATFORM_SPECS.values())


def text_limits(platform_id: str) -> TextSpecs:
    return get_spec(platform_id).text


# Initial built-in specs (Instagram, Facebook, LinkedIn)

# 1. Instagram
# CONFIRM note: Reels and Stories length sources say 15s to 90s.
# CONFIRM note: SHOP_NOW and APPLY_NOW exist in Meta API enum, confirm before live.
register_spec(
    PlatformSpec(
        id="instagram",
        name="Instagram",
        status="available",
        publish_support="full",
        objectives={
            "TRAFFIC": "OUTCOME_TRAFFIC",
            "AWARENESS": "OUTCOME_AWARENESS",
        },
        media=MediaSpec(
            required=True,
            allowed=("image", "video"),
            generate_now=("image",),
            image=ImageSpec(
                default_ratio="4:5",
                allowed_ratios=("4:5", "1:1", "1.91:1"),
                sizes={
                    "4:5": "1080x1350",
                    "1:1": "1080x1080",
                    "1.91:1": "1200x628",
                },
                min_width=600,
                max_mb=8,
                formats=("JPEG", "PNG"),
            ),
            video=VideoSpec(
                ratios=("9:16", "4:5", "1:1"),
                min_seconds=15,  # CONFIRM
                max_seconds=90,  # CONFIRM
                recommended_seconds=15,
                max_mb=100,
                formats=("MP4", "MOV"),
                captions_advised=True,
            ),
        ),
        text=TextSpecs(
            headline=TextLimit(recommended=40, max=40),
            primary_text=TextLimit(recommended=125, max=125),
            description=TextLimit(recommended=30, max=30),
        ),
        cta_options=(
            "LEARN_MORE",
            "SIGN_UP",
            "DOWNLOAD",
            "GET_QUOTE",
            "CONTACT_US",
            "SUBSCRIBE",
            "SHOP_NOW",  # CONFIRM in preview
            "APPLY_NOW",  # CONFIRM in preview
        ),
        variants=VariantsSpec(min=2, max=3),
        budget=BudgetSpec(
            min_daily_source="Meta account minimum (approx ₹100 INR)",
            max_daily_setting=1000,
            currency_note="INR",
        ),
        days=DaysSpec(min=1, max_setting=30),
        style=StyleSpec(
            goal_for_clicks=(
                "Hook in the first line, benefit first, one clear action, picture that stops the scroll."
            ),
            goal_for_reach="Broad appeal, bold visual presence, clear brand identity in first 3 seconds.",
            tone="Engaging, visual, native feel, casual yet clear.",
            hook_patterns=(
                "Question",
                "Number or result",
                "Before and after",
                "Social proof",
                "Direct offer",
            ),
            do=(
                "Put key hook in first line",
                "Use people or real use cases in image",
                "Keep max 3 short phrases on picture",
                "Test 3-5 different angles",
            ),
            dont=(
                "Don't look like an over-produced studio ad",
                "Don't clutter with emoji",
                "Don't use hashtags in paid ads",
            ),
        ),
        post_rules_note=(
            "Instagram posts and ads both require media. 4:5 portrait is recommended for maximum feed space."
        ),
        requirement_chips=(
            "Image or video required",
            "Headline up to 40 characters",
            "Best picture shape 4:5",
        ),
        sources=(
            "https://developers.facebook.com/documentation/ads-commerce/instagram/ads-api/reference/media-requirements",
            "https://developers.facebook.com/docs/marketing-api/reference/adcreative",
        ),
        last_verified="2026-11-30",
    )
)

# 2. Facebook
# CONFIRM note: Headline recommended 27, maximum 40 (sources say 25, 27 or 40).
# CONFIRM note: Video up to 240 mins by spec, advise 15s or less.
register_spec(
    PlatformSpec(
        id="facebook",
        name="Facebook",
        status="available",
        publish_support="draft_only",
        objectives={
            "TRAFFIC": "OUTCOME_TRAFFIC",
            "AWARENESS": "OUTCOME_AWARENESS",
        },
        media=MediaSpec(
            required=True,
            allowed=("image", "video"),
            generate_now=("image",),
            image=ImageSpec(
                default_ratio="4:5",
                allowed_ratios=("4:5", "1:1", "1.91:1"),
                sizes={
                    "4:5": "1080x1350",
                    "1:1": "1080x1080",
                    "1.91:1": "1200x628",
                },
                min_width=600,
                max_mb=8,
                formats=("JPEG", "PNG"),
            ),
            video=VideoSpec(
                ratios=("4:5", "1:1", "16:9"),
                min_seconds=1,
                max_seconds=14400,  # 240 mins CONFIRM
                recommended_seconds=15,
                max_mb=4000,
                formats=("MP4", "MOV"),
                captions_advised=True,
            ),
        ),
        text=TextSpecs(
            headline=TextLimit(recommended=27, max=40),  # CONFIRM
            primary_text=TextLimit(recommended=125, max=125),
            description=TextLimit(recommended=27, max=30),
        ),
        cta_options=(
            "LEARN_MORE",
            "SHOP_NOW",
            "SIGN_UP",
            "DOWNLOAD",
            "GET_QUOTE",
            "CONTACT_US",
            "SUBSCRIBE",
            "APPLY_NOW",
        ),
        variants=VariantsSpec(min=2, max=3),
        budget=BudgetSpec(
            min_daily_source="Meta account minimum (approx ₹100 INR)",
            max_daily_setting=1000,
            currency_note="INR",
        ),
        days=DaysSpec(min=1, max_setting=30),
        style=StyleSpec(
            goal_for_clicks=(
                "Link-ad style, benefit or offer in headline, price in first line, text under 70 chars."
            ),
            goal_for_reach="Short, broad, brand clear in first second, almost no text on picture.",
            tone="Direct, conversational, relatable.",
            hook_patterns=(
                "Direct offer",
                "Curiosity question",
                "Clear statistic",
                "Problem / solution",
            ),
            do=(
                "Front-load the first line",
                "Keep text short and punchy",
                "Match image to landing page",
            ),
            dont=(
                "Avoid vague claims and generic openers",
                "Avoid busy graphics with heavy text",
            ),
        ),
        post_rules_note="Facebook posts can be text-only; Facebook ads require an image or video.",
        requirement_chips=(
            "Image or video required",
            "Headline recommended 27 chars",
            "Best picture shape 4:5",
        ),
        sources=(
            "https://developers.facebook.com/docs/marketing-api/reference/adcreative",
            "https://www.firstpier.com/resources/facebook-ad-sizes",
        ),
        last_verified="2026-11-30",
    )
)

# 3. LinkedIn
# CONFIRM note: Intro text recommended 150 chars, max 600 safe (some sources say up to 3000).
# CONFIRM note: Video 3s to 30 min (advise 15-30s), aspect ratios 16:9, 1:1, 4:5.
# CONFIRM note: CTA buttons against LinkedIn 202611 API enum.
register_spec(
    PlatformSpec(
        id="linkedin",
        name="LinkedIn",
        status="available",
        publish_support="draft_only",
        objectives={
            "TRAFFIC": "WEBSITE_VISIT",
            "AWARENESS": "BRAND_AWARENESS",
        },
        media=MediaSpec(
            required=True,
            allowed=("image", "video"),
            generate_now=("image",),
            image=ImageSpec(
                default_ratio="1.91:1",
                allowed_ratios=("1.91:1", "1:1", "4:5"),
                sizes={
                    "1.91:1": "1200x627",
                    "1:1": "1200x1200",
                    "4:5": "720x900",
                },
                min_width=400,
                max_mb=5,  # CONFIRM max 5 MB
                formats=("JPEG", "PNG", "GIF"),
            ),
            video=VideoSpec(
                ratios=("16:9", "1:1", "4:5", "9:16"),
                min_seconds=3,
                max_seconds=1800,  # 30 min CONFIRM
                recommended_seconds=30,
                max_mb=500,
                formats=("MP4",),
                captions_advised=True,
            ),
        ),
        text=TextSpecs(
            headline=TextLimit(recommended=70, max=200),
            primary_text=TextLimit(recommended=150, max=600),  # CONFIRM safe max 600
            description=TextLimit(recommended=100, max=300),
        ),
        cta_options=(
            "LEARN_MORE",
            "SIGN_UP",
            "DOWNLOAD",
            "REGISTER",
            "REQUEST_DEMO",
            "SUBSCRIBE",
            "VIEW_QUOTE",
            "APPLY",
        ),
        variants=VariantsSpec(min=2, max=3),
        budget=BudgetSpec(
            min_daily_source="10 USD ($10/day min)",
            max_daily_setting=1000,
            currency_note="USD ad account currency (info only)",
        ),
        days=DaysSpec(min=1, max_setting=30),
        style=StyleSpec(
            goal_for_clicks=(
                "Lead with stat or insight, promise clear outcome in headline, professional value prop."
            ),
            goal_for_reach="Thought leadership, industry trend, clean branded graphic or simple chart.",
            tone="Helpful expert, authoritative, professional, concrete.",
            hook_patterns=(
                "Industry insight",
                "Sharp data point or stat",
                "Provocative professional question",
                "Case study result",
            ),
            do=(
                "Lead intro text with a stat or insight",
                "Promise a clear outcome in the headline",
                "Clean branded picture or simple chart",
                "Refresh creative every 3-6 weeks",
            ),
            dont=(
                "Avoid emoji clutter and hashtag clutter",
                "Avoid hype and consumer-style discount claims",
            ),
        ),
        post_rules_note="Normal LinkedIn posts do not need an image. Ads do.",
        requirement_chips=(
            "Image or video required for ads",
            "Headline recommended 70 chars",
            "Best picture shape 1.91:1",
        ),
        sources=(
            "https://www.linkedin.com/help/lms/answer/a426534",
            "https://business.linkedin.com/advertise/ads/sponsored-content/single-image-ads-specs",
            "https://business.linkedin.com/advertise/ads/best-practices/maximize-your-budget",
        ),
        last_verified="2026-11-30",
    )
)


def validate_platform_ad(
    platform_id: str,
    ad: dict[str, Any] | Any,
    campaign: dict[str, Any] | Any | None = None,
) -> tuple[list[str], list[PlatformCheck]]:
    """Validates an ad dictionary (or object) against the platform's spec.

    Returns:
        (problems, checks):
            problems: list of blocking error messages (strings)
            checks: list of PlatformCheck objects with status 'ok', 'warn', or 'error'
    """
    spec = get_spec(platform_id)
    problems: list[str] = []
    checks: list[PlatformCheck] = []

    # Helper to read fields from dict or dataclass
    def get_val(obj: Any, key: str, default: Any = None) -> Any:
        if obj is None:
            return default
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)

    # 1. Selected variant or active variant text validation
    variants = get_val(ad, "variants") or []
    selected_idx = get_val(ad, "selected_variant", 0)
    variant: dict[str, Any] | Any = None
    if isinstance(variants, list) and len(variants) > 0:
        if 0 <= selected_idx < len(variants):
            variant = variants[selected_idx]
        else:
            variant = variants[0]
    elif isinstance(ad, dict) and ("headline" in ad or "primary_text" in ad):
        variant = ad

    headline = (get_val(variant, "headline") or "").strip()
    primary_text = (get_val(variant, "primary_text") or "").strip()
    description = (get_val(variant, "description") or "").strip()
    cta = get_val(variant, "call_to_action") or get_val(ad, "call_to_action")

    # Headline check
    h_len = len(headline)
    h_rec = spec.text.headline.recommended
    h_max = spec.text.headline.max
    if not headline:
        msg = f"{spec.name} ad requires a headline. Add one to continue."
        problems.append(msg)
        checks.append(PlatformCheck(name="headline", status="error", message=msg, field="headline"))
    elif h_len > h_max:
        over = h_len - h_max
        msg = (
            f"Headline is {h_len} characters. {spec.name} allows up to {h_max} "
            f"and works best under {h_rec}. Shorten it by {over}."
        )
        problems.append(msg)
        checks.append(PlatformCheck(name="headline", status="error", message=msg, field="headline"))
    elif h_len > h_rec:
        msg = f"Headline is {h_len} of {h_max} characters (recommended {h_rec} or fewer for best visibility)."
        checks.append(PlatformCheck(name="headline", status="warn", message=msg, field="headline"))
    else:
        msg = f"Headline is {h_len} of {h_max} characters."
        checks.append(PlatformCheck(name="headline", status="ok", message=msg, field="headline"))

    # Primary text check
    p_len = len(primary_text)
    p_rec = spec.text.primary_text.recommended
    p_max = spec.text.primary_text.max
    if not primary_text:
        msg = f"{spec.name} ad requires main text. Add text to continue."
        problems.append(msg)
        checks.append(PlatformCheck(name="primary_text", status="error", message=msg, field="primary_text"))
    elif p_len > p_max:
        over = p_len - p_max
        msg = (
            f"Primary text is {p_len} characters. {spec.name} allows up to {p_max} "
            f"and works best under {p_rec}. Shorten it by {over}."
        )
        problems.append(msg)
        checks.append(PlatformCheck(name="primary_text", status="error", message=msg, field="primary_text"))
    elif p_len > p_rec:
        msg = (
            f"Primary text is {p_len} of {p_max} characters (recommended {p_rec} or fewer before 'see more')."
        )
        checks.append(PlatformCheck(name="primary_text", status="warn", message=msg, field="primary_text"))
    else:
        msg = f"Primary text is {p_len} of {p_max} characters."
        checks.append(PlatformCheck(name="primary_text", status="ok", message=msg, field="primary_text"))

    # Description check
    d_len = len(description)
    d_rec = spec.text.description.recommended
    d_max = spec.text.description.max
    if d_len > d_max:
        over = d_len - d_max
        msg = (
            f"Description is {d_len} characters. {spec.name} allows up to {d_max} "
            f"and works best under {d_rec}. Shorten it by {over}."
        )
        problems.append(msg)
        checks.append(PlatformCheck(name="description", status="error", message=msg, field="description"))
    elif d_len > d_rec:
        msg = f"Description is {d_len} of {d_max} characters (recommended {d_rec} or fewer)."
        checks.append(PlatformCheck(name="description", status="warn", message=msg, field="description"))
    elif d_len > 0:
        msg = f"Description is {d_len} of {d_max} characters."
        checks.append(PlatformCheck(name="description", status="ok", message=msg, field="description"))
    else:
        checks.append(
            PlatformCheck(
                name="description", status="ok", message="Description optional", field="description"
            )
        )

    # Call to action check
    if cta and cta not in spec.cta_options:
        msg = f"Button '{cta}' is not allowed for {spec.name}. Choose from: {', '.join(spec.cta_options)}."
        problems.append(msg)
        checks.append(
            PlatformCheck(name="call_to_action", status="error", message=msg, field="call_to_action")
        )
    elif cta:
        checks.append(
            PlatformCheck(
                name="call_to_action", status="ok", message=f"Button: {cta}", field="call_to_action"
            )
        )
    else:
        checks.append(
            PlatformCheck(
                name="call_to_action", status="warn", message="No button selected", field="call_to_action"
            )
        )

    # Media check (image or video required for ads)
    image_id = get_val(ad, "image_id")
    if spec.media.required and not image_id:
        msg = f"{spec.name} ads need a picture or video. Add one to continue."
        problems.append(msg)
        checks.append(PlatformCheck(name="media_present", status="error", message=msg, field="image_id"))
    else:
        checks.append(
            PlatformCheck(name="media_present", status="ok", message="Picture ready", field="image_id")
        )

    # Aspect ratio check
    ratio = get_val(ad, "ratio") or spec.media.image.default_ratio
    allowed_ratios = spec.media.image.allowed_ratios
    if ratio not in allowed_ratios:
        msg = f"Image ratio '{ratio}' is not allowed for {spec.name}. Allowed: {', '.join(allowed_ratios)}."
        problems.append(msg)
        checks.append(PlatformCheck(name="aspect_ratio", status="error", message=msg, field="ratio"))
    else:
        checks.append(
            PlatformCheck(name="aspect_ratio", status="ok", message=f"Image ratio: {ratio}", field="ratio")
        )

    # Budget checks
    overrides = get_val(ad, "overrides") or {}
    daily_budget = get_val(overrides, "daily_budget_minor")
    if daily_budget is None and campaign:
        daily_budget = get_val(campaign, "daily_budget_minor")

    if daily_budget is not None:
        max_minor = spec.budget.max_daily_setting * 100
        if daily_budget > max_minor:
            msg = f"Daily budget exceeds the maximum allowed setting of {spec.budget.max_daily_setting}."
            problems.append(msg)
            checks.append(
                PlatformCheck(name="budget", status="error", message=msg, field="daily_budget_minor")
            )
        elif daily_budget <= 0:
            msg = "Daily budget must be greater than zero."
            problems.append(msg)
            checks.append(
                PlatformCheck(name="budget", status="error", message=msg, field="daily_budget_minor")
            )
        else:
            checks.append(
                PlatformCheck(
                    name="budget", status="ok", message="Budget inside limits", field="daily_budget_minor"
                )
            )

    # Days check
    start_date = get_val(overrides, "start_date") or (get_val(campaign, "start_date") if campaign else None)
    end_date = get_val(overrides, "end_date") or (get_val(campaign, "end_date") if campaign else None)
    if start_date and end_date:
        from datetime import date

        try:
            d_start = date.fromisoformat(str(start_date)[:10])
            d_end = date.fromisoformat(str(end_date)[:10])
            days_count = (d_end - d_start).days
            if days_count < spec.days.min:
                msg = f"Campaign length ({days_count} days) is less than the minimum {spec.days.min} day."
                problems.append(msg)
                checks.append(PlatformCheck(name="days", status="error", message=msg, field="end_date"))
            elif days_count > spec.days.max_setting:
                msg = (
                    f"Campaign length ({days_count} days) exceeds maximum setting "
                    f"of {spec.days.max_setting} days."
                )
                problems.append(msg)
                checks.append(PlatformCheck(name="days", status="error", message=msg, field="end_date"))
            else:
                checks.append(
                    PlatformCheck(
                        name="days",
                        status="ok",
                        message=f"Campaign length: {days_count} days",
                        field="end_date",
                    )
                )
        except Exception:
            pass

    return problems, checks
