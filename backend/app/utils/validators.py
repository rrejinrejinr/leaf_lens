import io
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError

from app.config import settings
from app.utils.errors import (
    FileTooLargeError,
    InvalidImageError,
    UnsupportedFileTypeError,
)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


@dataclass
class ValidatedImage:
    data: bytes
    width: int
    height: int
    format: str


async def read_and_validate_image(file: UploadFile) -> ValidatedImage:
    """Read an uploaded file and make sure it is a usable image.

    Raises an AppError subclass with a clear message if anything is wrong.
    """
    # 1. Check the file extension.
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileTypeError(
            "Unsupported file type. Please upload a JPG, PNG, or WEBP image."
        )

    # 2. Read at most (limit + 1) bytes, so a huge file never fills memory.
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    data = await file.read(max_bytes + 1)

    if len(data) == 0:
        raise InvalidImageError("The uploaded file is empty.")
    if len(data) > max_bytes:
        raise FileTooLargeError(
            f"The file is too large. Maximum size is {settings.MAX_UPLOAD_MB} MB."
        )

    # 3. Check that the bytes really are an image (do not trust the filename).
    try:
        with Image.open(io.BytesIO(data)) as img:
            image_format = img.format
            width, height = img.size

            if image_format not in ALLOWED_FORMATS:
                raise InvalidImageError(
                    "Unsupported image format. Please upload a JPG, PNG, or WEBP image."
                )
            if width * height > settings.MAX_IMAGE_PIXELS:
                raise InvalidImageError("The image dimensions are too large.")
            if min(width, height) < settings.MIN_IMAGE_SIDE:
                raise InvalidImageError(
                    f"The image is too small. Both sides must be at least "
                    f"{settings.MIN_IMAGE_SIDE} pixels."
                )

            img.load()  # fully decode; fails on truncated or corrupted files
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise InvalidImageError("The file is not a valid or readable image.")

    return ValidatedImage(data=data, width=width, height=height, format=image_format)