"""
app/domain/explanation/generator.py

Explanation generator (Step 11).
Generates human-readable text exclusively from structured backend data.
Never invents numbers — only formats values that exist in the result.
No LLM. No string interpolation from unvalidated external input.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.domain.confidence.calculator import ConfidenceResult
from app.domain.explanation.formatting import (
    format_currency,
    format_distance_text,
    format_quantity,
)
from app.domain.recommendation.rules import RecommendationResult
from app.domain.trend.calculator import TrendResult


@dataclass
class MarketSummary:
    """Lightweight struct of one mandi's computed values — passed to the generator."""
    market: str
    district: str
    distance_km: float
    modal_price: float          # INR/quintal
    gross_revenue: float        # INR
    transport_cost: float       # INR
    net_return: float           # INR
    quantity_quintals: float
    commodity: str


def generate_explanation(
    recommended: MarketSummary,
    recommendation: RecommendationResult,
    trend_7d: TrendResult,
    trend_30d: TrendResult,
    confidence: ConfidenceResult,
    total_mandis_evaluated: int,
) -> str:
    """
    Build a plain-language explanation of the recommendation.
    All numbers in the returned string come from the structured inputs —
    never invented by this function.

    Returns
    -------
    str
        A concise, farmer-facing explanation in English.
    """
    parts: list[str] = []

    # ── Action headline ───────────────────────────────────────────────────
    action_text = {
        "SELL_NOW": "Sell now",
        "WAIT": "Consider waiting",
        "NO_STRONG_SIGNAL": "No strong signal — review carefully",
    }.get(recommendation.action, recommendation.action)

    dist_str = format_distance_text(recommended.distance_km)
    parts.append(
        f"{action_text} at {recommended.market} ({recommended.district}), {dist_str}."
    )

    # ── Net return (B-1, C-4) ─────────────────────────────────────────────
    qty_str = format_quantity(recommended.quantity_quintals)
    gross_str = format_currency(recommended.gross_revenue)
    price_str = format_currency(recommended.modal_price)
    trans_str = format_currency(recommended.transport_cost)
    net_str = format_currency(recommended.net_return)

    parts.append(
        f"Selling {qty_str} of {recommended.commodity} at ₹{price_str}/quintal "
        f"gives a gross revenue of ₹{gross_str}. "
        f"After estimated transport cost of ₹{trans_str}, "
        f"the expected net return is ₹{net_str}."
    )

    # ── Comparison ────────────────────────────────────────────────────────
    if total_mandis_evaluated > 1:
        parts.append(
            f"This is the best net return among {total_mandis_evaluated} nearby mandis evaluated."
        )

    # ── Trend ─────────────────────────────────────────────────────────────
    if trend_7d.percentage is not None:
        direction_text = {
            "UP": "risen",
            "DOWN": "fallen",
            "FLAT": "remained flat",
        }.get(trend_7d.direction, trend_7d.direction.lower())
        parts.append(
            f"7-day trend: prices have {direction_text} "
            f"by {trend_7d.percentage:+.1f}% over the past week."
        )
    else:
        parts.append("7-day trend: insufficient data to calculate.")

    if trend_30d.percentage is not None:
        direction_text = {
            "UP": "risen",
            "DOWN": "fallen",
            "FLAT": "remained flat",
        }.get(trend_30d.direction, trend_30d.direction.lower())
        parts.append(
            f"30-day trend: prices have {direction_text} "
            f"by {trend_30d.percentage:+.1f}% over the past month."
        )

    # ── Reasoning (B-4: maps all reason codes without missing any) ───────
    reason_text = {
        "TREND_RISING": "Prices are rising — waiting may yield a higher return.",
        "TREND_RISING_PERISHABLE_RISK": (
            "Prices are rising, but this is a perishable crop. "
            "Weigh the spoilage risk against the potential gain from waiting."
        ),
        "TREND_FALLING": "Prices are falling — selling now avoids further decline.",
        "PERISHABLE_NO_STRONG_SIGNAL": (
            "This is a perishable crop with no strong price trend — selling now reduces spoilage risk."
        ),
        "PERISHABLE_NO_SIGNAL": (
            "This is a perishable crop with no strong price trend — selling now reduces spoilage risk."
        ),
        "PERISHABLE_NO_TREND_DATA": (
            "Insufficient trend data for a perishable crop — selling now is the safer choice."
        ),
        "TREND_FLAT": "Prices are relatively stable. No strong directional signal.",
        "INSUFFICIENT_TREND_DATA": "Not enough historical data to calculate a reliable trend.",
        "NO_SIGNAL": "No strong directional trend detected.",
    }.get(recommendation.reason_code, "")

    if reason_text:
        parts.append(reason_text)

    # Note: Confidence is displayed in the dedicated ConfidenceBadge component
    # to avoid duplication in explanation bullets (B-1, P-4).

    return " ".join(parts)
