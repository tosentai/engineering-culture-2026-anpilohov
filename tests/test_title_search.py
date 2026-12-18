from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_title_search_ignores_case_and_combines_with_status_filter():
    storage.clear()
    matching = client.post("/items", json={"title": "Вечір ДЖАЗУ", "status": "done"}).json()
    client.post("/items", json={"title": "Джазова зустріч"})
    client.post("/items", json={"title": "Концерт", "description": "Джаз", "status": "done"})

    response = client.get("/items", params={"q": "дЖаЗ", "status": "done"})

    assert response.status_code == 200
    assert response.json() == [matching]


def test_empty_title_search_returns_the_regular_list():
    storage.clear()
    created = client.post("/items", json={"title": "Виставка"}).json()

    response = client.get("/items", params={"q": ""})

    assert response.status_code == 200
    assert response.json() == [created]
