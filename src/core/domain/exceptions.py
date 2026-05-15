from __future__ import annotations

from typing import Any, Dict, Optional


class DomainException(Exception):
    """Base class for domain errors."""

    def __init__(self, message: str, context: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.context = context or {}


class ValidationException(DomainException):
    """Raised when input or state validation fails."""


class NotFoundException(DomainException):
    """Raised when a requested resource is not found."""


class ConflictException(DomainException):
    """Raised when a domain state conflict occurs."""


class UnauthorizedException(DomainException):
    """Raised when access is not permitted."""


class InfrastructureException(Exception):
    """Base class for infrastructure errors."""

    def __init__(self, message: str, context: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.context = context or {}


class ExternalServiceException(InfrastructureException):
    """Raised when an external dependency fails."""
