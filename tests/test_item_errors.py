from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_reading_missing_event_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_creating_event_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []
