"""Load the trained model once and run predictions using ONNX Runtime.

Uses onnxruntime instead of torch/torchvision so the deployed service does
not need the full torch stack resident in memory -- this matters on
constrained hosts like Render's free tier. MODEL_WEIGHTS_PATH in settings
should point at the exported .onnx file (see ml/export_onnx.py).
"""
import json
import threading
from pathlib import Path

import numpy as np
import onnxruntime as ort

from app.config import settings

_lock = threading.Lock()
_session: ort.InferenceSession | None = None
_class_names: list[str] = []


class ModelNotLoadedError(RuntimeError):
    """Raised when a prediction is requested before the model loaded successfully."""


def load_model() -> None:
    """Load the ONNX model and class names once. Safe to call more than once."""
    global _session, _class_names

    with _lock:
        if _session is not None:
            return  # already loaded

        weights_path = Path(settings.MODEL_WEIGHTS_PATH).resolve()
        class_names_path = weights_path.parent / "class_names.json"

        if not weights_path.exists():
            raise ModelNotLoadedError(
                f"Model weights not found at {weights_path}. "
                "Train the model first (see ml/train.py), then run "
                "ml/export_onnx.py to produce the .onnx file."
            )
        if not class_names_path.exists():
            raise ModelNotLoadedError(f"class_names.json not found at {class_names_path}.")

        _class_names = json.loads(class_names_path.read_text())
        _session = ort.InferenceSession(str(weights_path), providers=["CPUExecutionProvider"])


def is_loaded() -> bool:
    return _session is not None


def _softmax(x: np.ndarray) -> np.ndarray:
    x = x - np.max(x)
    e = np.exp(x)
    return e / e.sum()


def predict(tensor: np.ndarray) -> list[dict]:
    """Run inference on a prepared [1,3,224,224] float32 numpy array.

    Returns the top-3 predictions as a list of
    {"label": str, "crop": str, "disease": str, "confidence": float},
    sorted from most to least likely.
    """
    if _session is None:
        raise ModelNotLoadedError("Model is not loaded. Call load_model() first.")

    input_name = _session.get_inputs()[0].name
    logits = _session.run(None, {input_name: tensor})[0][0]  # [num_classes]
    probabilities = _softmax(logits)

    k = min(3, len(_class_names))
    top_indices = np.argsort(probabilities)[::-1][:k]

    results = []
    for index in top_indices:
        label = _class_names[index]
        crop, _, disease = label.partition("___")
        results.append({
            "label": label,
            "crop": crop.replace("_", " "),
            "disease": disease.replace("_", " ") if disease else "Unknown",
            "confidence": round(float(probabilities[index]), 4),
        })
    return results