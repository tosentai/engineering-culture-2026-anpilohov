import io
import json
import logging
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from app import main
from app.observability import JsonFormatter, RequestMetrics, logger
from app.storage import storage


@pytest.fixture
def observed_service(monkeypatch):
    monkeypatch.setattr(main, "metrics", RequestMetrics())
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    try:
        yield TestClient(main.app, raise_server_exceptions=False), stream
    finally:
        logger.removeHandler(handler)
        handler.close()


def test_request_logs_and_metrics_match_responses(observed_service):
    client, stream = observed_service
    storage.clear()

    healthy = client.get("/health")
    missing = client.get("/items/999")
    snapshot = client.get("/metrics").json()

    rows = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert len(rows) == 3
    assert [row["event"] for row in rows] == ["request"] * 3
    assert [(row["status"], row["level"]) for row in rows] == [
        (200, "info"),
        (404, "warning"),
        (200, "info"),
    ]
    assert healthy.headers["X-Request-ID"] == rows[0]["request_id"]
    assert missing.headers["X-Request-ID"] == rows[1]["request_id"]
    assert len({row["request_id"] for row in rows}) == 3
    assert all(datetime.fromisoformat(row["ts"]).tzinfo == UTC for row in rows)
    assert snapshot["requests_total"] == 2
    assert snapshot["errors_total"] == 0
    assert snapshot["status_codes"] == {"200": 1, "404": 1}
    assert snapshot["duration_ms_p95"] == max(row["duration_ms"] for row in rows[:2])


def test_unhandled_error_is_counted_and_keeps_its_request_id(observed_service, monkeypatch):
    client, stream = observed_service

    def fail_to_read_items():
        raise RuntimeError("fixture")

    monkeypatch.setattr(storage, "list_all", fail_to_read_items)
    response = client.get("/items")
    snapshot = client.get("/metrics").json()

    rows = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert len(rows) == 2
    assert response.status_code == 500
    assert response.headers["X-Request-ID"] == rows[0]["request_id"]
    assert rows[0]["path"] == "/items"
    assert rows[0]["status"] == 500
    assert rows[0]["level"] == "error"
    assert rows[0]["error"] == "RuntimeError"
    assert snapshot["requests_total"] == snapshot["errors_total"] == 1
    assert snapshot["status_codes"] == {"500": 1}
