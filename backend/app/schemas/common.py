"""
app/schemas/common.py

Shared response envelopes and error shapes.
All API responses use these wrappers (api.md §6, §13).
"""
from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorEnvelope(BaseModel):
    error: ErrorDetail


class DataEnvelope(BaseModel, Generic[T]):
    """Generic success envelope: { "data": <T> }"""
    data: T
