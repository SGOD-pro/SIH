"""
app/domain/net_return/calculator.py

Net return and quantity normalization (Steps 3 + 6).
Pure functions — no I/O.

Formulas (from memory.md §4):
    quantity_quintals = quantity_kg / 100
    gross_revenue     = modal_price × quantity_quintals         (INR)
    net_return        = gross_revenue − transport_cost          (INR)
"""
from __future__ import annotations


def normalize_quantity(quantity_kg: float) -> float:
    """
    Convert kg → quintals.

    1 quintal = 100 kg.
    Mandi prices are per-quintal, so all calculations normalize to quintals first.

    Returns
    -------
    float
        Quantity in quintals, rounded to 4 decimal places.
    """
    if quantity_kg <= 0:
        raise ValueError(f"quantity_kg must be positive, got {quantity_kg}")
    return round(quantity_kg / 100.0, 4)


def calculate_gross_revenue(
    modal_price_per_quintal: float,
    quantity_quintals: float,
) -> float:
    """
    Gross revenue = modal_price × quantity_quintals (INR).

    Parameters
    ----------
    modal_price_per_quintal:
        Market modal price in INR per quintal.
    quantity_quintals:
        Farmer's quantity in quintals.
    """
    if modal_price_per_quintal <= 0:
        raise ValueError(f"modal_price must be positive, got {modal_price_per_quintal}")
    if quantity_quintals <= 0:
        raise ValueError(f"quantity_quintals must be positive, got {quantity_quintals}")
    return round(modal_price_per_quintal * quantity_quintals, 2)


def calculate_net_return(
    gross_revenue: float,
    transport_cost: float,
) -> float:
    """
    Net return = gross_revenue − transport_cost (INR).

    May be negative if transport cost exceeds gross revenue.
    Callers should check for this and surface it clearly in the explanation.
    """
    if transport_cost < 0:
        raise ValueError(f"transport_cost must be non-negative, got {transport_cost}")
    return round(gross_revenue - transport_cost, 2)
