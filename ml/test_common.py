import torch
from PIL import Image

from common import (
    IMAGE_SIZE,
    build_model,
    count_trainable_parameters,
    freeze_backbone,
    get_eval_transforms,
    get_train_transforms,
    unfreeze_last_blocks,
)

NUM_CLASSES = 38
HEAD_PARAMS = 1280 * NUM_CLASSES + NUM_CLASSES  # weights + biases of the final layer


def make_image(size=(500, 300)):
    return Image.new("RGB", size, color=(40, 160, 70))


def test_eval_transform_shape_for_non_square_image():
    tensor = get_eval_transforms()(make_image((500, 300)))
    assert tensor.shape == (3, IMAGE_SIZE, IMAGE_SIZE)


def test_train_transform_shape():
    tensor = get_train_transforms()(make_image())
    assert tensor.shape == (3, IMAGE_SIZE, IMAGE_SIZE)


def test_normalized_values_are_in_expected_range():
    tensor = get_eval_transforms()(make_image())
    assert torch.isfinite(tensor).all()
    assert tensor.min() >= -2.2 and tensor.max() <= 2.7


def test_model_outputs_one_score_per_class():
    model = build_model(NUM_CLASSES, pretrained=False)
    model.eval()
    with torch.no_grad():
        output = model(torch.zeros(2, 3, IMAGE_SIZE, IMAGE_SIZE))
    assert output.shape == (2, NUM_CLASSES)


def test_freeze_backbone_leaves_only_the_head_trainable():
    model = build_model(NUM_CLASSES, pretrained=False)
    freeze_backbone(model)
    assert count_trainable_parameters(model) == HEAD_PARAMS


def test_unfreeze_last_blocks_adds_trainable_parameters():
    model = build_model(NUM_CLASSES, pretrained=False)
    freeze_backbone(model)
    unfreeze_last_blocks(model, n_blocks=3)
    assert count_trainable_parameters(model) > HEAD_PARAMS
