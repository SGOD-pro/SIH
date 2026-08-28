"""
tests/unit/test_market_service.py

Unit tests for MandiDiscovery (Step 2) — market_service.find_nearby_mandis().

Uses the real CsvMarketDataClient so we test the integration of loading + discovery.
No network calls.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from app.application.market_service import MandiCandidate, MarketService
from app.infrastructure.market_data.csv_client import CsvMarketDataClient

REPO_ROOT = Path(__file__).resolve().parents[3]
PRICES_CSV = REPO_ROOT / "data" / "normalized" / "market_prices.csv"
MARKETS_CSV = REPO_ROOT / "data" / "normalized" / "markets.csv"


@pytest.fixture(scope="module")
def service() -> MarketService:
    client = CsvMarketDataClient(prices_path=PRICES_CSV, markets_path=MARKETS_CSV)
    return MarketService(market_data=client)


class TestNearbyMandiDiscovery:
    # Farmer is in Bhubaneswar (lat=20.2961, lon=85.8245)
    FARMER_LAT = 20.2961
    FARMER_LON = 85.8245

    def test_returns_candidates(self, service: MarketService) -> None:
        results = service.find_nearby_mandis("Tomato", self.FARMER_LAT, self.FARMER_LON)
        assert len(results) > 0

    def test_returns_mandi_candidates(self, service: MarketService) -> None:
        results = service.find_nearby_mandis("Tomato", self.FARMER_LAT, self.FARMER_LON)
        assert all(isinstance(r, MandiCandidate) for r in results)

    def test_respects_max_markets(self, service: MarketService) -> None:
        results = service.find_nearby_mandis("Tomato", self.FARMER_LAT, self.FARMER_LON, max_markets=3)
        assert len(results) <= 3

    def test_sorted_by_distance_asc(self, service: MarketService) -> None:
        results = service.find_nearby_mandis("Tomato", self.FARMER_LAT, self.FARMER_LON)
        distances = [r.distance_km for r in results]
        assert distances == sorted(distances)

    def test_bhubaneswar_is_nearest_to_itself(self, service: MarketService) -> None:
        """From Bhubaneswar, Bhubaneswar mandi should be the closest (distance ≈ 0 km)."""
        results = service.find_nearby_mandis("Tomato", self.FARMER_LAT, self.FARMER_LON)
        nearest = results[0]
        assert nearest.metadata.market == "Bhubaneswar"
        assert nearest.distance_km < 5.0  # should be very small (farmer IS in Bhubaneswar)

    def test_each_candidate_has_price_data(self, service: MarketService) -> None:
        results = service.find_nearby_mandis("Tomato", self.FARMER_LAT, self.FARMER_LON)
        for r in results:
            assert r.latest_price is not None, f"Expected price data for {r.metadata.market}"

    def test_radius_filter_excludes_distant_mandis(self, service: MarketService) -> None:
        """Tight 50km radius from Bhubaneswar should exclude Karnataka mandis."""
        results = service.find_nearby_mandis(
            "Tomato", self.FARMER_LAT, self.FARMER_LON, max_radius_km=50.0
        )
        for r in results:
            assert r.distance_km <= 50.0

    def test_unknown_commodity_returns_empty(self, service: MarketService) -> None:
        results = service.find_nearby_mandis("Durian", self.FARMER_LAT, self.FARMER_LON)
        assert results == []

    def test_data_age_is_non_negative(self, service: MarketService) -> None:
        as_of = date(2026, 8, 28)
        results = service.find_nearby_mandis(
            "Tomato", self.FARMER_LAT, self.FARMER_LON, as_of=as_of
        )
        for r in results:
            assert r.data_age_days is not None
            assert r.data_age_days >= 0
