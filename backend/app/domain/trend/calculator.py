"""
app/domain/trend/calculator.py

7-day and 30-day transparent price trend calculation (Steps 8–9).
Pure function — no I/O.

Formula:
    trend = ((current_price - reference_price) / reference_price) × 100

Where:
    current_price   = modal_price of the most recent record in the window
    reference_price = modal_price at the start of the window

If there are fewer than 2 data points in the window, trend is None (insufficient data).
This null case is intentional — do not invent a trend from a single data point.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.ports.market_data import MarketRecord


@dataclass(frozen=True)
class TrendResult:
    """
    Result of a trend calculation.

    percentage:   Signed % change over the window. None = insufficient data.
    direction:    "UP" | "DOWN" | "FLAT" | "INSUFFICIENT_DATA"
    data_points:  Number of records used in the calculation.
    """
    percentage: float | None
    direction: str
    data_points: int


def calculate_trend(
    price_history: list[MarketRecord],
    *,
    flat_threshold_pct: float = 1.0,
) -> TrendResult:
    """
    Calculate the price trend over a window of historical records.

    Parameters
    ----------
    price_history:
        Records sorted ascending by date (oldest first).
        These should already be filtered to the desired window (7 or 30 days)
        before calling this function.
    flat_threshold_pct:
        Percentage change below which the trend is considered FLAT.

    Returns
    -------
    TrendResult
        percentage = None if fewer than 2 data points are available.
    """
    if len(price_history) < 2:
        return TrendResult(
            percentage=None,
            direction="INSUFFICIENT_DATA",
            data_points=len(price_history),
        )

    # Oldest and newest records in the window
    reference_record = price_history[0]
    current_record = price_history[-1]

    reference_price = reference_record.modal_price
    current_price = current_record.modal_price

    if reference_price == 0:
        return TrendResult(
            percentage=None,
            direction="INSUFFICIENT_DATA",
            data_points=len(price_history),
        )

    pct_change = round(
        ((current_price - reference_price) / reference_price) * 100,
        2,
    )

    if abs(pct_change) < flat_threshold_pct:
        direction = "FLAT"
    elif pct_change > 0:
        direction = "UP"
    else:
        direction = "DOWN"

    return TrendResult(
        percentage=pct_change,
        direction=direction,
        data_points=len(price_history),
    )
