"""
app/domain/transport/calculator.py

Transport cost calculation (Step 5).
Pure function — no I/O.

Formula (from memory.md §4):
    transport_cost = distance_km × freight_rate × quantity_quintals

freight_rate is in INR per quintal per km.
This is a demo assumption; the UI must label it as such.
"""
from __future__ import annotations


def calculate_transport_cost(
    distance_km: float,
    quantity_quintals: float,
    freight_rate_per_quintal_km: float,
) -> float:
    """
    Return the estimated transport cost in INR.

    Parameters
    ----------
    distance_km:
        Haversine distance from farmer to mandi (km).
    quantity_quintals:
        Crop quantity in quintals (after kg→quintal conversion).
    freight_rate_per_quintal_km:
        Freight assumption in INR per quintal per km.
        Must be explicitly documented as an assumption in the UI.

    Returns
    -------
    float
        Transport cost in INR, rounded to 2 decimal places.
    """
    if distance_km < 0:
        raise ValueError(f"distance_km must be non-negative, got {distance_km}")
    if quantity_quintals <= 0:
        raise ValueError(f"quantity_quintals must be positive, got {quantity_quintals}")
    if freight_rate_per_quintal_km < 0:
        raise ValueError(f"freight_rate must be non-negative, got {freight_rate_per_quintal_km}")

    return round(distance_km * freight_rate_per_quintal_km * quantity_quintals, 2)
