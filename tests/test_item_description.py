from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_create_limits_description_length():
    storage.clear()
    description = "а" * 2_000

    accepted = client.post("/items", json={"title": "Виставка", "description": description})
    rejected = client.post("/items", json={"title": "Виставка", "description": description + "а"})

    assert accepted.status_code == 201
    assert rejected.status_code == 422
    assert len(client.get("/items").json()) == 1


def test_update_limits_description_length_and_preserves_the_stored_value():
    storage.clear()
    item = client.post("/items", json={"title": "Виставка"}).json()
    url = f"/items/{item['id']}"
    description = "а" * 2_000

    accepted = client.patch(url, json={"description": description})
    rejected = client.patch(url, json={"description": description + "а"})

    assert accepted.status_code == 200
    assert rejected.status_code == 422
    assert client.get(url).json()["description"] == description
