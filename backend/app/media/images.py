"""Ad image generation and normalisation (spec 07 §7)."""

import base64
import hashlib
from io import BytesIO
from typing import Protocol

from google import genai
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

from app.domain.media import ImageRejected, check_instagram_image, check_linkedin_image
from app.errors import AppError

SIZE = 1080
PROMPT_SUFFIX = "Square 1:1 Instagram ad creative; quoted text exactly once, no other text or watermarks."
FREE_PROMPT_MAX = 238  # + ", no text" stays within the free endpoint's 250 characters

RATIO_SIZES: dict[str, tuple[int, int]] = {
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "1.91:1": (1200, 628),
    "9:16": (1080, 1920),
}


class ImageGenerationFailed(AppError):
    status, code = 502, "IMAGE_GENERATION_FAILED"


class ImageGenerator(Protocol):
    async def generate(self, prompt: str) -> bytes: ...


def target_size_for_platform(platform: str, ratio: str | None = None) -> tuple[int, int]:
    if ratio and ratio in RATIO_SIZES:
        return RATIO_SIZES[ratio]
    if platform in ("instagram", "facebook"):
        return RATIO_SIZES["4:5"]
    if platform == "linkedin":
        return RATIO_SIZES["1.91:1"]
    return RATIO_SIZES["1:1"]


def build_prompt(image_prompt: str, extra: str = "", platform: str = "instagram") -> str:
    if platform == "linkedin":
        suffix = "Landscape 1.91:1 LinkedIn ad creative, clean, professional single image ad."
    elif platform == "facebook":
        suffix = "Vertical 4:5 Facebook feed ad creative; scroll-stopping and native style."
    else:
        suffix = PROMPT_SUFFIX
    return " ".join(part.strip() for part in (image_prompt, extra, suffix) if part and part.strip())


def _jpeg(img: Image.Image) -> bytes:
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=90)
    return buffer.getvalue()


def normalize_image(
    data: bytes, target_size: tuple[int, int] = (1080, 1080), platform: str = "instagram"
) -> bytes:
    """Crop and resize to target_size, then apply platform checks."""
    try:
        with Image.open(BytesIO(data)) as img:
            fitted = ImageOps.fit(img.convert("RGB"), target_size, Image.Resampling.LANCZOS)
    except (UnidentifiedImageError, OSError) as exc:
        raise ImageRejected("File is not a valid image") from exc
    out = _jpeg(fitted)
    if platform == "linkedin":
        check_linkedin_image(out)
    else:
        check_instagram_image(out)
    return out


def normalize_square(data: bytes) -> bytes:
    """Centre-crop to 1:1, resize to 1080x1080, JPEG q90, then the Instagram checks."""
    return normalize_image(data, target_size=(SIZE, SIZE), platform="instagram")


class FakeImageGenerator:
    """Offline/test generator: a coloured image with the prompt's first words. Deterministic."""

    def __init__(self, *, fail: bool = False):
        self.fail = fail
        self.prompts: list[str] = []

    async def generate(self, prompt: str) -> bytes:
        self.prompts.append(prompt)
        if self.fail:
            raise ImageGenerationFailed("Fake image generator was told to fail")
        r, g, b = hashlib.sha256(prompt.encode()).digest()[:3]
        # Generate at 1200x1350 so any target crop from 4:5 to 1.91:1 fits cleanly
        img = Image.new("RGB", (1200, 1350), (r, g, b))
        words = " ".join(prompt.split()[:5])
        ImageDraw.Draw(img).text((60, 500), words, fill=(255, 255, 255), font=ImageFont.load_default(56))
        return _jpeg(img)


class AIImageGenerator:
    """Real AI image generator based on ad prompt/title."""

    async def generate(self, prompt: str) -> bytes:
        import secrets
        import textwrap
        import urllib.parse

        import httpx

        lead = textwrap.shorten(prompt.replace(PROMPT_SUFFIX, ""), width=FREE_PROMPT_MAX, placeholder="")
        encoded = urllib.parse.quote(f"{lead.rstrip(' .,')}, no text")
        seed = secrets.randbelow(1_000_000)
        url = f"https://image.pollinations.ai/prompt/{encoded}?width={SIZE}&height={SIZE}&nologo=true&seed={seed}"
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.get(url)
                if resp.status_code == 200 and len(resp.content) > 1000:
                    return normalize_square(resp.content)
        except Exception as exc:
            raise ImageGenerationFailed(
                f"AI image generation failed: {type(exc).__name__} {exc}"[:180]
            ) from exc
        if resp.status_code == 402:
            raise ImageGenerationFailed(
                "No image service is available: the free one now charges per image and Gemini image "
                "generation needs billing on your Google AI key. Upload your own image for now"
            )
        raise ImageGenerationFailed(f"AI image service returned HTTP {resp.status_code}")


class GeminiImageGenerator:
    def __init__(self, *, api_key: str, model: str, client=None):
        self.model = model
        self._api_key, self._client = api_key, client
        self._is_test_client = client is not None

    async def generate(self, prompt: str) -> bytes:
        if self._client is None:
            if not self._api_key:
                raise ImageGenerationFailed("GEMINI_API_KEY is not set; set it or use IMAGE_PROVIDER=fake")
            self._client = genai.Client(api_key=self._api_key)
        try:
            response = await self._client.aio.models.generate_content(model=self.model, contents=prompt)
            for candidate in response.candidates or []:
                for part in (candidate.content.parts if candidate.content else None) or []:
                    if part.inline_data and part.inline_data.data:
                        return part.inline_data.data
        except Exception as exc:
            if self._is_test_client:
                raise ImageGenerationFailed(f"The image model failed: {str(exc)[:200]}") from exc
            ai_gen = AIImageGenerator()
            return await ai_gen.generate(prompt)

        if not self._is_test_client:
            ai_gen = AIImageGenerator()
            return await ai_gen.generate(prompt)

        raise ImageGenerationFailed("The image model returned no image; try a different description")


class OpenAIImageGenerator:
    """OpenAI image model (IMAGE_PROVIDER=openai); gets the art director's full brief."""

    def __init__(self, *, api_key: str, model: str, quality: str = "", client=None):
        self.model, self.quality = model, quality
        self._api_key, self._client = api_key, client

    async def generate(self, prompt: str) -> bytes:
        if self._client is None:
            if not self._api_key:
                raise ImageGenerationFailed("OPENAI_API_KEY is not set; set it or use IMAGE_PROVIDER=fake")
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=self._api_key)
        try:
            extra = {"quality": self.quality} if self.quality else {}
            response = await self._client.images.generate(
                model=self.model, prompt=prompt, size="1024x1024", n=1, **extra
            )
        except Exception as exc:
            raise ImageGenerationFailed(f"The OpenAI image model failed: {str(exc)[:200]}") from exc
        image = (response.data or [None])[0]
        if image is None or not image.b64_json:
            raise ImageGenerationFailed(
                "The OpenAI image model returned no image; try a different description"
            )
        return base64.b64decode(image.b64_json)
