"""
app/api/v1/commodities.py — GET /api/v1/commodities

Returns all commodities with price data + their perishability category.
api.md §8.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_market_data
from app.domain.perishability.rules import get_perishability, load_perishability_map
from app.core.config import settings
from app.ports.market_data import MarketDataPort
from app.schemas.market import CommodityOut

router = APIRouter()

_PERISHABILITY_MAP = load_perishability_map(settings.commodity_rules_json)


@router.get("/commodities")
async def list_commodities(
    market_data: MarketDataPort = Depends(get_market_data),
):
    commodities = market_data.get_commodities()
    items = [
        CommodityOut(
            id=name.lower(),
            name=name,
            perishability=get_perishability(name, _PERISHABILITY_MAP),
        )
        for name in commodities
    ]
    return {"data": [item.model_dump() for item in items]}
