from fastapi.testclient import TestClient

from app.main import app


def test_documentation():
    client = TestClient(app)
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    paths = client.get("/openapi.json").json()["paths"]
    assert set(paths["/items/{item_id}"]) == {"get", "put", "patch", "delete"}
    assert "post" in paths["/reservations/{reservation_id}/annuler"]
