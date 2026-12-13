"""Evaluate the trained plant disease classifier.

Loads the saved weights and runs the validation set through the model,
producing per-class precision/recall/F1 and a confusion matrix.

Usage (run in the same place train.py was run, e.g. Colab):
    python evaluate.py --data_root /content/data --artifacts_dir /content/drive/MyDrive/agri-assistant-artifacts
"""
import argparse
import json
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from torchvision import datasets

from common import build_model, get_eval_transforms


def find_split_dir(root, names):
    for path in sorted(Path(root).rglob("*")):
        if path.is_dir() and path.name in names:
            return path
    raise SystemExit(f"Could not find a folder named one of {names} under {root}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_root", required=True)
    parser.add_argument("--artifacts_dir", required=True,
                        help="Folder containing mobilenetv2_plant_disease.pth and class_names.json")
    parser.add_argument("--batch_size", type=int, default=64)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    artifacts_dir = Path(args.artifacts_dir)
    class_names = json.loads((artifacts_dir / "class_names.json").read_text())
    num_classes = len(class_names)
    print(f"Loaded {num_classes} class names")

    model = build_model(num_classes=num_classes, pretrained=False)
    state_dict = torch.load(artifacts_dir / "mobilenetv2_plant_disease.pth", map_location=device)
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()

    valid_dir = find_split_dir(args.data_root, {"valid", "val"})
    dataset = datasets.ImageFolder(valid_dir, transform=get_eval_transforms())
    assert dataset.classes == class_names, (
        "Validation folder's class order does not match class_names.json. "
        "Something about the dataset or artifacts does not match."
    )
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=False, num_workers=2)

    # Confusion matrix: rows = true class, columns = predicted class
    confusion = torch.zeros(num_classes, num_classes, dtype=torch.long)

    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            outputs = model(images)
            preds = outputs.argmax(dim=1).cpu()
            for true_label, pred_label in zip(labels, preds):
                confusion[true_label, pred_label] += 1

    total = confusion.sum().item()
    correct = confusion.diag().sum().item()
    overall_accuracy = correct / total
    print(f"\nOverall accuracy on validation set: {overall_accuracy:.4f} ({correct}/{total})")

    # Per-class precision, recall, F1
    results = []
    for i, name in enumerate(class_names):
        true_positive = confusion[i, i].item()
        support = confusion[i, :].sum().item()          # how many real examples of this class
        predicted_count = confusion[:, i].sum().item()   # how many times the model predicted this class

        precision = true_positive / predicted_count if predicted_count > 0 else 0.0
        recall = true_positive / support if support > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

        results.append({
            "class": name,
            "support": support,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        })

    results.sort(key=lambda r: r["f1"])  # worst classes first, easiest to spot problems

    print("\nPer-class metrics (worst F1 first):")
    print(f"{'class':45} {'support':>8} {'precision':>10} {'recall':>8} {'f1':>8}")
    for r in results:
        print(f"{r['class']:45} {r['support']:>8} {r['precision']:>10.4f} {r['recall']:>8.4f} {r['f1']:>8.4f}")

    macro_f1 = sum(r["f1"] for r in results) / len(results)
    print(f"\nMacro-averaged F1 (unweighted mean across classes): {macro_f1:.4f}")

    # Top confused pairs: which classes get mixed up with which, excluding the diagonal
    confusions = []
    for i in range(num_classes):
        for j in range(num_classes):
            if i != j and confusion[i, j] > 0:
                confusions.append((confusion[i, j].item(), class_names[i], class_names[j]))
    confusions.sort(reverse=True)

    print("\nTop 10 most confused pairs (true -> predicted, count):")
    for count, true_name, pred_name in confusions[:10]:
        print(f"  {true_name:40} -> {pred_name:40} : {count}")

    # Save everything to a JSON file for the record
    output = {
        "overall_accuracy": overall_accuracy,
        "macro_f1": macro_f1,
        "per_class": results,
        "top_confusions": [
            {"true": t, "predicted": p, "count": c} for c, t, p in confusions[:20]
        ],
    }
    out_path = artifacts_dir / "evaluation_report.json"
    out_path.write_text(json.dumps(output, indent=2))
    print(f"\nSaved full report to {out_path}")


if __name__ == "__main__":
    main()