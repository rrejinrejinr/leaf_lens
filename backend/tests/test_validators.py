import io
import os

from fastapi.testclient import TestClient
from PIL import Image

from app.config import settings
from app.main import app

client = TestClient(app)
URL = f"{settings.API_V1_PREFIX}/predict"


def make_image_bytes(fmt="PNG", size=(224, 224)):
    """Create a random-noise image in memory (noise does not compress, so sizes stay realistic)."""
    image = Image.frombytes("RGB", size, os.urandom(size[0] * size[1] * 3))
    buffer = io.BytesIO()
    image.save(buffer, format=fmt)
    return buffer.getvalue()


def upload(filename, data, content_type="image/png"):
    return client.post(URL, files={"file": (filename, data, content_type)})


def test_valid_image_returns_a_prediction():
    response = upload("leaf.png", make_image_bytes("PNG"))
    assert response.status_code == 200
    body = response.json()
    assert body["status"] in ("confident", "uncertain")
    assert len(body["top_predictions"]) >= 1
    assert 0.0 <= body["top_predictions"][0]["confidence"] <= 1.0


def test_valid_jpeg_is_accepted():
    response = upload("leaf.jpg", make_image_bytes("JPEG"), "image/jpeg")
    assert response.status_code == 200


def test_empty_file_is_rejected():
    response = upload("leaf.png", b"")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_image"


def test_wrong_extension_is_rejected():
    response = upload("notes.txt", b"hello", "text/plain")
    assert response.status_code == 415
    assert response.json()["error"]["code"] == "unsupported_file_type"


def test_fake_image_is_rejected():
    response = upload("leaf.jpg", b"this is not an image", "image/jpeg")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_image"


def test_too_large_file_is_rejected():
    too_big = b"0" * (settings.MAX_UPLOAD_MB * 1024 * 1024 + 1)
    response = upload("leaf.jpg", too_big, "image/jpeg")
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "file_too_large"


def test_too_small_image_is_rejected():
    response = upload("tiny.png", make_image_bytes("PNG", size=(10, 10)))
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_image"


def test_truncated_image_is_rejected():
    data = make_image_bytes("PNG")
    response = upload("broken.png", data[: len(data) // 2])
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "invalid_image"