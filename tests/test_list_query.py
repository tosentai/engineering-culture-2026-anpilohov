from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_list_combines_status_and_reverse_date_order():
    storage.clear()
    earlier = client.post("/items", json={"title": "Виставка", "status": "done"}).json()
    client.post("/items", json={"title": "Кінопоказ"})
    later = client.post("/items", json={"title": "Читацький клуб", "status": "done"}).json()

    response = client.get("/items", params={"status": "done", "sort": "-created_at"})

    assert response.status_code == 200
    assert response.json() == [later, earlier]
