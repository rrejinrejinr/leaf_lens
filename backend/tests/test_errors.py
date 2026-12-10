from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.utils.errors import register_error_handlers


def test_unexpected_errors_return_safe_json():
    test_app = FastAPI()
    register_error_handlers(test_app)

    @test_app.get("/boom")
    def boom():
        raise RuntimeError("secret internal detail")

    client = TestClient(test_app, raise_server_exceptions=False)
    response = client.get("/boom")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "secret" not in response.text