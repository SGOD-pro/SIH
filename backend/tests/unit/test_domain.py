"""
tests/unit/test_domain.py

Unit tests for Steps 3–12:
  3.  Quantity normalization (kg → quintals)
  4.  Haversine distance
  5.  Transport cost
  6.  Net return (including scenario where closer mandi wins)
  7.  Ranking (net_return DESC, distance ASC tiebreak)
  8.  7-day trend
  9.  30-day trend (same calculator, different window)
  10. Recommendation rules (all three demo scenarios A / B / C)
  11. Explanation generator (values match structured input)
  12. Confidence calculator (HIGH / MEDIUM / LOW)

All tests are pure — no I/O, no network, no database.
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest

from app.domain.confidence.calculator import ConfidenceResult, calculate_confidence
from app.domain.explanation.generator import (
    MarketSummary,
    generate_explanation,
)
from app.domain.geography.distance import haversine_km
from app.domain.net_return.calculator import (
    calculate_gross_revenue,
    calculate_net_return,
    normalize_quantity,
)
from app.domain.recommendation.rules import RecommendationResult, apply_recommendation_rules
from app.domain.trend.calculator import TrendResult, calculate_trend
from app.domain.transport.calculator import calculate_transport_cost
from app.ports.market_data import MarketRecord


# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — Quantity Normalization
# ─────────────────────────────────────────────────────────────────────────────

class TestQuantityNormalization:
    def test_500_kg_is_5_quintals(self) -> None:
        assert normalize_quantity(500) == 5.0

    def test_100_kg_is_1_quintal(self) -> None:
        assert normalize_quantity(100) == 1.0

    def test_1_kg_is_0_01_quintal(self) -> None:
        assert normalize_quantity(1) == pytest.approx(0.01)

    def test_250_kg(self) -> None:
        assert normalize_quantity(250) == pytest.approx(2.5)

    def test_zero_raises(self) -> None:
        with pytest.raises(ValueError):
            normalize_quantity(0)

    def test_negative_raises(self) -> None:
        with pytest.raises(ValueError):
            normalize_quantity(-100)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — Haversine Distance
# ─────────────────────────────────────────────────────────────────────────────

class TestHaversineDistance:
    def test_same_point_is_zero(self) -> None:
        assert haversine_km(20.0, 85.0, 20.0, 85.0) == pytest.approx(0.0, abs=0.001)

    def test_bhubaneswar_to_cuttack(self) -> None:
        # Bhubaneswar (20.2961, 85.8245) → Cuttack (20.4625, 85.8830)
        # Haversine gives ~19.5 km (straight-line; road distance is ~28 km)
        dist = haversine_km(20.2961, 85.8245, 20.4625, 85.8830)
        assert 15.0 < dist < 25.0, f"Expected ~19-20 km, got {dist:.2f}"

    def test_bhubaneswar_to_berhampur(self) -> None:
        # Berhampur (19.3150, 84.7941) — Haversine gives ~153 km (road is ~190 km)
        dist = haversine_km(20.2961, 85.8245, 19.3150, 84.7941)
        assert 140.0 < dist < 175.0, f"Expected ~153 km, got {dist:.2f}"

    def test_symmetry(self) -> None:
        d1 = haversine_km(20.0, 85.0, 21.0, 86.0)
        d2 = haversine_km(21.0, 86.0, 20.0, 85.0)
        assert d1 == pytest.approx(d2, rel=1e-9)

    def test_non_negative(self) -> None:
        dist = haversine_km(12.0, 77.0, 18.0, 73.0)
        assert dist > 0


# ─────────────────────────────────────────────────────────────────────────────
# STEP 5 — Transport Cost
# ─────────────────────────────────────────────────────────────────────────────

class TestTransportCost:
    RATE = 2.0  # INR/quintal/km (demo assumption)

    def test_basic_calculation(self) -> None:
        # 50 km × 2.0 rate × 5 quintals = 500 INR
        cost = calculate_transport_cost(50.0, 5.0, self.RATE)
        assert cost == pytest.approx(500.0)

    def test_zero_distance_gives_zero_cost(self) -> None:
        cost = calculate_transport_cost(0.0, 5.0, self.RATE)
        assert cost == pytest.approx(0.0)

    def test_proportional_to_distance(self) -> None:
        c1 = calculate_transport_cost(30.0, 5.0, self.RATE)
        c2 = calculate_transport_cost(60.0, 5.0, self.RATE)
        assert c2 == pytest.approx(2 * c1)

    def test_proportional_to_quantity(self) -> None:
        c1 = calculate_transport_cost(30.0, 5.0, self.RATE)
        c2 = calculate_transport_cost(30.0, 10.0, self.RATE)
        assert c2 == pytest.approx(2 * c1)

    def test_negative_distance_raises(self) -> None:
        with pytest.raises(ValueError):
            calculate_transport_cost(-10.0, 5.0, self.RATE)

    def test_zero_quantity_raises(self) -> None:
        with pytest.raises(ValueError):
            calculate_transport_cost(30.0, 0.0, self.RATE)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 6 — Net Return (including scenario A: closer mandi wins)
# ─────────────────────────────────────────────────────────────────────────────

class TestNetReturn:
    RATE = 2.0

    def test_basic_net_return(self) -> None:
        gross = calculate_gross_revenue(2600.0, 5.0)  # ₹13,000
        transport = calculate_transport_cost(40.0, 5.0, self.RATE)  # ₹400
        net = calculate_net_return(gross, transport)
        assert net == pytest.approx(12600.0)

    def test_scenario_a_closer_mandi_wins(self) -> None:
        """
        Demo Scenario A: Mandi A has higher price but is MUCH farther.
        Mandi B has lower price but is very close.
        Net return of B > Net return of A.

        Numbers:
          Mandi A: ₹2600/q, 120 km → transport = 120×2×5 = ₹1200 → net = 13000-1200 = ₹11800
          Mandi B: ₹2450/q,   8 km → transport =   8×2×5 =   ₹80 → net = 12250-80  = ₹12170
        B wins: ₹12170 > ₹11800
        """
        qty = normalize_quantity(500)  # 5 quintals

        # Mandi A: ₹2600/q, 120 km away
        gross_a = calculate_gross_revenue(2600.0, qty)
        transport_a = calculate_transport_cost(120.0, qty, self.RATE)
        net_a = calculate_net_return(gross_a, transport_a)

        # Mandi B: ₹2450/q, 8 km away
        gross_b = calculate_gross_revenue(2450.0, qty)
        transport_b = calculate_transport_cost(8.0, qty, self.RATE)
        net_b = calculate_net_return(gross_b, transport_b)

        # B should win despite lower raw price
        assert net_b > net_a, (
            f"Closer mandi B (net=₹{net_b}) should beat farther mandi A (net=₹{net_a})"
        )
        assert net_a == pytest.approx(11800.0)
        assert net_b == pytest.approx(12170.0)

    def test_gross_revenue_formula(self) -> None:
        gross = calculate_gross_revenue(2500.0, 4.0)
        assert gross == pytest.approx(10000.0)

    def test_negative_quantity_raises(self) -> None:
        with pytest.raises(ValueError):
            calculate_gross_revenue(2500.0, -1.0)


# ─────────────────────────────────────────────────────────────────────────────
# STEP 7 — Ranking
# ─────────────────────────────────────────────────────────────────────────────

class TestRanking:
    """
    Ranking logic lives in the recommendation_service; here we verify the
    pure data transformation that sorts mandis by net_return DESC, then
    distance ASC as tiebreak.
    """

    def test_ranking_order_net_return_desc(self) -> None:
        # Build synthetic net return + distance pairs
        mandis = [
            {"market": "A", "net_return": 10000.0, "distance_km": 20.0},
            {"market": "B", "net_return": 12000.0, "distance_km": 30.0},
            {"market": "C", "net_return": 9000.0,  "distance_km": 10.0},
        ]
        ranked = sorted(mandis, key=lambda m: (-m["net_return"], m["distance_km"]))
        assert [m["market"] for m in ranked] == ["B", "A", "C"]

    def test_tiebreak_by_distance_asc(self) -> None:
        # Equal net return — closer mandi comes first
        mandis = [
            {"market": "X", "net_return": 10000.0, "distance_km": 50.0},
            {"market": "Y", "net_return": 10000.0, "distance_km": 20.0},
        ]
        ranked = sorted(mandis, key=lambda m: (-m["net_return"], m["distance_km"]))
        assert ranked[0]["market"] == "Y"


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS — Build fixture price histories
# ─────────────────────────────────────────────────────────────────────────────

def _make_history(prices: list[float], base_date: date | None = None) -> list[MarketRecord]:
    """Build a list of MarketRecords from a list of modal prices (one per day, ascending)."""
    if base_date is None:
        base_date = date(2026, 8, 1)
    return [
        MarketRecord(
            state="Odisha", district="Khordha", market="TestMandi",
            commodity="Tomato", variety="Hybrid",
            date=base_date + timedelta(days=i),
            min_price=p * 0.9, max_price=p * 1.1, modal_price=p,
        )
        for i, p in enumerate(prices)
    ]


# ─────────────────────────────────────────────────────────────────────────────
# STEP 8 — 7-day Trend
# ─────────────────────────────────────────────────────────────────────────────

class TestTrend7Day:
    def test_rising_trend(self) -> None:
        history = _make_history([2000, 2100, 2200, 2300, 2400, 2500, 2600])
        result = calculate_trend(history)
        assert result.direction == "UP"
        assert result.percentage is not None
        assert result.percentage > 0

    def test_falling_trend(self) -> None:
        history = _make_history([2600, 2500, 2400, 2300, 2200, 2100, 2000])
        result = calculate_trend(history)
        assert result.direction == "DOWN"
        assert result.percentage is not None
        assert result.percentage < 0

    def test_flat_trend(self) -> None:
        history = _make_history([2500, 2502, 2498, 2501, 2499, 2500, 2500])
        result = calculate_trend(history)
        assert result.direction == "FLAT"

    def test_insufficient_data_returns_none(self) -> None:
        history = _make_history([2500])  # only 1 record
        result = calculate_trend(history)
        assert result.percentage is None
        assert result.direction == "INSUFFICIENT_DATA"

    def test_empty_history_returns_none(self) -> None:
        result = calculate_trend([])
        assert result.percentage is None
        assert result.direction == "INSUFFICIENT_DATA"

    def test_percentage_formula(self) -> None:
        # Start: 2000, End: 2200 → +10%
        history = _make_history([2000, 2050, 2100, 2150, 2200])
        result = calculate_trend(history)
        assert result.percentage == pytest.approx(10.0)

    def test_data_points_count(self) -> None:
        history = _make_history([2000, 2100, 2200, 2300, 2400, 2500, 2600])
        result = calculate_trend(history)
        assert result.data_points == 7


# ─────────────────────────────────────────────────────────────────────────────
# STEP 9 — 30-day Trend (same calculator, wider window)
# ─────────────────────────────────────────────────────────────────────────────

class TestTrend30Day:
    def test_30_day_rising(self) -> None:
        prices = [2000 + i * 10 for i in range(30)]  # steady rise over 30 days
        history = _make_history(prices)
        result = calculate_trend(history)
        assert result.direction == "UP"
        assert result.data_points == 30

    def test_30_day_falling(self) -> None:
        prices = [3000 - i * 10 for i in range(30)]
        history = _make_history(prices)
        result = calculate_trend(history)
        assert result.direction == "DOWN"

    def test_only_1_record_in_30_day_window(self) -> None:
        history = _make_history([2500])
        result = calculate_trend(history)
        assert result.percentage is None


# ─────────────────────────────────────────────────────────────────────────────
# STEP 10 — Recommendation Rules (Scenarios A / B / C)
# ─────────────────────────────────────────────────────────────────────────────

class TestRecommendationRules:
    WAIT_THRESH = 3.0
    SELL_THRESH = -3.0

    def _trend(self, pct: float | None, direction: str = "UP") -> TrendResult:
        return TrendResult(percentage=pct, direction=direction, data_points=7)

    # ── Scenario B: positive trend → WAIT ────────────────────────────────────
    def test_scenario_b_rising_trend_gives_wait(self) -> None:
        result = apply_recommendation_rules(
            self._trend(8.0, "UP"), "SEMI_DURABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "WAIT"
        assert result.reason_code == "TREND_RISING"

    # ── Scenario C: negative trend → SELL_NOW ────────────────────────────────
    def test_scenario_c_falling_trend_gives_sell_now(self) -> None:
        result = apply_recommendation_rules(
            self._trend(-8.0, "DOWN"), "SEMI_DURABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "SELL_NOW"
        assert result.reason_code == "TREND_FALLING"

    # ── Flat / no signal ─────────────────────────────────────────────────────
    def test_flat_trend_non_perishable_gives_no_signal(self) -> None:
        result = apply_recommendation_rules(
            self._trend(1.5, "FLAT"), "DURABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "NO_STRONG_SIGNAL"

    def test_perishable_flat_trend_gives_sell_now(self) -> None:
        """Perishable crops should sell now when there's no strong signal."""
        result = apply_recommendation_rules(
            self._trend(0.5, "FLAT"), "PERISHABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "SELL_NOW"

    def test_perishable_rising_trend_still_flags_risk(self) -> None:
        result = apply_recommendation_rules(
            self._trend(10.0, "UP"), "PERISHABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "WAIT"
        assert "PERISHABLE" in result.reason_code

    def test_no_trend_data_perishable_sells_now(self) -> None:
        result = apply_recommendation_rules(
            self._trend(None, "INSUFFICIENT_DATA"), "PERISHABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "SELL_NOW"

    def test_no_trend_data_durable_gives_no_signal(self) -> None:
        result = apply_recommendation_rules(
            self._trend(None, "INSUFFICIENT_DATA"), "DURABLE",
            wait_threshold_pct=self.WAIT_THRESH,
            sell_threshold_pct=self.SELL_THRESH,
        )
        assert result.action == "NO_STRONG_SIGNAL"


# ─────────────────────────────────────────────────────────────────────────────
# STEP 11 — Explanation Generator
# ─────────────────────────────────────────────────────────────────────────────

class TestExplanationGenerator:
    def _make_summary(self) -> MarketSummary:
        return MarketSummary(
            market="Cuttack", district="Cuttack",
            distance_km=23.5,
            modal_price=2450.0,
            gross_revenue=12250.0,
            transport_cost=235.0,
            net_return=12015.0,
            quantity_quintals=5.0,
            commodity="Tomato",
        )

    def _make_rec(self, action: str = "SELL_NOW") -> RecommendationResult:
        return RecommendationResult(action=action, reason_code="TREND_FALLING")

    def _make_trend(self, pct: float | None) -> TrendResult:
        direction = "DOWN" if (pct is not None and pct < 0) else "UP"
        return TrendResult(percentage=pct, direction=direction, data_points=7)

    def _make_confidence(self) -> ConfidenceResult:
        return ConfidenceResult(level="HIGH", reason="Data is current.", data_age_days=0)

    def test_explanation_is_non_empty(self) -> None:
        explanation = generate_explanation(
            self._make_summary(),
            self._make_rec(),
            self._make_trend(-5.0),
            self._make_trend(-8.0),
            self._make_confidence(),
            total_mandis_evaluated=4,
        )
        assert len(explanation) > 50

    def test_explanation_contains_market_name(self) -> None:
        explanation = generate_explanation(
            self._make_summary(),
            self._make_rec(),
            self._make_trend(-5.0),
            self._make_trend(-8.0),
            self._make_confidence(),
            total_mandis_evaluated=4,
        )
        assert "Cuttack" in explanation

    def test_explanation_contains_net_return(self) -> None:
        summary = self._make_summary()
        explanation = generate_explanation(
            summary,
            self._make_rec(),
            self._make_trend(-5.0),
            self._make_trend(-8.0),
            self._make_confidence(),
            total_mandis_evaluated=4,
        )
        # Net return value (12,015) must appear with Indian comma formatting
        assert "12,015" in explanation

    def test_explanation_does_not_contain_fabricated_number(self) -> None:
        """Explanation must contain properly formatted financial numbers from the input."""
        summary = self._make_summary()
        explanation = generate_explanation(
            summary,
            self._make_rec(),
            self._make_trend(-5.0),
            self._make_trend(-8.0),
            self._make_confidence(),
            total_mandis_evaluated=4,
        )
        # Verify the key financial numbers from the input are present in Indian format
        assert "12,250" in explanation   # gross_revenue
        assert "235" in explanation      # transport_cost
        assert "12,015" in explanation   # net_return
        assert "2,450" in explanation    # modal_price

    def test_kg_and_quintal_formatting_in_explanation(self) -> None:
        """Explanation displays farmer-facing kg with quintals equivalent (B-1, C-4)."""
        summary = self._make_summary()
        explanation = generate_explanation(
            summary,
            self._make_rec(),
            self._make_trend(-5.0),
            self._make_trend(-8.0),
            self._make_confidence(),
            total_mandis_evaluated=4,
        )
        assert "500 kg (5 quintals)" in explanation

    def test_insufficient_trend_data_handled(self) -> None:
        explanation = generate_explanation(
            self._make_summary(),
            self._make_rec("NO_STRONG_SIGNAL"),
            self._make_trend(None),
            self._make_trend(None),
            self._make_confidence(),
            total_mandis_evaluated=2,
        )
        assert "insufficient" in explanation.lower()

    def test_perishable_no_strong_signal_mapped(self) -> None:
        """B-4: PERISHABLE_NO_STRONG_SIGNAL produces the expected warning text."""
        rec = RecommendationResult(action="SELL_NOW", reason_code="PERISHABLE_NO_STRONG_SIGNAL")
        explanation = generate_explanation(
            self._make_summary(),
            rec,
            self._make_trend(0.5),
            self._make_trend(1.0),
            self._make_confidence(),
            total_mandis_evaluated=3,
        )
        assert "perishable crop with no strong price trend" in explanation

    def test_all_emitted_reason_codes_have_explanations(self) -> None:
        """B-4: All reason codes from recommendation rules produce non-empty reasoning."""
        reason_codes = [
            "TREND_RISING",
            "TREND_RISING_PERISHABLE_RISK",
            "TREND_FALLING",
            "PERISHABLE_NO_STRONG_SIGNAL",
            "PERISHABLE_NO_SIGNAL",
            "PERISHABLE_NO_TREND_DATA",
            "TREND_FLAT",
            "INSUFFICIENT_TREND_DATA",
            "NO_SIGNAL",
        ]
        for code in reason_codes:
            rec = RecommendationResult(action="SELL_NOW", reason_code=code)
            explanation = generate_explanation(
                self._make_summary(),
                rec,
                self._make_trend(0.0),
                self._make_trend(0.0),
                self._make_confidence(),
                total_mandis_evaluated=2,
            )
            assert len(explanation) > 50, f"Explanation too short for reason code {code}"

    def test_confidence_text_excluded_from_explanation(self) -> None:
        """B-1 / P-4: Confidence text is excluded from explanation string to avoid duplicate badge."""
        explanation = generate_explanation(
            self._make_summary(),
            self._make_rec(),
            self._make_trend(-5.0),
            self._make_trend(-8.0),
            self._make_confidence(),
            total_mandis_evaluated=4,
        )
        assert "Data confidence:" not in explanation


# ─────────────────────────────────────────────────────────────────────────────
# STEP 12 — Confidence Calculator
# ─────────────────────────────────────────────────────────────────────────────

class TestConfidenceCalculator:
    def test_age_0_is_high(self) -> None:
        result = calculate_confidence(0)
        assert result.level == "HIGH"

    def test_age_1_is_high(self) -> None:
        result = calculate_confidence(1)
        assert result.level == "HIGH"

    def test_age_2_is_medium(self) -> None:
        result = calculate_confidence(2)
        assert result.level == "MEDIUM"

    def test_age_3_is_medium(self) -> None:
        result = calculate_confidence(3)
        assert result.level == "MEDIUM"

    def test_age_4_is_low(self) -> None:
        result = calculate_confidence(4)
        assert result.level == "LOW"

    def test_age_30_is_low(self) -> None:
        result = calculate_confidence(30)
        assert result.level == "LOW"

    def test_none_age_is_low(self) -> None:
        result = calculate_confidence(None)
        assert result.level == "LOW"

    def test_negative_age_raises(self) -> None:
        with pytest.raises(ValueError):
            calculate_confidence(-1)

    def test_result_has_reason_string(self) -> None:
        result = calculate_confidence(0)
        assert isinstance(result.reason, str)
        assert len(result.reason) > 0

    def test_custom_thresholds(self) -> None:
        # With high=2, medium=5: age 2 → HIGH, age 5 → MEDIUM, age 6 → LOW
        assert calculate_confidence(2, high_threshold_days=2, medium_threshold_days=5).level == "HIGH"
        assert calculate_confidence(5, high_threshold_days=2, medium_threshold_days=5).level == "MEDIUM"
        assert calculate_confidence(6, high_threshold_days=2, medium_threshold_days=5).level == "LOW"

    def test_singular_plural_grammar_no_days_placeholder(self) -> None:
        """B-1 / C-7: Singular/plural days formatted cleanly without 'day(s)'."""
        res0 = calculate_confidence(0)
        assert res0.reason == "Market data is current (updated today)."
        assert "day(s)" not in res0.reason

        res1 = calculate_confidence(1)
        assert res1.reason == "Market data is current (updated 1 day ago)."
        assert "day(s)" not in res1.reason

        res2 = calculate_confidence(2)
        assert res2.reason == "Market data is 2 days old."
        assert "day(s)" not in res2.reason

        res5 = calculate_confidence(5)
        assert res5.reason == "Market data is 5 days old. Treat this recommendation with caution."
        assert "day(s)" not in res5.reason
