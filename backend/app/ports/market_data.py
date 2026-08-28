"""
app/ports/market_data.py

MarketDataPort — the abstract interface all market-data providers must implement.
Domain and application code depend only on this interface, never on a concrete client.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class MarketRecord:
    """One normalized price record from a mandi."""
    state: str
    district: str
    market: str
    commodity: str
    variety: str
    date: date
    min_price: float   # INR/quintal
    max_price: float   # INR/quintal
    modal_price: float  # INR/quintal — primary price used in calculations
    unit: str = "Quintal"


@dataclass(frozen=True)
class MandiMetadata:
    """Geographic and administrative metadata for a mandi."""
    market_id: str
    market: str
    district: str
    state: str
    latitude: float
    longitude: float


class MarketDataPort(ABC):
    """
    Abstract port for mandi price and metadata access.

    Phase 0: implemented by CsvMarketDataClient (reads local CSV files).
    Phase 1+: implemented by DataGovClient (calls data.gov.in API) or a DB-backed repo.
    """

    @abstractmethod
    def get_price_records(
        self,
        commodity: str,
        *,
        state: str | None = None,
        district: str | None = None,
        market: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[MarketRecord]:
        """Return normalized price records matching the given filters."""

    @abstractmethod
    def get_mandis(
        self,
        *,
        state: str | None = None,
        district: str | None = None,
    ) -> list[MandiMetadata]:
        """Return mandi metadata, optionally filtered by state/district."""

    @abstractmethod
    def get_commodities(self) -> list[str]:
        """Return the distinct commodity names available in this data source."""
