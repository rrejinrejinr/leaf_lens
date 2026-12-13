"""Prepare an uploaded image for the classifier.

Uses the EXACT same eval transform as training (ml/common.py), so a
prediction is never skewed by training/serving using different resizing
or normalization. This is the single most common bug in image ML
projects, so we import, never redefine, that logic.
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

# ml/ sits next to backend/, so add it to the import path once, here.
ML_DIR = Path(__file__).resolve().parents[3] / "ml"
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from common import get_eval_transforms  # noqa: E402  (import after sys.path edit, on purpose)

_eval_transform = get_eval_transforms()


def prepare_tensor(image_bytes: bytes):
    """Turn raw image bytes into the exact tensor shape the model expects.

    Mirrors ml/common.py's get_eval_transforms() exactly: resize short side
    to 256, center-crop 224x224, convert to tensor, normalize with ImageNet
    mean/std. Also fixes phone-photo rotation (EXIF orientation), which
    training images do not need but real uploads often do.
    """
    with Image.open(io.BytesIO(image_bytes)) as img:
        img = ImageOps.exif_transpose(img)  # undo phone rotation metadata
        img = img.convert("RGB")             # drop alpha channel / grayscale, etc.
        tensor = _eval_transform(img)
    return tensor.unsqueeze(0)  # add a batch dimension: [3,224,224] -> [1,3,224,224]


def estimate_blur_score(image_bytes: bytes) -> float:
    """A cheap blur heuristic using Pillow only (no OpenCV dependency yet).

    Returns the variance of a Laplacian-like edge filter. Lower values mean
    a blurrier image. This is a heuristic, not a guarantee, and is labelled
    as such wherever it is shown to the user.
    """
    from PIL import ImageFilter
    import numpy as np

    with Image.open(io.BytesIO(image_bytes)) as img:
        gray = img.convert("L").resize((256, 256))
        edges = gray.filter(ImageFilter.FIND_EDGES)
        arr = np.asarray(edges, dtype=np.float32)
        return float(arr.var())