import io

import pytest
from PIL import Image

from app.services.image_preprocess import estimate_blur_score, prepare_tensor


def make_jpeg_bytes(size=(500, 400), color=(40, 160, 70)):
    img = Image.new("RGB", size, color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_prepare_tensor_has_expected_shape():
    tensor = prepare_tensor(make_jpeg_bytes())
    assert tensor.shape == (1, 3, 224, 224)


def test_prepare_tensor_handles_grayscale_image():
    img = Image.new("L", (300, 300), color=128)  # grayscale, no alpha
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    tensor = prepare_tensor(buf.getvalue())
    assert tensor.shape == (1, 3, 224, 224)


def test_prepare_tensor_handles_rgba_image():
    img = Image.new("RGBA", (300, 300), color=(10, 200, 30, 128))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    tensor = prepare_tensor(buf.getvalue())
    assert tensor.shape == (1, 3, 224, 224)


def test_blur_score_is_higher_for_sharp_edges_than_flat_color():
    flat = make_jpeg_bytes(color=(100, 100, 100))

    # A checkerboard-like pattern has sharp edges, unlike a flat color image.
    img = Image.new("RGB", (256, 256))
    pixels = img.load()
    for x in range(256):
        for y in range(256):
            pixels[x, y] = (255, 255, 255) if (x // 16 + y // 16) % 2 == 0 else (0, 0, 0)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    sharp = buf.getvalue()

    assert estimate_blur_score(sharp) > estimate_blur_score(flat)