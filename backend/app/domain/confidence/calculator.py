"""
app/domain/confidence/calculator.py

Qualitative confidence calculator (Step 12).
Based entirely on data freshness — never a fabricated percentage.

Levels (from memory.md §7):
    HIGH   → data updated today or yesterday   (age ≤ 1 day)
    MEDIUM → data is 2–3 days old
    LOW    → data is older than 3 days or unavailable
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfidenceResult:
    level: str        # "HIGH" | "MEDIUM" | "LOW"
    reason: str       # Human-readable explanation of the confidence level
    data_age_days: int | None


def calculate_confidence(
    data_age_days: int | None,
    *,
    high_threshold_days: int = 1,
    medium_threshold_days: int = 3,
) -> ConfidenceResult:
    """
    Return a qualitative confidence label based on data age.

    Parameters
    ----------
    data_age_days:
        Number of days since the most recent price record.
        None means no data is available at all.
    high_threshold_days:
        Data this fresh or fresher → HIGH.
    medium_threshold_days:
        Data fresher than this → MEDIUM. Older → LOW.

    Returns
    -------
    ConfidenceResult
        Never contains a fabricated percentage.
    """
    if data_age_days is None:
        return ConfidenceResult(
            level="LOW",
            reason="No market data available for this commodity and mandi.",
            data_age_days=None,
        )

    if data_age_days < 0:
        raise ValueError(f"data_age_days must be non-negative, got {data_age_days}")

    if data_age_days == 0:
        return ConfidenceResult(
            level="HIGH",
            reason="Market data is current (updated today).",
            data_age_days=0,
        )

    if data_age_days == 1:
        return ConfidenceResult(
            level="HIGH",
            reason="Market data is current (updated 1 day ago).",
            data_age_days=1,
        )

    if data_age_days <= high_threshold_days:
        return ConfidenceResult(
            level="HIGH",
            reason=f"Market data is current (updated {data_age_days} days ago).",
            data_age_days=data_age_days,
        )

    if data_age_days <= medium_threshold_days:
        return ConfidenceResult(
            level="MEDIUM",
            reason=f"Market data is {data_age_days} days old.",
            data_age_days=data_age_days,
        )

    return ConfidenceResult(
        level="LOW",
        reason=f"Market data is {data_age_days} days old. Treat this recommendation with caution.",
        data_age_days=data_age_days,
    )
