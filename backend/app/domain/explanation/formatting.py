"""
app/domain/explanation/formatting.py

Centralized formatting utilities for farmer-facing explanations (B-1, C-1, C-4, C-7).
"""
from __future__ import annotations


def format_currency(amount: float | int | None) -> str:
    """
    Format currency with Indian comma separators.
    Examples: 2776 -> '2,776', 13880 -> '13,880', 27759999972 -> '27,759,999,972'.
    """
    if amount is None:
        return "0"
    int_val = int(round(amount))
    return f"{int_val:,}"


def format_quantity(quantity_quintals: float) -> str:
    """
    Format quantity in farmer-facing kg terminology with supporting quintals equivalent.
    Examples:
        5.0 -> '500 kg (5 quintals)'
        1.0 -> '100 kg (1 quintal)'
        1.5 -> '150 kg (1.5 quintals)'
        1.505 -> '150.5 kg (1.505 quintals)'
    """
    kg = quantity_quintals * 100.0
    kg_int = int(round(kg))
    kg_str = f"{kg_int:,}" if abs(kg - kg_int) < 1e-4 else f"{kg:g}"

    q_int = int(round(quantity_quintals))
    q_str = f"{q_int}" if abs(quantity_quintals - q_int) < 1e-4 else f"{quantity_quintals:g}"

    if q_str == "1":
        return f"{kg_str} kg (1 quintal)"
    return f"{kg_str} kg ({q_str} quintals)"


def format_distance_text(distance_km: float) -> str:
    """
    Format distance for clear farmer readability (C-1).
    Examples:
        0.0 -> 'at your location'
        0.5 -> '< 1 km away'
        153.4 -> '153.4 km away'
    """
    if distance_km < 0.05:
        return "at your location"
    if distance_km < 1.0:
        return "< 1 km away"
    return f"{distance_km:.1f} km away"


def format_days_ago(days: int | None) -> str:
    """
    Format relative days without awkward 'day(s)' syntax (C-7).
    Examples:
        0 -> 'updated today'
        1 -> 'updated 1 day ago'
        2 -> 'updated 2 days ago'
    """
    if days is None:
        return ""
    if days == 0:
        return "updated today"
    if days == 1:
        return "updated 1 day ago"
    return f"updated {days} days ago"
