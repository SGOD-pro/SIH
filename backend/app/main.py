"""
app/main.py

FastAPI application factory.
"""
from __future__ import annotations

import logging

import time
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings
from app.schemas.common import ErrorDetail, ErrorEnvelope

# Structured logging configuration
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("amulya.backend")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Request / Response Logging Middleware ────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    method = request.method
    path = request.url.path
    
    # Skip noisy health check logs in non-debug
    if path == "/api/v1/health" and not settings.debug:
        return await call_next(request)

    logger.info("--> %s %s", method, path)
    try:
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start_time) * 1000
        logger.info("<-- %s %s | %d %s | %.2fms", method, path, response.status_code, response.status_code, duration_ms)
        return response
    except Exception as exc:
        duration_ms = (time.perf_counter() - start_time) * 1000
        logger.error("<-- %s %s FAILED in %.2fms | Exception: %s", method, path, duration_ms, exc, exc_info=True)
        raise exc

# ── CORS ─────────────────────────────────────────────────────────────────────
_cors_origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# ── Validation error handler ──────────────────────────────────────────────────
from fastapi.exceptions import RequestValidationError


def _sanitize_errors(errors: list) -> list:
    """
    Pydantic v2 includes Exception objects in the 'ctx' dict which are not
    JSON-serializable. Strip them to their string representation.
    """
    clean = []
    for e in errors:
        entry = {k: v for k, v in e.items() if k != "ctx"}
        if "ctx" in e:
            entry["ctx"] = {
                ck: str(cv) for ck, cv in e["ctx"].items()
            }
        clean.append(entry)
    return clean


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Convert Pydantic/FastAPI 422 validation errors into the standard error envelope.
    Never expose raw stack traces or non-serializable exception objects.
    """
    errors = _sanitize_errors(exc.errors())
    first = errors[0] if errors else {}
    field = " → ".join(str(loc) for loc in first.get("loc", [])) or "request"
    msg = first.get("msg", "Validation error")
    body = ErrorEnvelope(
        error=ErrorDetail(
            code="INVALID_REQUEST",
            message=f"{field}: {msg}",
            details=errors,
        )
    )
    return JSONResponse(status_code=422, content=body.model_dump())


# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(api_router)

# ── Lambda handler ────────────────────────────────────────────────────────────
# Imported by lambda_handler.py — do not remove.
