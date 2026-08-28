"""
app/domain/recommendation/rules.py

Sell / Wait / No-Strong-Signal recommendation rules (Step 10).
Pure function — no I/O, no LLM.

Decision logic:
  1. If 7-day trend > +WAIT_THRESHOLD %      → WAIT  (price is rising; wait for higher return)
  2. If 7-day trend < −SELL_THRESHOLD %      → SELL_NOW (price is falling; sell before it drops further)
  3. PERISHABLE commodity with no strong signal → biases toward SELL_NOW regardless of trend
  4. Otherwise                               → NO_STRONG_SIGNAL

Thresholds come from config (settable per-deployment) — not hardcoded here.
All rules are transparent and auditable.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.domain.trend.calculator import TrendResult


@dataclass(frozen=True)
class RecommendationResult:
    """
    Output of the recommendation engine.

    action:      SELL_NOW | WAIT | NO_STRONG_SIGNAL
    reason_code: short machine-readable code for the explanation generator
    """
    action: str         # "SELL_NOW" | "WAIT" | "NO_STRONG_SIGNAL"
    reason_code: str    # e.g. "TREND_FALLING", "TREND_RISING", "PERISHABLE_NO_SIGNAL", "NO_SIGNAL"


def apply_recommendation_rules(
    trend_7d: TrendResult,
    perishability: str,
    *,
    wait_threshold_pct: float = 3.0,
    sell_threshold_pct: float = -3.0,
) -> RecommendationResult:
    """
    Apply deterministic sell/wait rules.

    Parameters
    ----------
    trend_7d:
        Result of the 7-day trend calculation.
    perishability:
        "PERISHABLE" | "SEMI_DURABLE" | "DURABLE"
    wait_threshold_pct:
        If trend_7d.percentage > this → WAIT.
    sell_threshold_pct:
        If trend_7d.percentage < this (negative) → SELL_NOW.

    Returns
    -------
    RecommendationResult
    """
    pct = trend_7d.percentage

    # No data → cannot make a strong signal
    if pct is None:
        if perishability == "PERISHABLE":
            # Perishable with no trend data: default to sell now to avoid spoilage
            return RecommendationResult(
                action="SELL_NOW",
                reason_code="PERISHABLE_NO_TREND_DATA",
            )
        return RecommendationResult(
            action="NO_STRONG_SIGNAL",
            reason_code="INSUFFICIENT_TREND_DATA",
        )

    # Strong rising trend → wait for higher prices
    if pct > wait_threshold_pct:
        # But perishable crops cannot wait long — flag it but still report trend
        if perishability == "PERISHABLE":
            return RecommendationResult(
                action="WAIT",
                reason_code="TREND_RISING_PERISHABLE_RISK",
            )
        return RecommendationResult(action="WAIT", reason_code="TREND_RISING")

    # Falling trend → sell now before further price decline
    if pct < sell_threshold_pct:
        return RecommendationResult(action="SELL_NOW", reason_code="TREND_FALLING")

    # Trend is flat — perishable crops should not wait
    if perishability == "PERISHABLE":
        return RecommendationResult(
            action="SELL_NOW",
            reason_code="PERISHABLE_NO_STRONG_SIGNAL",
        )

    return RecommendationResult(action="NO_STRONG_SIGNAL", reason_code="TREND_FLAT")
