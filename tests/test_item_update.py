import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_partial_update_preserves_other_fields():
    storage.clear()
    original = client.post(
        "/items", json={"title": "Кінопоказ", "description": "Відкрита подія"}
    ).json()

    response = client.patch(f"/items/{original['id']}", json={"status": "done"})

    assert response.status_code == 200
    assert response.json() == {**original, "status": "done"}
    assert client.get(f"/items/{original['id']}").json() == response.json()


def test_update_missing_item_returns_404():
    storage.clear()

    response = client.patch("/items/99", json={"title": "Нова назва"})

    assert response.status_code == 404


@pytest.mark.parametrize("field", ["title", "description", "status"])
def test_update_rejects_explicit_null(field):
    storage.clear()
    original = client.post("/items", json={"title": "Кінопоказ"}).json()

    response = client.patch(f"/items/{original['id']}", json={field: None})

    assert response.status_code == 422
    assert client.get(f"/items/{original['id']}").json() == original
