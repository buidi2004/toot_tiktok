from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from core.ports.services import ILogger
from infrastructure.services.correlation import get_correlation_id

_LEVEL_MAP = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}

_SENSITIVE_KEYS = {"api_key", "apikey", "token", "password", "secret"}


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        redacted: Dict[str, Any] = {}
        for key, item in value.items():
            if key.lower() in _SENSITIVE_KEYS:
                redacted[key] = "***"
            else:
                redacted[key] = _redact(item)
        return redacted
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


class StructuredLogger(ILogger):
    def __init__(self, service_name: str = "api") -> None:
        self.service_name = service_name
        self._logger = logging.getLogger(service_name)
        if not logging.getLogger().handlers:
            logging.basicConfig(level=logging.INFO)

    def log(
        self,
        level: str,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
    ) -> None:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level.upper(),
            "service": self.service_name,
            "message": message,
            "correlation_id": correlation_id or get_correlation_id(),
            "context": _redact(context or {}),
        }
        self._logger.log(_LEVEL_MAP.get(level.upper(), logging.INFO), json.dumps(payload))


_LOGGER: StructuredLogger | None = None


def get_structured_logger(service_name: str = "api") -> StructuredLogger:
    global _LOGGER
    if _LOGGER is None or _LOGGER.service_name != service_name:
        _LOGGER = StructuredLogger(service_name=service_name)
    return _LOGGER
