"""
app/api/v1/health.py — GET /api/v1/health
"""
from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "ok", "service": "farm-market-intelligence", "version": "v1"}
