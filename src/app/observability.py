"""Структуровані логи й лічильники HTTP-запитів."""

import json
import logging
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from math import ceil
from threading import Lock
from typing import TypedDict

LATENCY_SAMPLE_SIZE = 4_096


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        fields = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        fields.update(getattr(record, "fields", {}))
        return json.dumps(fields, ensure_ascii=False)


logger = logging.getLogger("afisha")
if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
logger.setLevel(logging.INFO)
logger.propagate = False


class MetricsSnapshot(TypedDict):
    requests_total: int
    errors_total: int
    status_codes: dict[str, int]
    duration_ms_p95: float


class RequestMetrics:
    def __init__(self) -> None:
        self._status_codes: Counter[int] = Counter()
        self._durations: deque[float] = deque(maxlen=LATENCY_SAMPLE_SIZE)
        self._lock = Lock()

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self._status_codes[status] += 1
            self._durations.append(duration_ms)

    def snapshot(self) -> MetricsSnapshot:
        with self._lock:
            status_codes = self._status_codes.copy()
            durations = list(self._durations)

        durations.sort()
        p95 = durations[ceil(len(durations) * 0.95) - 1] if durations else 0.0
        return {
            "requests_total": sum(status_codes.values()),
            "errors_total": sum(count for status, count in status_codes.items() if status >= 500),
            "status_codes": {str(status): count for status, count in sorted(status_codes.items())},
            "duration_ms_p95": round(p95, 3),
        }
