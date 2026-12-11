"""Train a plant disease classifier with transfer learning (MobileNetV2).

Example (Colab):
    python train.py --data_root /content/data --out_dir /content/artifacts
Quick smoke test:
    python train.py --data_root /content/data --out_dir /content/artifacts \
        --max_per_class 20 --head_epochs 1 --finetune_epochs 1
"""
import argparse
import json
import time
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader, Subset
from torchvision import datasets

from common import (
    build_model,
    freeze_backbone,
    get_eval_transforms,
    get_train_transforms,
    unfreeze_last_blocks,
)

# Must match MODEL_WEIGHTS_PATH in backend/.env.example
WEIGHTS_FILENAME = "mobilenetv2_plant_disease.pth"


def find_split_dirs(root):
    """Find the 'train' and 'valid' folders anywhere under the dataset root."""
    train_dir = valid_dir = None
    for path in sorted(Path(root).rglob("*")):
        if not path.is_dir():
            continue
        if path.name == "train" and train_dir is None:
            train_dir = path
        if path.name in ("valid", "val") and valid_dir is None:
            valid_dir = path
    if train_dir is None or valid_dir is None:
        raise SystemExit(
            f"Could not find 'train' and 'valid' folders under {root}. "
            "Check the folder layout and tell me what you see."
        )
    return train_dir, valid_dir


def limit_per_class(dataset, max_per_class):
    """Keep at most N images per class (used only for quick smoke tests)."""
    if max_per_class <= 0:
        return dataset
    counts, keep = {}, []
    for index, (_, label) in enumerate(dataset.samples):
        if counts.get(label, 0) < max_per_class:
            keep.append(index)
            counts[label] = counts.get(label, 0) + 1
    return Subset(dataset, keep)


def run_epoch(model, loader, criterion, device, optimizer=None, backbone_frozen=False):
    """One pass over the data. Trains if an optimizer is given, otherwise evaluates."""
    training = optimizer is not None
    model.train(training)
    if training and backbone_frozen:
        # Keep BatchNorm statistics of the frozen backbone fixed.
        model.features.eval()

    total_loss, correct, total = 0.0, 0, 0
    with torch.set_grad_enabled(training):
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)

            if training:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

            total_loss += loss.item() * images.size(0)
            correct += (outputs.argmax(dim=1) == labels).sum().item()
            total += images.size(0)

    return total_loss / total, correct / total


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_root", required=True)
    parser.add_argument("--out_dir", default="artifacts")
    parser.add_argument("--head_epochs", type=int, default=3)
    parser.add_argument("--finetune_epochs", type=int, default=2)
    parser.add_argument("--batch_size", type=int, default=64)
    parser.add_argument("--max_per_class", type=int, default=0,
                        help="0 = use all images; e.g. 20 for a quick smoke test")
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    train_dir, valid_dir = find_split_dirs(args.data_root)
    train_full = datasets.ImageFolder(train_dir, transform=get_train_transforms())
    valid_full = datasets.ImageFolder(valid_dir, transform=get_eval_transforms())
    assert train_full.classes == valid_full.classes, "train and valid classes differ"

    class_names = train_full.classes
    print(f"Train folder: {train_dir} ({len(train_full)} images)")
    print(f"Valid folder: {valid_dir} ({len(valid_full)} images)")
    print(f"Number of classes: {len(class_names)}")

    train_data = limit_per_class(train_full, args.max_per_class)
    valid_data = limit_per_class(valid_full, args.max_per_class)
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True,
                              num_workers=2, pin_memory=True)
    valid_loader = DataLoader(valid_data, batch_size=args.batch_size, shuffle=False,
                              num_workers=2, pin_memory=True)

    model = build_model(num_classes=len(class_names), pretrained=True).to(device)
    criterion = nn.CrossEntropyLoss()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "class_names.json").write_text(json.dumps(class_names, indent=2))

    stages = [
        ("head", args.head_epochs, 1e-3),
        ("finetune", args.finetune_epochs, 1e-4),
    ]
    history, best_val_acc = [], 0.0

    for stage, epochs, lr in stages:
        if epochs == 0:
            continue
        if stage == "head":
            freeze_backbone(model)
        else:
            unfreeze_last_blocks(model, n_blocks=3)

        params = [p for p in model.parameters() if p.requires_grad]
        optimizer = torch.optim.Adam(params, lr=lr)
        print(f"\n--- Stage: {stage} | lr={lr} | "
              f"trainable parameters: {sum(p.numel() for p in params):,} ---")

        for epoch in range(1, epochs + 1):
            start = time.time()
            train_loss, train_acc = run_epoch(
                model, train_loader, criterion, device, optimizer,
                backbone_frozen=(stage == "head"),
            )
            val_loss, val_acc = run_epoch(model, valid_loader, criterion, device)

            history.append({
                "stage": stage, "epoch": epoch,
                "train_loss": round(train_loss, 4), "train_acc": round(train_acc, 4),
                "val_loss": round(val_loss, 4), "val_acc": round(val_acc, 4),
            })
            print(f"[{stage} {epoch}/{epochs}] "
                  f"train loss {train_loss:.4f} acc {train_acc:.4f} | "
                  f"val loss {val_loss:.4f} acc {val_acc:.4f} | "
                  f"{time.time() - start:.0f}s")

            if val_acc > best_val_acc:
                best_val_acc = val_acc
                torch.save(model.state_dict(), out_dir / WEIGHTS_FILENAME)
                print(f"  saved best model (val acc {val_acc:.4f})")

    (out_dir / "training_log.json").write_text(json.dumps(
        {"args": vars(args), "device": str(device),
         "best_val_acc": best_val_acc, "history": history}, indent=2))
    print(f"\nDone. Best validation accuracy: {best_val_acc:.4f}")


if __name__ == "__main__":
    main()
