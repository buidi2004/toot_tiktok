from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException

from infrastructure.database.session import check_db_health
from infrastructure.queue.broker import check_broker_health
from infrastructure.services.redis_client import check_redis_health

health_router = APIRouter(prefix="/health")


@health_router.get("/live")
async def health_live() -> dict:
    return {"status": "ok"}


@health_router.get("/ready")
async def health_ready() -> dict:
    checks: dict[str, str] = {}
    errors: dict[str, str] = {}

    try:
        await check_db_health()
        checks["database"] = "ok"
    except Exception as exc:  # pragma: no cover - defensive
        errors["database"] = str(exc)

    try:
        await check_redis_health()
        checks["redis"] = "ok"
    except Exception as exc:  # pragma: no cover - defensive
        errors["redis"] = str(exc)

    try:
        await asyncio.to_thread(check_broker_health)
        checks["rabbitmq"] = "ok"
    except Exception as exc:  # pragma: no cover - defensive
        errors["rabbitmq"] = str(exc)

    if errors:
        raise HTTPException(
            status_code=503,
            detail={"status": "error", "checks": checks, "errors": errors},
        )

    return {"status": "ok", "checks": checks}
