"""
app/application/recommendation_service.py

RecommendationService — wires Steps 1–12 into one callable.

Dependency direction:
    Router → RecommendationService → domain functions + MarketDataPort

The router must NOT call domain functions directly (boundary.md §4).
This service is the only orchestrator.
"""
from __future__ import annotations

import logging
from datetime import date

from app.core.config import settings
from app.domain.confidence.calculator import calculate_confidence
from app.domain.explanation.generator import MarketSummary, generate_explanation
from app.domain.geography.distance import haversine_km
from app.domain.net_return.calculator import (
    calculate_gross_revenue,
    calculate_net_return,
    normalize_quantity,
)
from app.domain.perishability.rules import get_perishability, load_perishability_map
from app.domain.recommendation.rules import apply_recommendation_rules
from app.domain.transport.calculator import calculate_transport_cost
from app.domain.trend.calculator import calculate_trend
from app.ports.market_data import MandiMetadata, MarketDataPort, MarketRecord
from app.schemas.recommendation import (
    ConfidenceOut,
    LocationIn,
    MarketResult,
    QueryEcho,
    RecommendationResponseData,
    RecommendationSummary,
)

logger = logging.getLogger(__name__)

# Load perishability rules once at import time
_PERISHABILITY_MAP = load_perishability_map(settings.commodity_rules_json)

_FREIGHT_NOTE = (
    "This transport cost is a demo assumption "
    f"(₹{settings.default_freight_rate_per_quintal_km:.1f}/quintal/km). "
    "Replace with actual local freight rates for production use."
)


class UnsupportedCommodityError(ValueError):
    """Raised when the requested commodity is not recognized or supported."""


class NoCoverageError(ValueError):
    """Raised when the commodity is supported, but no mandis have coverage in the requested area."""


