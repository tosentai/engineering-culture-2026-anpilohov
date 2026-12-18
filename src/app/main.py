"""HTTP-ендпойнти сервісу."""

import logging
from collections.abc import Awaitable, Callable
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import PlainTextResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import MetricsSnapshot, RequestMetrics, logger
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
app.include_router(reports_router)
app.include_router(summary_router)

metrics = RequestMetrics()


@app.middleware("http")
async def observe_request(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    request_id = uuid4().hex
    request.state.request_id = request_id
    started = perf_counter()
    fields = {"request_id": request_id, "method": request.method, "path": request.url.path}
    try:
        response = await call_next(request)
    except Exception as error:
        record_request(fields, 500, started, error=type(error).__name__)
        raise

    response.headers["X-Request-ID"] = request_id
    record_request(fields, response.status_code, started)
    return response


def record_request(
    fields: dict[str, str], status: int, started: float, *, error: str | None = None
) -> None:
    duration_ms = (perf_counter() - started) * 1_000
    metrics.record(status, duration_ms)
    details: dict[str, str | int | float] = {
        **fields,
        "status": status,
        "duration_ms": round(duration_ms, 3),
    }
    if error is not None:
        details["error"] = error
    level = logging.INFO
    if status >= 500:
        level = logging.ERROR
    elif status >= 400:
        level = logging.WARNING
    logger.log(level, "request", extra={"fields": details})


@app.exception_handler(Exception)
async def internal_server_error(request: Request, _error: Exception) -> Response:
    return PlainTextResponse(
        "Internal Server Error",
        status_code=500,
        headers={"X-Request-ID": request.state.request_id},
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
async def get_metrics() -> MetricsSnapshot:
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None, sort: str = "created_at", q: str | None = None
) -> list[Item]:
    if sort not in {"created_at", "-created_at"}:
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=sort.startswith("-"))


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, request: Request) -> Item:
    item = storage.add(payload)
    logger.info(
        "item.created",
        extra={"fields": {"item_id": item.id, "request_id": request.state.request_id}},
    )
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204, response_class=Response)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
