import os
from celery import Celery

broker_url = os.getenv("CELERY_BROKER_URL", "amqp://guest:guest@localhost:5672//")
result_backend = os.getenv("CELERY_RESULT_BACKEND", "rpc://")

celery_app = Celery(
    "tiktok_bot",
    broker=broker_url,
    backend=result_backend,
)

from celery.schedules import crontab

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
    beat_schedule={
        "poll-urls-every-5-minutes": {
            "task": "poll_urls",
            "schedule": crontab(minute="*/5"),
        },
        "reset-daily-limits-at-midnight": {
            "task": "reset_daily_limits",
            "schedule": crontab(minute=0, hour=0),
        },
    },
)

# Register tasks
from infrastructure.queue import tasks  # noqa: E402, F401
