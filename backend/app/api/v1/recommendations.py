"""
app/api/v1/recommendations.py

POST /api/v1/recommendations — the primary MVP endpoint (api.md §11-14).

This router:
  1. Validates the request (Pydantic — invalid shape → 422; business rule failures → 400)
  2. Resolves location (lat/lon from request, or district centroid lookup)
  3. Calls RecommendationService — ONLY here
  4. Returns the response envelope

NO calculation logic lives in this file.
All domain work is in RecommendationService.
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.api.deps import get_recommendation_service
from app.application.recommendation_service import (
    NoCoverageError,
    RecommendationService,
    UnsupportedCommodityError,
)
from app.core.errors import error_response
from app.schemas.common import ErrorDetail, ErrorEnvelope
from app.schemas.recommendation import RecommendationRequest

logger = logging.getLogger(__name__)

router = APIRouter()

# Simple district → centroid lookup for the MVP
# In production this would be a proper gazetteer.
_DISTRICT_CENTROIDS: dict[str, tuple[float, float]] = {
    "khordha":   (20.1720, 85.6765),
    "cuttack":   (20.4625, 85.8830),
    "puri":      (19.8135, 85.8312),
    "ganjam":    (19.3839, 84.6583),
    "sambalpur": (21.4669, 83.9812),
    "pune":      (18.5204, 73.8567),
    "nashik":    (20.0059, 73.7898),
    "ahmednagar":(19.0952, 74.7480),
    "bengaluru": (12.9716, 77.5946),
    "mysuru":    (12.2958, 76.6394),
}


@router.post("/recommendations")
async def get_recommendations(
    req: RecommendationRequest,
    service: RecommendationService = Depends(get_recommendation_service),
):
    # Resolve coordinates
    if req.location is not None:
        farmer_lat = req.location.latitude
        farmer_lon = req.location.longitude
    else:
        district_key = (req.district or "").strip().lower()
        centroid = _DISTRICT_CENTROIDS.get(district_key)
        if centroid is None:
            return error_response(
                400,
                "UNKNOWN_DISTRICT",
                f"District '{req.district}' is not recognized. "
                "Please provide latitude/longitude instead.",
            )
        farmer_lat, farmer_lon = centroid

    try:
        result = service.get_recommendation(
            commodity=req.commodity,
            quantity_kg=req.quantity_kg,
            farmer_lat=farmer_lat,
            farmer_lon=farmer_lon,
            max_markets=req.max_markets,
        )
    except UnsupportedCommodityError as exc:
        return error_response(400, "UNSUPPORTED_COMMODITY", str(exc))
    except NoCoverageError:
        district_name = req.district.strip() if req.district else None
        if district_name:
            msg = (
                f"We don't have price data for {req.commodity} near {district_name} in our demo dataset. "
                "Try Bhubaneswar, Cuttack, or Puri."
            )
        else:
            msg = (
                "No mandis found near your location. "
                "Please check your coordinates or try a district name."
            )
        return error_response(400, "NO_COVERAGE", msg)
    except Exception as exc:
        logger.exception("Unexpected error in get_recommendations")
        return error_response(500, "INTERNAL_ERROR", "An unexpected error occurred.")

    return {"data": result.model_dump()}
