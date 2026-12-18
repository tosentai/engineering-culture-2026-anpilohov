import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_events_by_status():
    storage.clear()
    client.post("/items", json={"title": "Виставка"})
    client.post("/items", json={"title": "Концерт", "status": "done"})

    response = client.get("/reports/summary")

    assert response.status_code == 200
    assert response.json() == {"new": 1, "done": 1}


def test_export_returns_created_event_as_csv(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()
    created = client.post("/items", json={"title": 'Концерт, серія "Вечір"'}).json()

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert list(csv.DictReader(io.StringIO(response.text))) == [
        {
            "id": str(created["id"]),
            "title": created["title"],
            "status": created["status"],
            "created_at": created["created_at"].replace("Z", "+00:00"),
        },
    ]


def test_export_does_not_write_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    storage.clear()

    response = client.get("/reports/export.csv", params={"filename": "requested.csv"})

    assert response.status_code == 200
    assert list(tmp_path.iterdir()) == []
    assert response.headers["content-disposition"] == 'attachment; filename="items.csv"'
    assert response.text.splitlines() == ["id,title,status,created_at"]
