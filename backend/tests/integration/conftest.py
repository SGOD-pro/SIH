"""
tests/integration/conftest.py

Shared fixtures for integration tests.

Uses TestClient (synchronous httpx-based) with a test-specific CsvMarketDataClient
that points to the actual demo data, ensuring tests are deterministic.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_market_data, get_recommendation_service
from app.application.recommendation_service import RecommendationService
from app.infrastructure.market_data.csv_client import CsvMarketDataClient
from app.main import app

REPO_ROOT = Path(__file__).resolve().parents[3]
PRICES_CSV = REPO_ROOT / "data" / "normalized" / "market_prices.csv"
MARKETS_CSV = REPO_ROOT / "data" / "normalized" / "markets.csv"


@pytest.fixture(scope="module")
def test_client() -> TestClient:
    """
    TestClient with dependency overrides so tests use the real demo CSVs.
    """
    csv_client = CsvMarketDataClient(prices_path=PRICES_CSV, markets_path=MARKETS_CSV)

    def _override_market_data():
        return csv_client

    def _override_rec_service():
        return RecommendationService(market_data=csv_client)

    app.dependency_overrides[get_market_data] = _override_market_data
    app.dependency_overrides[get_recommendation_service] = _override_rec_service

    with TestClient(app, raise_server_exceptions=True) as client:
        yield client

    app.dependency_overrides.clear()
