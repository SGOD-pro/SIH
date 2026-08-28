"""
app/domain/geography/distance.py

Haversine distance calculation (Step 4).
Pure function — no I/O, no network, independently unit-testable.
"""
from __future__ import annotations

import math


_EARTH_RADIUS_KM = 6371.0


def haversine_km(
    lat1: float, lon1: float,
    lat2: float, lon2: float,
) -> float:
    """
    Return the great-circle distance in kilometres between two points
    specified in decimal degrees.

    This is a straight-line geographic estimate (not road distance).
    The UI should communicate this distinction to farmers.
    """
    lat1_r = math.radians(lat1)
    lat2_r = math.radians(lat2)
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(lat1_r) * math.cos(lat2_r) * math.sin(d_lon / 2) ** 2
    )
    c = 2 * math.asin(math.sqrt(a))
    return _EARTH_RADIUS_KM * c
