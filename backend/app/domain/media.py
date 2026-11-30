from dataclasses import dataclass
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from app.domain.rules import (
    IMAGE_FORMATS,
    IMAGE_MAX_BYTES,
    IMAGE_MIN_WIDTH,
    IMAGE_RATIO_MAX,
    IMAGE_RATIO_MIN,
)

LINKEDIN_MAX_BYTES = 5 * 1024 * 1024
LINKEDIN_MIN_WIDTH = 400
LINKEDIN_FORMATS = ("JPEG", "PNG", "GIF")
LINKEDIN_RATIO_MIN = 0.75  # 4:5 is 0.8
LINKEDIN_RATIO_MAX = 2.0  # 1.91:1 is ~1.914


class ImageRejected(ValueError):
    pass


@dataclass(frozen=True)
class ImageInfo:
    width: int
    height: int
    format: str


def check_instagram_image(data: bytes) -> ImageInfo:
    if len(data) > IMAGE_MAX_BYTES:
        raise ImageRejected(f"Image is larger than {IMAGE_MAX_BYTES // (1024 * 1024)} MB")
    try:
        with Image.open(BytesIO(data)) as img:
            width, height, fmt = img.width, img.height, img.format
    except (UnidentifiedImageError, OSError) as exc:
        raise ImageRejected("File is not a valid image") from exc
    if fmt not in IMAGE_FORMATS:
        raise ImageRejected("Image must be JPEG or PNG")
    if width < IMAGE_MIN_WIDTH:
        raise ImageRejected(f"Image must be at least {IMAGE_MIN_WIDTH} px wide (1080 px recommended)")
    if not IMAGE_RATIO_MIN <= width / height <= IMAGE_RATIO_MAX:
        raise ImageRejected(
            "Image aspect ratio must be between 4:5 (portrait) and 1.91:1 (landscape); "
            "1:1 or 4:5 is recommended"
        )
    return ImageInfo(width, height, fmt)


def check_linkedin_image(data: bytes) -> ImageInfo:
    if len(data) > LINKEDIN_MAX_BYTES:
        raise ImageRejected(f"Image is larger than {LINKEDIN_MAX_BYTES // (1024 * 1024)} MB")
    try:
        with Image.open(BytesIO(data)) as img:
            width, height, fmt = img.width, img.height, img.format
    except (UnidentifiedImageError, OSError) as exc:
        raise ImageRejected("File is not a valid image") from exc
    if fmt not in LINKEDIN_FORMATS:
        raise ImageRejected("Image must be JPEG, PNG, or GIF for LinkedIn")
    if width < LINKEDIN_MIN_WIDTH:
        raise ImageRejected(f"Image must be at least {LINKEDIN_MIN_WIDTH} px wide for LinkedIn")
    if not LINKEDIN_RATIO_MIN <= width / height <= LINKEDIN_RATIO_MAX:
        raise ImageRejected("Image aspect ratio must be between 4:5 and 1.91:1 for LinkedIn single image ads")
    return ImageInfo(width, height, fmt)
