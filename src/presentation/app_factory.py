from __future__ import annotations

import time
import uuid

from fastapi import FastAPI, Request

from application.container import Container
from infrastructure.services.correlation import reset_correlation_id, set_correlation_id
from infrastructure.services.logger import get_structured_logger
from infrastructure.services.metrics import get_metrics_collector
from presentation.api.health import health_router
from presentation.api.metrics import metrics_router
from presentation.api.router import api_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="TikTok Automation API",
        description="Enterprise-grade architecture for video processing",
        version="1.0.0",
    )

    container = Container()
    app.container = container
    
    # Wire the container to the routers
    import presentation.api.router as api_router_module
    
    container.wire(modules=[
        api_router_module,
    ])

    app.include_router(api_router)
    app.include_router(health_router)
    app.include_router(metrics_router)

    @app.middleware("http")
    async def add_observability(request: Request, call_next):
        correlation_id = request.headers.get("X-Correlation-Id") or str(uuid.uuid4())
        token = set_correlation_id(correlation_id)
        logger = get_structured_logger("api")
        metrics = get_metrics_collector()
        operation = f"{request.method} {request.url.path}"
        start = time.perf_counter()
        logger.log("INFO", "request.started", {"operation": operation})

        try:
            response = await call_next(request)
        except Exception as exc:
            duration = time.perf_counter() - start
            labels = {
                "service_name": "api",
                "operation_type": operation,
                "status": "500",
            }
            metrics.inc_counter("total_api_calls", labels=labels)
            metrics.observe_histogram("api_response_time_seconds", duration, labels=labels)
            logger.log("ERROR", "request.failed", {"operation": operation, "error": str(exc)})
            reset_correlation_id(token)
            raise

        duration = time.perf_counter() - start
        response.headers["X-Correlation-Id"] = correlation_id
        labels = {
            "service_name": "api",
            "operation_type": operation,
            "status": str(response.status_code),
        }
        metrics.inc_counter("total_api_calls", labels=labels)
        metrics.observe_histogram("api_response_time_seconds", duration, labels=labels)
        logger.log(
            "INFO",
            "request.completed",
            {"operation": operation, "status": response.status_code, "duration": duration},
        )
        reset_correlation_id(token)
        return response

    return app
