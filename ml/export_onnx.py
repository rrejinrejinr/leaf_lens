"""One-time conversion: export the trained MobileNetV2 weights to ONNX.

Run locally (with torch installed), from inside the ml/ folder:
    cd ml
    python export_onnx.py

This lets the deployed backend run inference with onnxruntime only,
without needing torch/torchvision in production -- much lower memory use,
which matters on constrained hosts like Render's free tier.
"""
import json
from pathlib import Path

import torch

from common import build_model

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"
WEIGHTS_PATH = ARTIFACTS_DIR / "mobilenetv2_plant_disease.pth"
CLASS_NAMES_PATH = ARTIFACTS_DIR / "class_names.json"
ONNX_PATH = ARTIFACTS_DIR / "mobilenetv2_plant_disease.onnx"


def main():
    class_names = json.loads(CLASS_NAMES_PATH.read_text())
    model = build_model(num_classes=len(class_names), pretrained=False)
    state_dict = torch.load(WEIGHTS_PATH, map_location="cpu")
    model.load_state_dict(state_dict)
    model.eval()

    dummy_input = torch.randn(1, 3, 224, 224)
    torch.onnx.export(
        model,
        dummy_input,
        str(ONNX_PATH),
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=18,
    )
    print(f"Exported ONNX model to {ONNX_PATH}")


if __name__ == "__main__":
    main()