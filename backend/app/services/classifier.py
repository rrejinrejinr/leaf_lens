"""Load the trained model once and run predictions on prepared tensors.

MODEL_WEIGHTS_PATH in settings is relative to the backend/ folder (the same
way DATABASE_URL is), because uvicorn is always started from backend/.
"""
import json
import sys
import threading
from pathlib import Path

import torch
import torch.nn.functional as F

from app.config import settings

ML_DIR = Path(__file__).resolve().parents[3] / "ml"
if str(ML_DIR) not in sys.path:
    sys.path.insert(0, str(ML_DIR))

from common import build_model  # noqa: E402

_lock = threading.Lock()
_model = None
_class_names: list[str] = []


class ModelNotLoadedError(RuntimeError):
    """Raised when a prediction is requested before the model loaded successfully."""


def load_model() -> None:
    """Load weights and class names once. Safe to call more than once."""
    global _model, _class_names

    with _lock:
        if _model is not None:
            return  # already loaded

        # Resolved relative to the current working directory, which must be
        # backend/ (that's how uvicorn is started in this project).
        weights_path = Path(settings.MODEL_WEIGHTS_PATH).resolve()
        class_names_path = weights_path.parent / "class_names.json"

        if not weights_path.exists():
            raise ModelNotLoadedError(
                f"Model weights not found at {weights_path}. "
                "Train the model first (see ml/train.py) and place the .pth file there."
            )
        if not class_names_path.exists():
            raise ModelNotLoadedError(f"class_names.json not found at {class_names_path}.")

        class_names = json.loads(class_names_path.read_text())
        model = build_model(num_classes=len(class_names), pretrained=False)
        state_dict = torch.load(weights_path, map_location="cpu")
        model.load_state_dict(state_dict)
        model.eval()

        _model = model
        _class_names = class_names


def is_loaded() -> bool:
    return _model is not None


def predict(tensor) -> list[dict]:
    """Run inference on a prepared [1,3,224,224] tensor.

    Returns the top-3 predictions as a list of
    {"label": str, "crop": str, "disease": str, "confidence": float},
    sorted from most to least likely.
    """
    if _model is None:
        raise ModelNotLoadedError("Model is not loaded. Call load_model() first.")

    with torch.no_grad():
        logits = _model(tensor)
        probabilities = F.softmax(logits, dim=1)[0]

    top_probs, top_indices = torch.topk(probabilities, k=min(3, len(_class_names)))

    results = []
    for prob, index in zip(top_probs.tolist(), top_indices.tolist()):
        label = _class_names[index]
        crop, _, disease = label.partition("___")
        results.append({
            "label": label,
            "crop": crop.replace("_", " "),
            "disease": disease.replace("_", " ") if disease else "Unknown",
            "confidence": round(prob, 4),
        })
    return results