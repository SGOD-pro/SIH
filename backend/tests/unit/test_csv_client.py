"""
tests/unit/test_csv_client.py

Unit tests for CsvMarketDataClient (Step 1).

Tests verify:
- Records load correctly from the demo CSVs
- Commodity filter works (case-insensitive)
- District and market filters work
- Date range filters work
- get_commodities() returns expected names
- get_latest_price() returns the most recent record
- get_price_history() returns the correct window, sorted ascending
- Mandi metadata loads with correct coordinates
- Unknown commodity returns empty list (not an error)
"""
from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pytest

from app.infrastructure.market_data.csv_client import CsvMarketDataClient
from app.ports.market_data import MandiMetadata, MarketRecord

# Paths to the demo data (relative to the repo root, resolved at test time)
REPO_ROOT = Path(__file__).resolve().parents[3]
PRICES_CSV = REPO_ROOT / "data" / "normalized" / "market_prices.csv"
MARKETS_CSV = REPO_ROOT / "data" / "normalized" / "markets.csv"


@pytest.fixture(scope="module")
def client() -> CsvMarketDataClient:
    return CsvMarketDataClient(prices_path=PRICES_CSV, markets_path=MARKETS_CSV)


# ── Loading ──────────────────────────────────────────────────────────────────

class TestLoading:
    def test_loads_price_records(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato")
        assert len(records) > 0, "Expected Tomato price records to be non-empty"

    def test_records_are_market_record_instances(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato")
        assert all(isinstance(r, MarketRecord) for r in records)

    def test_modal_price_is_positive(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato")
        assert all(r.modal_price > 0 for r in records), "modal_price must be positive"

    def test_date_is_date_type(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato")
        assert all(isinstance(r.date, date) for r in records)


# ── Commodity filter ─────────────────────────────────────────────────────────

class TestCommodityFilter:
    def test_tomato_returns_only_tomato(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato")
        assert all(r.commodity == "Tomato" for r in records)

    def test_case_insensitive_match(self, client: CsvMarketDataClient) -> None:
        lower = client.get_price_records("tomato")
        upper = client.get_price_records("TOMATO")
        mixed = client.get_price_records("Tomato")
        assert len(lower) == len(upper) == len(mixed) > 0

    def test_unknown_commodity_returns_empty(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Durian")
        assert records == []

    def test_wheat_records_exist(self, client: CsvMarketDataClient) -> None:
        assert len(client.get_price_records("Wheat")) > 0

    def test_onion_records_exist(self, client: CsvMarketDataClient) -> None:
        assert len(client.get_price_records("Onion")) > 0


# ── District / Market filter ─────────────────────────────────────────────────

class TestDistrictMarketFilter:
    def test_district_filter_narrows_results(self, client: CsvMarketDataClient) -> None:
        all_tomato = client.get_price_records("Tomato")
        khordha = client.get_price_records("Tomato", district="Khordha")
        assert 0 < len(khordha) < len(all_tomato)
        assert all(r.district == "Khordha" for r in khordha)

    def test_market_filter(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato", market="Bhubaneswar")
        assert len(records) > 0
        assert all(r.market == "Bhubaneswar" for r in records)

    def test_unknown_market_returns_empty(self, client: CsvMarketDataClient) -> None:
        records = client.get_price_records("Tomato", market="NonExistentMandi")
        assert records == []


# ── Date range filter ─────────────────────────────────────────────────────────

class TestDateFilter:
    def test_start_date_filter(self, client: CsvMarketDataClient) -> None:
        cutoff = date(2026, 8, 1)
        records = client.get_price_records("Tomato", start_date=cutoff)
        assert all(r.date >= cutoff for r in records)

    def test_end_date_filter(self, client: CsvMarketDataClient) -> None:
        cutoff = date(2026, 7, 31)
        records = client.get_price_records("Tomato", end_date=cutoff)
        assert all(r.date <= cutoff for r in records)

    def test_date_range_combined(self, client: CsvMarketDataClient) -> None:
        start = date(2026, 7, 20)
        end = date(2026, 7, 25)
        records = client.get_price_records("Tomato", start_date=start, end_date=end)
        assert all(start <= r.date <= end for r in records)
        assert len(records) > 0


# ── Commodities list ──────────────────────────────────────────────────────────

class TestGetCommodities:
    def test_returns_list(self, client: CsvMarketDataClient) -> None:
        commodities = client.get_commodities()
        assert isinstance(commodities, list)

    def test_includes_known_commodities(self, client: CsvMarketDataClient) -> None:
        commodities = client.get_commodities()
        assert "Tomato" in commodities
        assert "Wheat" in commodities
        assert "Onion" in commodities

    def test_is_sorted(self, client: CsvMarketDataClient) -> None:
        commodities = client.get_commodities()
        assert commodities == sorted(commodities)

    def test_no_duplicates(self, client: CsvMarketDataClient) -> None:
        commodities = client.get_commodities()
        assert len(commodities) == len(set(commodities))


# ── Latest price ──────────────────────────────────────────────────────────────

class TestGetLatestPrice:
    def test_returns_most_recent_record(self, client: CsvMarketDataClient) -> None:
        latest = client.get_latest_price("Tomato", "Bhubaneswar")
        assert latest is not None
        all_bhu = client.get_price_records("Tomato", market="Bhubaneswar")
        max_date = max(r.date for r in all_bhu)
        assert latest.date == max_date

    def test_unknown_returns_none(self, client: CsvMarketDataClient) -> None:
        result = client.get_latest_price("Tomato", "MissingMandi")
        assert result is None


# ── Price history window ──────────────────────────────────────────────────────

class TestGetPriceHistory:
    def test_7_day_window_returns_up_to_7_records(self, client: CsvMarketDataClient) -> None:
        history = client.get_price_history("Tomato", "Bhubaneswar", days=7)
        assert 1 <= len(history) <= 7

    def test_history_is_sorted_ascending(self, client: CsvMarketDataClient) -> None:
        history = client.get_price_history("Tomato", "Bhubaneswar", days=30)
        dates = [r.date for r in history]
        assert dates == sorted(dates)

    def test_30_day_window(self, client: CsvMarketDataClient) -> None:
        history = client.get_price_history("Tomato", "Bhubaneswar", days=30)
        assert len(history) >= 7, "Expect at least 7 records in a 30-day window"

    def test_as_of_parameter(self, client: CsvMarketDataClient) -> None:
        fixed_date = date(2026, 8, 1)
        history = client.get_price_history("Tomato", "Bhubaneswar", days=7, as_of=fixed_date)
        assert all(r.date <= fixed_date for r in history)


# ── Mandi metadata ────────────────────────────────────────────────────────────

class TestGetMandis:
    def test_returns_mandis(self, client: CsvMarketDataClient) -> None:
        mandis = client.get_mandis()
        assert len(mandis) > 0

    def test_mandi_has_coordinates(self, client: CsvMarketDataClient) -> None:
        mandis = client.get_mandis()
        for m in mandis:
            assert isinstance(m, MandiMetadata)
            assert -90 <= m.latitude <= 90
            assert -180 <= m.longitude <= 180

    def test_state_filter(self, client: CsvMarketDataClient) -> None:
        odisha = client.get_mandis(state="Odisha")
        assert len(odisha) > 0
        assert all(m.state == "Odisha" for m in odisha)

    def test_bhubaneswar_has_correct_coordinates(self, client: CsvMarketDataClient) -> None:
        mandis = client.get_mandis(state="Odisha")
        bhu = next((m for m in mandis if m.market == "Bhubaneswar"), None)
        assert bhu is not None
        assert abs(bhu.latitude - 20.2961) < 0.01
        assert abs(bhu.longitude - 85.8245) < 0.01
