"""
app/api/deps.py

FastAPI dependency injection — provides shared singletons per request.
The CSV client is loaded once at startup (cached_property) so the file is
not re-read on every request.
"""
from __future__ import annotations

from functools import lru_cache

from app.application.market_service import MarketService
from app.application.recommendation_service import RecommendationService
from app.core.config import settings
from app.infrastructure.language.sarvam_client import SarvamClient
from app.infrastructure.market_data.csv_client import CsvMarketDataClient
from app.ports.language import LanguagePort
from app.ports.market_data import MarketDataPort


@lru_cache(maxsize=1)
def _get_csv_client() -> CsvMarketDataClient:
    """Singleton CSV client — loaded once, cached for the process lifetime."""
    return CsvMarketDataClient(
        prices_path=settings.market_prices_csv,
        markets_path=settings.markets_csv,
    )


@lru_cache(maxsize=1)
def _get_language_client() -> LanguagePort:
    """Singleton Sarvam AI language client."""
    return SarvamClient(api_key=settings.sarvam_api_key)


def get_market_data() -> MarketDataPort:
    return _get_csv_client()


def get_recommendation_service() -> RecommendationService:
    return RecommendationService(market_data=_get_csv_client())


def get_market_service() -> MarketService:
    return MarketService(market_data=_get_csv_client())


def get_language_service() -> LanguagePort:
    return _get_language_client()
