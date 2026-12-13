from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_removes_event_from_list():
    storage.clear()
    item = client.post("/items", json={"title": "Кінопоказ"}).json()
    other = client.post("/items", json={"title": "Читацький клуб"}).json()

    response = client.delete(f"/items/{item['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/items").json() == [other]


def test_repeated_delete_returns_404():
    storage.clear()
    item = client.post("/items", json={"title": "Кінопоказ"}).json()
    assert client.delete(f"/items/{item['id']}").status_code == 204

    response = client.delete(f"/items/{item['id']}")

    assert response.status_code == 404
