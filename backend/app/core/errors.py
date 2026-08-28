"""
app/core/errors.py

Centralized HTTP error helpers.
Routers import from here — never raise raw HTTPException with ad-hoc dicts.
"""
from __future__ import annotations

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from app.schemas.common import ErrorDetail, ErrorEnvelope


def error_response(
    status_code: int,
    code: str,
    message: str,
    details=None,
) -> JSONResponse:
    """Build a standard error JSONResponse (api.md §6)."""
    body = ErrorEnvelope(
        error=ErrorDetail(code=code, message=message, details=details)
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())


def validation_error(message: str, details=None) -> HTTPException:
    """400 INVALID_REQUEST — for failed business-rule validation."""
    raise HTTPException(
        status_code=400,
        detail=ErrorEnvelope(
            error=ErrorDetail(
                code="INVALID_REQUEST",
                message=message,
                details=details,
            )
        ).model_dump(),
    )
