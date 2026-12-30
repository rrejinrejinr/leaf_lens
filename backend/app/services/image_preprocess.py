"""Prepare an uploaded image for the classifier.

Replicates the EXACT same eval transform as training (ml/common.py's
get_eval_transforms()), using PIL + numpy instead of torchvision, so the
deployed service does not need torch -- this keeps memory usage low enough
for constrained hosts like Render's free tier. A prediction must never be
skewed by training/serving using different resizing or normalization, so
these constants and steps are kept in lockstep with ml/common.py by hand.
"""
import io

import numpy as np
from PIL import Image, ImageOps

IMAGE_SIZE = 224
RESIZE_SHORT_SIDE = 256
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def _resize_short_side(img: Image.Image, size: int) -> Image.Image:
    """Mirrors torchvision.transforms.Resize(size): shorter edge -> size,
    aspect ratio preserved."""
    w, h = img.size
    if w <= h:
        new_w = size
        new_h = round(h * size / w)
    else:
        new_h = size
        new_w = round(w * size / h)
    return img.resize((new_w, new_h), Image.BILINEAR)


def _center_crop(img: Image.Image, size: int) -> Image.Image:
    """Mirrors torchvision.transforms.CenterCrop(size)."""
    w, h = img.size
    left = (w - size) // 2
    top = (h - size) // 2
    return img.crop((left, top, left + size, top + size))


def prepare_tensor(image_bytes: bytes) -> np.ndarray:
    """Turn raw image bytes into the exact array shape the model expects.

    Mirrors ml/common.py's get_eval_transforms() exactly: resize short side
    to 256, center-crop 224x224, scale to [0,1], normalize with ImageNet
    mean/std. Also fixes phone-photo rotation (EXIF orientation), which
    training images do not need but real uploads often do.
    """
    with Image.open(io.BytesIO(image_bytes)) as img:
        img = ImageOps.exif_transpose(img)  # undo phone rotation metadata
        img = img.convert("RGB")             # drop alpha channel / grayscale, etc.
        img = _resize_short_side(img, RESIZE_SHORT_SIDE)
        img = _center_crop(img, IMAGE_SIZE)
        arr = np.asarray(img, dtype=np.float32) / 255.0  # HWC, scaled to [0,1]
        arr = (arr - IMAGENET_MEAN) / IMAGENET_STD        # normalize per channel
        arr = arr.transpose(2, 0, 1)                      # HWC -> CHW
        arr = np.expand_dims(arr, axis=0).astype(np.float32)  # add batch dim
    return arr


def estimate_blur_score(image_bytes: bytes) -> float:
    """A cheap blur heuristic using Pillow only (no OpenCV dependency yet).

    Returns the variance of a Laplacian-like edge filter. Lower values mean
    a blurrier image. This is a heuristic, not a guarantee, and is labelled
    as such wherever it is shown to the user.
    """
    from PIL import ImageFilter

    with Image.open(io.BytesIO(image_bytes)) as img:
        gray = img.convert("L").resize((256, 256))
        edges = gray.filter(ImageFilter.FIND_EDGES)
        arr = np.asarray(edges, dtype=np.float32)
        return float(arr.var())