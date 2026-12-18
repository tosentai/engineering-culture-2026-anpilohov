"""Зведення за статусами та експорт подій у CSV."""

import csv
import io
from collections import Counter

from fastapi import APIRouter, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")


def build_csv(items: list[Item]) -> str:
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow((item.id, item.title, item.status.value, item.created_at.isoformat()))
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv() -> Response:
    return Response(
        content=build_csv(storage.list_all()),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="items.csv"'},
    )
