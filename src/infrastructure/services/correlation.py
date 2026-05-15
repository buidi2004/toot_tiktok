from __future__ import annotations

import uuid
from contextvars import ContextVar
from typing import Optional

_correlation_id: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)


def get_correlation_id() -> Optional[str]:
    return _correlation_id.get()


def set_correlation_id(value: Optional[str]) -> object:
    return _correlation_id.set(value)


def reset_correlation_id(token: object) -> None:
    _correlation_id.reset(token)


def ensure_correlation_id(value: Optional[str] = None) -> str:
    if value:
        _correlation_id.set(value)
        return value
    existing = _correlation_id.get()
    if existing:
        return existing
    new_id = str(uuid.uuid4())
    _correlation_id.set(new_id)
    return new_id
