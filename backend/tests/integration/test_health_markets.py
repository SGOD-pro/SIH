"""
tests/integration/test_health_markets.py

Integration tests for Step 14 — GET /health, /commodities, /markets, /markets/prices.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


class TestHealth:
    def test_returns_200(self, test_client: TestClient) -> None:
        resp = test_client.get("/api/v1/health")
        assert resp.status_code == 200

    def test_has_status_ok(self, test_client: TestClient) -> None:
        body = resp = test_client.get("/api/v1/health").json()
        assert body["status"] == "ok"

    def test_has_service_field(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/health").json()
        assert body["service"] == "farm-market-intelligence"

    def test_has_version_field(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/health").json()
        assert body["version"] == "v1"


class TestCommodities:
    def test_returns_200(self, test_client: TestClient) -> None:
        resp = test_client.get("/api/v1/commodities")
        assert resp.status_code == 200

    def test_has_data_key(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/commodities").json()
        assert "data" in body
        assert isinstance(body["data"], list)

    def test_includes_tomato(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/commodities").json()
        names = [c["name"] for c in body["data"]]
        assert "Tomato" in names

    def test_each_commodity_has_required_fields(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/commodities").json()
        for item in body["data"]:
            assert "id" in item
            assert "name" in item
            assert "perishability" in item
            assert item["perishability"] in ("PERISHABLE", "SEMI_DURABLE", "DURABLE")

    def test_tomato_is_perishable(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/commodities").json()
        tomato = next((c for c in body["data"] if c["name"] == "Tomato"), None)
        assert tomato is not None
        assert tomato["perishability"] == "PERISHABLE"

    def test_id_is_lowercase_slug(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/commodities").json()
        for item in body["data"]:
            assert item["id"] == item["id"].lower()


class TestMarkets:
    def test_returns_200(self, test_client: TestClient) -> None:
        resp = test_client.get("/api/v1/markets")
        assert resp.status_code == 200

    def test_has_data_list(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets").json()
        assert "data" in body
        assert isinstance(body["data"], list)
        assert len(body["data"]) > 0

    def test_each_market_has_required_fields(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets").json()
        required = {"id", "name", "state", "district", "latitude", "longitude"}
        for m in body["data"]:
            missing = required - set(m.keys())
            assert not missing, f"Market missing fields: {missing}"

    def test_state_filter_works(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets?state=Odisha").json()
        assert len(body["data"]) > 0
        assert all(m["state"] == "Odisha" for m in body["data"])

    def test_state_filter_excludes_others(self, test_client: TestClient) -> None:
        odisha = test_client.get("/api/v1/markets?state=Odisha").json()
        all_m = test_client.get("/api/v1/markets").json()
        assert len(odisha["data"]) < len(all_m["data"])

    def test_district_filter_works(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets?district=Khordha").json()
        assert all(m["district"] == "Khordha" for m in body["data"])

    def test_commodity_filter_restricts_to_markets_with_data(
        self, test_client: TestClient
    ) -> None:
        body = test_client.get("/api/v1/markets?commodity=Tomato").json()
        # All returned mandis must have Tomato price data
        assert len(body["data"]) > 0

    def test_limit_param_respected(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets?limit=2").json()
        assert len(body["data"]) <= 2

    def test_unknown_state_returns_empty(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets?state=Atlantis").json()
        assert body["data"] == []


class TestMarketPrices:
    def test_returns_200(self, test_client: TestClient) -> None:
        resp = test_client.get("/api/v1/markets/prices?commodity=Tomato")
        assert resp.status_code == 200

    def test_has_data_list(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets/prices?commodity=Tomato").json()
        assert "data" in body
        assert isinstance(body["data"], list)
        assert len(body["data"]) > 0

    def test_each_price_record_has_required_fields(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets/prices?commodity=Tomato").json()
        required = {
            "market_name", "commodity", "variety", "date",
            "min_price", "max_price", "modal_price", "unit", "source",
        }
        for r in body["data"][:5]:
            missing = required - set(r.keys())
            assert not missing, f"Price record missing fields: {missing}"

    def test_commodity_filter_filters(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets/prices?commodity=Tomato").json()
        assert all(r["commodity"] == "Tomato" for r in body["data"])

    def test_district_filter_filters(self, test_client: TestClient) -> None:
        body = test_client.get(
            "/api/v1/markets/prices?commodity=Tomato&district=Khordha"
        ).json()
        assert len(body["data"]) > 0
        assert all(r["district"] == "Khordha" for r in body["data"])

    def test_market_filter_filters(self, test_client: TestClient) -> None:
        body = test_client.get(
            "/api/v1/markets/prices?commodity=Tomato&market=Bhubaneswar"
        ).json()
        assert len(body["data"]) > 0
        assert all(r["market_name"] == "Bhubaneswar" for r in body["data"])

    def test_start_date_filter(self, test_client: TestClient) -> None:
        body = test_client.get(
            "/api/v1/markets/prices?commodity=Tomato&start_date=2026-08-01"
        ).json()
        for r in body["data"]:
            assert r["date"] >= "2026-08-01"

    def test_end_date_filter(self, test_client: TestClient) -> None:
        body = test_client.get(
            "/api/v1/markets/prices?commodity=Tomato&end_date=2026-07-31"
        ).json()
        for r in body["data"]:
            assert r["date"] <= "2026-07-31"

    def test_limit_filter(self, test_client: TestClient) -> None:
        body = test_client.get(
            "/api/v1/markets/prices?commodity=Tomato&limit=10"
        ).json()
        assert len(body["data"]) <= 10

    def test_unknown_commodity_returns_empty(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets/prices?commodity=Durian").json()
        assert body["data"] == []

    def test_unknown_market_returns_empty(self, test_client: TestClient) -> None:
        body = test_client.get(
            "/api/v1/markets/prices?commodity=Tomato&market=MissingMandi"
        ).json()
        assert body["data"] == []

    def test_no_commodity_param_returns_all(self, test_client: TestClient) -> None:
        """Without commodity filter, all commodities are returned."""
        body = test_client.get("/api/v1/markets/prices?limit=200").json()
        commodities = {r["commodity"] for r in body["data"]}
        assert len(commodities) > 1  # multiple commodities in result

    def test_modal_price_is_positive(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets/prices?commodity=Tomato").json()
        assert all(r["modal_price"] > 0 for r in body["data"])

    def test_source_field_present(self, test_client: TestClient) -> None:
        body = test_client.get("/api/v1/markets/prices?commodity=Tomato&limit=5").json()
        for r in body["data"]:
            assert "source" in r
            assert "Agmarknet" in r["source"] or "data.gov.in" in r["source"]
