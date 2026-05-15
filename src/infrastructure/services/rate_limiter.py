from __future__ import annotations

import os
import time
from typing import Dict, Tuple

from redis.asyncio import Redis
from redis.exceptions import RedisError

from infrastructure.services.redis_client import get_redis_client


class RateLimiter:
    def __init__(
        self,
        limit: int = 100,
        window_seconds: int = 60,
        redis_client: Redis | None = None,
    ) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.redis_client = redis_client
        self._fallback: Dict[str, Tuple[int, int]] = {}

    async def check(self, key: str, limit: int | None = None) -> tuple[bool, int, int, int]:
        now = int(time.time())
        window_start = now - (now % self.window_seconds)
        reset = window_start + self.window_seconds
        effective_limit = limit if limit is not None else self.limit

        if self.redis_client is not None:
            try:
                redis_key = f"rate_limit:{key}:{window_start}"
                count = await self.redis_client.incr(redis_key)
                if count == 1:
                    await self.redis_client.expire(redis_key, self.window_seconds)
                remaining = max(effective_limit - count, 0)
                return count <= effective_limit, effective_limit, remaining, reset
            except RedisError:
                pass

        count, cached_window = self._fallback.get(key, (0, window_start))
        if cached_window != window_start:
            count = 0
        count += 1
        self._fallback[key] = (count, window_start)
        remaining = max(effective_limit - count, 0)
        return count <= effective_limit, effective_limit, remaining, reset


_LIMITER: RateLimiter | None = None


def get_rate_limiter() -> RateLimiter:
    global _LIMITER
    if _LIMITER is None:
        _LIMITER = RateLimiter(
            limit=int(os.getenv("API_RATE_LIMIT", "100")),
            window_seconds=int(os.getenv("API_RATE_WINDOW", "60")),
            redis_client=get_redis_client(),
        )
    return _LIMITER
