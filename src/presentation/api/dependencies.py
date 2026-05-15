from __future__ import annotations

from datetime import datetime
from typing import AsyncIterator

from fastapi import Depends, Header, HTTPException, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from core.domain.entities import ApiKey
from infrastructure.database.repositories import ApiKeyRepository
from infrastructure.database.session import get_session
from infrastructure.security.api_keys import hash_api_key
from infrastructure.services.rate_limiter import get_rate_limiter


async def get_db_session() -> AsyncIterator[AsyncSession]:
    async for session in get_session():
        yield session


async def require_api_key(
    request: Request,
    api_key: str = Header(..., alias="X-API-Key"),
    session: AsyncSession = Depends(get_db_session),
) -> ApiKey:
    key_hash = hash_api_key(api_key)
    repo = ApiKeyRepository(session)
    record = await repo.get_by_hash(key_hash)
    if record is None or record.revoked:
        raise HTTPException(status_code=401, detail="Invalid API key")
    if record.expires_at is not None and record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="API key expired")
    request.state.api_key = record
    return record


async def enforce_rate_limit(
    response: Response,
    api_key: ApiKey = Depends(require_api_key),
) -> None:
    limiter = get_rate_limiter()
    allowed, limit, remaining, reset = await limiter.check(
        f"api_key:{api_key.id}", api_key.rate_limit_per_minute
    )
    headers = {
        "X-RateLimit-Limit": str(limit),
        "X-RateLimit-Remaining": str(remaining),
        "X-RateLimit-Reset": str(reset),
    }
    response.headers.update(headers)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers=headers,
        )
