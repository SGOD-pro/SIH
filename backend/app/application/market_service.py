"""
app/application/market_service.py

MandiDiscoveryService — Step 2.

Given:
  - farmer's latitude/longitude
  - commodity
  - max number of mandis to return
  - max radius in km

Returns:
  - The nearest mandis (that trade the requested commodity) ranked by distance ASC.
  - Each result includes distance, latest price, and data freshness.

This service depends only on MarketDataPort and the distance domain function.
No HTTP, no CSV-reading logic here.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date

from app.domain.geography.distance import haversine_km
from app.ports.market_data import MandiMetadata, MarketDataPort, MarketRecord

logger = logging.getLogger(__name__)


@dataclass
class MandiCandidate:
    """A mandi that trades the requested commodity, enriched with distance and price."""
    metadata: MandiMetadata
    distance_km: float
    latest_price: MarketRecord | None   # None → no price data available
    data_age_days: int | None           # days since latest price; None if no data


class MarketService:
    def __init__(self, market_data: MarketDataPort) -> None:
        self._data = market_data

    def find_nearby_mandis(
        self,
        commodity: str,
        farmer_lat: float,
        farmer_lon: float,
        *,
        max_markets: int = 5,
        max_radius_km: float = 300.0,
        as_of: date | None = None,
    ) -> list[MandiCandidate]:
        """
        Return up to `max_markets` mandis within `max_radius_km` that have
        price data for `commodity`, ordered by distance ASC.

        Parameters
        ----------
        commodity:      The crop name (e.g. "Tomato").
        farmer_lat/lon: Farmer's location in decimal degrees.
        max_markets:    Maximum number of candidates to return.
        max_radius_km:  Hard upper bound on distance — mandis beyond this are excluded.
        as_of:          Reference date for freshness calculation (defaults to today).
        """
        if as_of is None:
            as_of = date.today()

        # 1. All mandis in the data source
        all_mandis = self._data.get_mandis()

        # 2. All price records for this commodity (one call — then filter in memory)
        all_prices = self._data.get_price_records(commodity)
        # Build a lookup: market_name → most recent record
        latest_by_market: dict[str, MarketRecord] = {}
        for record in all_prices:
            key = record.market
            existing = latest_by_market.get(key)
            if existing is None or record.date > existing.date:
                latest_by_market[key] = record

        # 3. Filter mandis that have price data and are within radius
        candidates: list[MandiCandidate] = []
        for mandi in all_mandis:
            latest = latest_by_market.get(mandi.market)
            if latest is None:
                # Skip mandis with no price data for this commodity
                continue

            distance = haversine_km(farmer_lat, farmer_lon, mandi.latitude, mandi.longitude)
            if distance > max_radius_km:
                continue

            age_days = (as_of - latest.date).days

            candidates.append(
                MandiCandidate(
                    metadata=mandi,
                    distance_km=round(distance, 2),
                    latest_price=latest,
                    data_age_days=age_days,
                )
            )

        # 4. Sort by distance ASC, take top N
        candidates.sort(key=lambda c: c.distance_km)
        result = candidates[:max_markets]

        logger.info(
            "find_nearby_mandis(%s, lat=%.4f, lon=%.4f): %d candidates within %.0f km → returning %d",
            commodity, farmer_lat, farmer_lon,
            len(candidates), max_radius_km, len(result),
        )
        return result

    def get_all_mandis(self, state: str | None = None) -> list[MandiMetadata]:
        return self._data.get_mandis(state=state)

    def get_commodities(self) -> list[str]:
        return self._data.get_commodities()