class RecommendationService:
    def __init__(self, market_data: MarketDataPort) -> None:
        self._data = market_data

    def get_recommendation(
        self,
        commodity: str,
        quantity_kg: float,
        farmer_lat: float,
        farmer_lon: float,
        max_markets: int = 5,
        as_of: date | None = None,
    ) -> RecommendationResponseData:
        """
        Run the full recommendation pipeline for a single farmer request.

        Raises
        ------
        UnsupportedCommodityError
            If the commodity is not recognized by the platform.
        NoCoverageError
            If no mandis with price data for this commodity exist in range.
        """
        if as_of is None:
            as_of = date.today()
        logger.info(
            "Evaluating recommendation: commodity='%s', quantity=%.1f kg, location=(%.4f, %.4f)",
            commodity,
            quantity_kg,
            farmer_lat,
            farmer_lon,
        )

        # ── 0. Validate commodity is supported ───────────────────────────────
        supported = [c.lower() for c in self._data.get_commodities()]
        if commodity.strip().lower() not in supported:
            logger.warning("Unsupported commodity requested: '%s'", commodity)
            raise UnsupportedCommodityError(
                f"Commodity '{commodity}' is not supported. "
                f"Supported: {', '.join(self._data.get_commodities())}"
            )

        # ── 3. Quantity normalization ─────────────────────────────────────────
        quantity_quintals = normalize_quantity(quantity_kg)

        # ── 1+2. Load prices + discover nearby mandis ─────────────────────────
        all_prices = self._data.get_price_records(commodity)
        if not all_prices:
            logger.warning("No price data for commodity '%s'", commodity)
            raise NoCoverageError(
                f"No price data available for commodity '{commodity}'."
            )

        # Build latest-price lookup per market
        latest_by_market: dict[str, MarketRecord] = {}
        for record in all_prices:
            existing = latest_by_market.get(record.market)
            if existing is None or record.date > existing.date:
                latest_by_market[record.market] = record

        # Get all mandis that have data for this commodity, within radius
        all_mandis = self._data.get_mandis()
        mandi_map: dict[str, MandiMetadata] = {m.market: m for m in all_mandis}

        candidates: list[dict] = []
        for market_name, latest in latest_by_market.items():
            mandi = mandi_map.get(market_name)
            if mandi is None:
                # No coordinate metadata — skip
                logger.debug("No coordinate metadata for market '%s', skipping", market_name)
                continue

            distance_km = haversine_km(
                farmer_lat, farmer_lon,
                mandi.latitude, mandi.longitude,
            )
            if distance_km > settings.max_radius_km:
                continue

            candidates.append({
                "mandi": mandi,
                "latest": latest,
                "distance_km": round(distance_km, 2),
                "data_age_days": (as_of - latest.date).days,
            })

        if not candidates:
            logger.warning(
                "No coverage for commodity='%s' near (%.4f, %.4f) within %.0f km",
                commodity,
                farmer_lat,
                farmer_lon,
                settings.max_radius_km,
            )
            raise NoCoverageError(
                f"No mandis with '{commodity}' price data found within "
                f"{settings.max_radius_km:.0f} km of the given location."
            )

        logger.info(
            "Found %d candidate mandis within %.0f km radius for '%s'",
            len(candidates),
            settings.max_radius_km,
            commodity,
        )

        # ── 4+5+6. Distance, transport, net return per candidate ──────────────
        perishability = get_perishability(commodity, _PERISHABILITY_MAP)
        freq_rate = settings.default_freight_rate_per_quintal_km

        enriched: list[dict] = []
        for c in candidates:
            gross = calculate_gross_revenue(c["latest"].modal_price, quantity_quintals)
            transport = calculate_transport_cost(c["distance_km"], quantity_quintals, freq_rate)
            net = calculate_net_return(gross, transport)

            # ── 8+9. Trend ────────────────────────────────────────────────────
            history_7d = self._data.get_price_history(
                commodity, c["mandi"].market, days=7, as_of=as_of
            )
            history_30d = self._data.get_price_history(
                commodity, c["mandi"].market, days=30, as_of=as_of
            )
            trend_7d = calculate_trend(history_7d)
            trend_30d = calculate_trend(history_30d)

            enriched.append({
                **c,
                "gross": gross,
                "transport": transport,
                "net": net,
                "trend_7d": trend_7d,
                "trend_30d": trend_30d,
            })

        # ── 7. Rank: net_return DESC, distance_km ASC tiebreak ────────────────
        enriched.sort(key=lambda x: (-x["net"], x["distance_km"]))
        enriched = enriched[:max_markets]

        best = enriched[0]

        # ── 10. Recommendation rules (applied to best mandi's 7d trend) ───────
        rec_result = apply_recommendation_rules(
            best["trend_7d"],
            perishability,
            wait_threshold_pct=settings.trend_wait_threshold,
            sell_threshold_pct=settings.trend_sell_threshold,
        )

        # ── 12. Confidence (from best mandi's data age) ───────────────────────
        confidence_result = calculate_confidence(
            best["data_age_days"],
            high_threshold_days=settings.confidence_high_days,
            medium_threshold_days=settings.confidence_medium_days,
        )

        # ── 11. Explanation ───────────────────────────────────────────────────
        best_summary = MarketSummary(
            market=best["mandi"].market,
            district=best["mandi"].district,
            distance_km=best["distance_km"],
            modal_price=best["latest"].modal_price,
            gross_revenue=best["gross"],
            transport_cost=best["transport"],
            net_return=best["net"],
            quantity_quintals=quantity_quintals,
            commodity=commodity,
        )
        explanation = generate_explanation(
            best_summary,
            rec_result,
            best["trend_7d"],
            best["trend_30d"],
            confidence_result,
            total_mandis_evaluated=len(enriched),
        )

        logger.info(
            "Recommendation generated: Best Mandi='%s' (%s, %.1f km) | Modal Price=₹%.0f | Net Return=₹%.2f | Action=%s | Confidence=%s",
            best["mandi"].market,
            best["mandi"].district,
            best["distance_km"],
            best["latest"].modal_price,
            best["net"],
            rec_result.action,
            confidence_result.level,
        )

        # ── Build response ────────────────────────────────────────────────────
        market_results = [
            MarketResult(
                market_id=c["mandi"].market_id,
                market_name=c["mandi"].market,
                district=c["mandi"].district,
                state=c["mandi"].state,
                distance_km=c["distance_km"],
                modal_price_per_quintal=c["latest"].modal_price,
                quantity_quintals=quantity_quintals,
                gross_revenue=c["gross"],
                transport_cost=c["transport"],
                net_return=c["net"],
                trend_7d_percent=c["trend_7d"].percentage,
                trend_7d_direction=c["trend_7d"].direction,
                trend_30d_percent=c["trend_30d"].percentage,
                trend_30d_direction=c["trend_30d"].direction,
                perishability=perishability,
                data_date=c["latest"].date.isoformat(),
                data_age_days=c["data_age_days"],
            )
            for c in enriched
        ]

        return RecommendationResponseData(
            query=QueryEcho(
                commodity=commodity,
                quantity_kg=quantity_kg,
                quantity_quintals=quantity_quintals,
                location=LocationIn(
                    latitude=farmer_lat,
                    longitude=farmer_lon,
                ),
            ),
            recommendation=RecommendationSummary(
                action=rec_result.action,
                reason_code=rec_result.reason_code,
                market_id=best["mandi"].market_id,
                market_name=best["mandi"].market,
                net_return=best["net"],
            ),
            markets=market_results,
            confidence=ConfidenceOut(
                level=confidence_result.level,
                reason=confidence_result.reason,
                data_age_days=confidence_result.data_age_days,
            ),
            explanation=explanation,
            freight_rate_assumption=freq_rate,
            freight_rate_note=_FREIGHT_NOTE,
        )
