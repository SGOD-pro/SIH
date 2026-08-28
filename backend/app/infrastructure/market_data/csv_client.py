"""
app/infrastructure/market_data/csv_client.py

CsvMarketDataClient — Phase 0 implementation of MarketDataPort.

Reads two normalized CSV files at startup:
  data/normalized/market_prices.csv  — price history
  data/normalized/markets.csv        — mandi coordinates + metadata

No network calls. No database in Phase 0.

The data is loaded once into memory at first access (lazy, then cached).
This is intentional for the MVP — the CSV fits in memory and Lambda cold
starts benefit from a small dependency surface.
"""
from __future__ import annotations

import csv
import json
import logging
from datetime import date, datetime
from functools import cached_property
from pathlib import Path

from app.ports.market_data import MandiMetadata, MarketDataPort, MarketRecord

logger = logging.getLogger(__name__)


class CsvMarketDataClient(MarketDataPort):
    """
    Reads market prices and mandi metadata from local CSV files.

    Parameters
    ----------
    prices_path:
        Path to data/normalized/market_prices.csv
    markets_path:
        Path to data/normalized/markets.csv
    """

    def __init__(self, prices_path: Path, markets_path: Path) -> None:
        self._prices_path = prices_path
        self._markets_path = markets_path

    # ------------------------------------------------------------------
    # Internal loading (lazy + cached)
    # ------------------------------------------------------------------

    @cached_property
    def _price_records(self) -> list[MarketRecord]:
        records: list[MarketRecord] = []
        with open(self._prices_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    records.append(
                        MarketRecord(
                            state=row["state"].strip(),
                            district=row["district"].strip(),
                            market=row["market"].strip(),
                            commodity=row["commodity"].strip(),
                            variety=row["variety"].strip(),
                            date=date.fromisoformat(row["date"].strip()),
                            min_price=float(row["min_price"]),
                            max_price=float(row["max_price"]),
                            modal_price=float(row["modal_price"]),
                            unit=row.get("unit", "Quintal").strip(),
                        )
                    )
                except (KeyError, ValueError) as exc:
                    logger.warning("Skipping malformed price row: %s — %s", row, exc)
        logger.info("Loaded %d price records from %s", len(records), self._prices_path)
        return records

    @cached_property
    def _mandi_metadata(self) -> list[MandiMetadata]:
        mandis: list[MandiMetadata] = []
        with open(self._markets_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    mandis.append(
                        MandiMetadata(
                            market_id=row["market_id"].strip(),
                            market=row["market"].strip(),
                            district=row["district"].strip(),
                            state=row["state"].strip(),
                            latitude=float(row["latitude"]),
                            longitude=float(row["longitude"]),
                        )
                    )
                except (KeyError, ValueError) as exc:
                    logger.warning("Skipping malformed markets row: %s — %s", row, exc)
        logger.info("Loaded %d mandi records from %s", len(mandis), self._markets_path)
        return mandis

    # ------------------------------------------------------------------
    # MarketDataPort implementation
    # ------------------------------------------------------------------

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
        """Return price records matching the given filters (case-insensitive commodity)."""
        commodity_lower = commodity.strip().lower()
        results = [
            r for r in self._price_records
            if r.commodity.lower() == commodity_lower
        ]
        if state:
            results = [r for r in results if r.state.lower() == state.strip().lower()]
        if district:
            results = [r for r in results if r.district.lower() == district.strip().lower()]
        if market:
            results = [r for r in results if r.market.lower() == market.strip().lower()]
        if start_date:
            results = [r for r in results if r.date >= start_date]
        if end_date:
            results = [r for r in results if r.date <= end_date]
        return results

    def get_mandis(
        self,
        *,
        state: str | None = None,
        district: str | None = None,
    ) -> list[MandiMetadata]:
        """Return mandi metadata, optionally filtered by state/district."""
        results = list(self._mandi_metadata)
        if state:
            results = [m for m in results if m.state.lower() == state.strip().lower()]
        if district:
            results = [m for m in results if m.district.lower() == district.strip().lower()]
        return results

    def get_commodities(self) -> list[str]:
        """Return sorted distinct commodity names."""
        return sorted({r.commodity for r in self._price_records})

    def get_latest_price(
        self, commodity: str, market: str
    ) -> MarketRecord | None:
        """
        Return the most recent price record for a given commodity + mandi.
        Used for freshness checks and current price display.
        """
        records = self.get_price_records(commodity, market=market)
        if not records:
            return None
        return max(records, key=lambda r: r.date)

    def get_price_history(
        self,
        commodity: str,
        market: str,
        *,
        days: int,
        as_of: date | None = None,
    ) -> list[MarketRecord]:
        """
        Return the last `days` price records for a commodity + mandi,
        sorted ascending by date.

        Parameters
        ----------
        as_of:
            Treat this date as "today". Defaults to the most recent date in the dataset.
        """
        records = self.get_price_records(commodity, market=market)
        if not records:
            return []
        if as_of is None:
            as_of = max(r.date for r in records)
        from datetime import timedelta
        cutoff = as_of - timedelta(days=days - 1)
        filtered = [r for r in records if cutoff <= r.date <= as_of]
        return sorted(filtered, key=lambda r: r.date)
