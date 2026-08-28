"""
app/api/v1/markets.py

GET /api/v1/markets        — mandi metadata (api.md §9)
GET /api/v1/markets/prices — price records  (api.md §10)
"""
from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_market_data
from app.ports.market_data import MarketDataPort
from app.schemas.market import MandiOut, PriceRecordOut

router = APIRouter()


@router.get("/markets")
async def list_markets(
    state: str | None = Query(default=None),
    district: str | None = Query(default=None),
    commodity: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    market_data: MarketDataPort = Depends(get_market_data),
):
    """Return mandi metadata, optionally filtered by state/district."""
    mandis = market_data.get_mandis(state=state, district=district)

    # If commodity provided, filter to mandis that have data for it
    if commodity:
        records = market_data.get_price_records(commodity)
        markets_with_data = {r.market for r in records}
        mandis = [m for m in mandis if m.market in markets_with_data]

    mandis = mandis[:limit]
    items = [
        MandiOut(
            id=m.market_id,
            name=m.market,
            state=m.state,
            district=m.district,
            latitude=m.latitude,
            longitude=m.longitude,
        ).model_dump()
        for m in mandis
    ]
    return {"data": items}


@router.get("/markets/prices")
async def list_prices(
    commodity: str | None = Query(default=None),
    state: str | None = Query(default=None),
    district: str | None = Query(default=None),
    market: str | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    market_data: MarketDataPort = Depends(get_market_data),
):
    """Return normalized price records with optional filters."""
    # commodity is optional — but without it we'd return everything; allow it
    commodity_str = commodity or ""

    if commodity_str:
        records = market_data.get_price_records(
            commodity_str,
            state=state,
            district=district,
            market=market,
            start_date=start_date,
            end_date=end_date,
        )
    else:
        # No commodity filter — gather all, then apply other filters
        all_commodities = market_data.get_commodities()
        records = []
        for c in all_commodities:
            records.extend(
                market_data.get_price_records(
                    c,
                    state=state,
                    district=district,
                    market=market,
                    start_date=start_date,
                    end_date=end_date,
                )
            )
        records.sort(key=lambda r: r.date, reverse=True)

    records = records[:limit]

    # Build market_id lookup from metadata
    all_mandis = market_data.get_mandis()
    market_id_map = {m.market: m.market_id for m in all_mandis}

    items = [
        PriceRecordOut(
            market_id=market_id_map.get(r.market),
            market_name=r.market,
            district=r.district,
            state=r.state,
            commodity=r.commodity,
            variety=r.variety,
            date=r.date.isoformat(),
            min_price=r.min_price,
            max_price=r.max_price,
            modal_price=r.modal_price,
            unit=r.unit,
        ).model_dump()
        for r in records
    ]
    return {"data": items}
