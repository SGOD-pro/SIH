"""
app/api/router.py

Master API v1 router — aggregates all endpoint routers.
"""
from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.commodities import router as commodities_router
from app.api.v1.health import router as health_router
from app.api.v1.markets import router as markets_router
from app.api.v1.recommendations import router as recommendations_router
from app.api.v1.voice import router as voice_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(health_router)
api_router.include_router(commodities_router)
api_router.include_router(markets_router)
api_router.include_router(recommendations_router)
api_router.include_router(voice_router)
