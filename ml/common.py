"""Shared ML code: preprocessing and model definition.

Used by training (Colab), evaluation, and later the backend, so an image is
ALWAYS preprocessed the same way it was during training.
"""
from torch import nn
from torchvision import models, transforms

IMAGE_SIZE = 224
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def get_train_transforms():
    """Random changes during training make the model more robust."""
    return transforms.Compose([
        transforms.RandomResizedCrop(IMAGE_SIZE, scale=(0.6, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


def get_eval_transforms():
    """Deterministic preprocessing for validation, testing, and real predictions."""
    return transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(IMAGE_SIZE),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])


def build_model(num_classes: int, pretrained: bool = True) -> nn.Module:
    """MobileNetV2 with a new final layer for our classes."""
    weights = models.MobileNet_V2_Weights.IMAGENET1K_V1 if pretrained else None
    model = models.mobilenet_v2(weights=weights)
    in_features = model.classifier[1].in_features  # 1280
    model.classifier[1] = nn.Linear(in_features, num_classes)
    return model


def freeze_backbone(model: nn.Module) -> None:
    """Stage 1: keep the pretrained feature layers fixed; only the head learns."""
    for param in model.features.parameters():
        param.requires_grad = False


def unfreeze_last_blocks(model: nn.Module, n_blocks: int = 3) -> None:
    """Stage 2: let the last few feature blocks adapt to plant images."""
    for block in model.features[-n_blocks:]:
        for param in block.parameters():
            param.requires_grad = True


def count_trainable_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
