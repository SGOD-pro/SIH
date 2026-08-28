"""
app/schemas/recommendation.py

Request and response schemas for POST /api/v1/recommendations.
Matches api.md §11–16 exactly.
"""
from __future__ import annotations

import math
from typing import Annotated

from pydantic import BaseModel, Field, field_validator, model_validator


# ─── Request ─────────────────────────────────────────────────────────────────

class LocationIn(BaseModel):
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)

    @field_validator("latitude", "longitude", mode="before")
    @classmethod
    def reject_nan_inf(cls, v: float) -> float:
        if not isinstance(v, (int, float)):
            raise ValueError("must be a number")
        if math.isnan(v) or math.isinf(v):
            raise ValueError("NaN and Infinity are not allowed")
        return v


class RecommendationRequest(BaseModel):
    commodity: str = Field(..., min_length=1, max_length=100)
    quantity_kg: float = Field(..., gt=0, le=100000, description="Quantity in kg — must be positive and <= 100,000")
    location: LocationIn | None = None
    district: str | None = Field(default=None, max_length=100)
    max_markets: int = Field(default=5, ge=3, le=5)

    @field_validator("commodity", mode="before")
    @classmethod
    def strip_commodity(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("commodity must be a string")
        stripped = v.strip()
        if not stripped:
            raise ValueError("commodity must not be blank")
        return stripped

    @field_validator("quantity_kg", mode="before")
    @classmethod
    def reject_nan_inf_qty(cls, v: float) -> float:
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            raise ValueError("NaN and Infinity are not allowed for quantity_kg")
        return v

    @model_validator(mode="after")
    def require_location_or_district(self) -> "RecommendationRequest":
        if self.location is None and (self.district is None or self.district.strip() == ""):
            raise ValueError("Either 'location' (lat/lon) or 'district' must be provided")
        return self


# ─── Response sub-objects ─────────────────────────────────────────────────────

class QueryEcho(BaseModel):
    commodity: str
    quantity_kg: float
    quantity_quintals: float
    location: LocationIn | None = None
    district: str | None = None


class MarketResult(BaseModel):
    """Per-mandi result in the ranked list (api.md §16)."""
    market_id: str
    market_name: str
    district: str
    state: str
    distance_km: float
    modal_price_per_quintal: float
    quantity_quintals: float
    gross_revenue: float
    transport_cost: float
    net_return: float
    trend_7d_percent: float | None
    trend_7d_direction: str
    trend_30d_percent: float | None
    trend_30d_direction: str
    perishability: str
    data_date: str          # ISO date of the most recent price record
    data_age_days: int | None


class RecommendationSummary(BaseModel):
    action: str             # SELL_NOW | WAIT | NO_STRONG_SIGNAL
    reason_code: str
    market_id: str
    market_name: str
    net_return: float


class ConfidenceOut(BaseModel):
    level: str              # HIGH | MEDIUM | LOW
    reason: str
    data_age_days: int | None


class RecommendationResponseData(BaseModel):
    """The `data` object inside the success envelope."""
    query: QueryEcho
    recommendation: RecommendationSummary
    markets: list[MarketResult]
    confidence: ConfidenceOut
    explanation: str
    freight_rate_assumption: float   # surface this so UI can label it clearly
    freight_rate_note: str
