"""
app/schemas/market.py

Response schemas for GET /markets and GET /markets/prices (api.md §9-10).
"""
from __future__ import annotations

from pydantic import BaseModel


class MandiOut(BaseModel):
    """One mandi in the /markets response."""
    id: str
    name: str
    state: str
    district: str
    latitude: float
    longitude: float


class PriceRecordOut(BaseModel):
    """One price record in /markets/prices response."""
    market_id: str | None       # may be None if metadata is missing for that market
    market_name: str
    district: str
    state: str
    commodity: str
    variety: str
    date: str                   # ISO date string
    min_price: float
    max_price: float
    modal_price: float
    unit: str
    source: str = "data.gov.in / Agmarknet"


class CommodityOut(BaseModel):
    """One commodity in /commodities response."""
    id: str                     # slug: "tomato", "onion"
    name: str                   # display: "Tomato", "Onion"
    perishability: str          # PERISHABLE | SEMI_DURABLE | DURABLE
