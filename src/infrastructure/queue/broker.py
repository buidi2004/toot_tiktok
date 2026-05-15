import os

from kombu import Connection


def get_broker_url() -> str:
    return os.getenv("CELERY_BROKER_URL", "amqp://guest:guest@localhost:5672//")


def check_broker_health() -> None:
    with Connection(get_broker_url(), connect_timeout=5) as connection:
        connection.ensure_connection(max_retries=1)
