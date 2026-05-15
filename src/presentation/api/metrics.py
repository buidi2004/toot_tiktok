from fastapi import APIRouter, Response

from infrastructure.services.metrics import CONTENT_TYPE_LATEST, get_metrics_payload

metrics_router = APIRouter()


@metrics_router.get("/metrics")
def metrics() -> Response:
    return Response(content=get_metrics_payload(), media_type=CONTENT_TYPE_LATEST)
