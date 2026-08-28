"""
app/core/config.py

Centralized configuration via Pydantic BaseSettings.
ALL environment variable reads go through this module.
No other module may call os.environ or os.getenv directly.
"""
from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Application ---
    app_env: str = "development"
    app_name: str = "Amulya — Farm Market Intelligence"
    app_version: str = "0.1.0"
    debug: bool = False

    # --- CORS ---
    cors_origins: str = "http://localhost:5173"

    # --- Data paths ---
    data_dir: Path = Path(__file__).resolve().parents[3] / "data"

    @property
    def market_prices_csv(self) -> Path:
        return self.data_dir / "normalized" / "market_prices.csv"

    @property
    def markets_csv(self) -> Path:
        return self.data_dir / "normalized" / "markets.csv"

    @property
    def commodity_rules_json(self) -> Path:
        return self.data_dir / "demo" / "commodity_rules.json"

    # --- Transport ---
    default_freight_rate_per_quintal_km: float = 2.0  # INR / quintal / km (demo assumption)

    # --- External APIs ---
    data_gov_api_key: str = ""
    data_gov_resource_id: str = ""
    sarvam_api_key: str = ""

    # --- Mandi discovery ---
    max_markets: int = 5
    max_radius_km: float = 300.0

    # --- Confidence thresholds (data freshness) ---
    confidence_high_days: int = 1   # data ≤ 1 day old → HIGH
    confidence_medium_days: int = 3  # data ≤ 3 days old → MEDIUM

    # --- Recommendation thresholds ---
    trend_wait_threshold: float = 3.0   # 7d trend > +3% → WAIT signal
    trend_sell_threshold: float = -3.0  # 7d trend < -3% → SELL_NOW signal


settings = Settings()
