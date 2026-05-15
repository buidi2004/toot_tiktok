from __future__ import annotations

import os
from typing import Optional

import redis.asyncio as redis
from redis.asyncio import Redis

_REDIS_CLIENT: Optional[Redis] = None


def get_redis_url() -> str:
    host = os.getenv("REDIS_HOST", "localhost")
    port = os.getenv("REDIS_PORT", "6379")
    database = os.getenv("REDIS_DB", "0")
    password = os.getenv("REDIS_PASSWORD", "")
    if password:
        return f"redis://:{password}@{host}:{port}/{database}"
    return f"redis://{host}:{port}/{database}"


def get_redis_client() -> Redis:
    global _REDIS_CLIENT
    if _REDIS_CLIENT is None:
        _REDIS_CLIENT = redis.from_url(get_redis_url(), decode_responses=True)
    return _REDIS_CLIENT


async def check_redis_health() -> None:
    client = get_redis_client()
    await client.ping()
