"""
app/domain/perishability/rules.py

Perishability classification loader.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

_DEFAULT_RULES: dict[str, str] = {
    "Tomato": "PERISHABLE",
    "Onion": "SEMI_DURABLE",
    "Wheat": "DURABLE",
    "Rice": "DURABLE",
    "Potato": "SEMI_DURABLE",
}


def load_perishability_map(rules_path: Path | None = None) -> dict[str, str]:
    """
    Return a mapping of commodity → perishability category.

    If rules_path is provided and the file exists, load from JSON.
    Otherwise fall back to the built-in defaults.
    """
    if rules_path and rules_path.exists():
        try:
            data = json.loads(rules_path.read_text(encoding="utf-8"))
            result: dict[str, str] = {}
            for name, cfg in data.get("commodities", {}).items():
                result[name] = cfg.get("perishability", "SEMI_DURABLE")
            logger.info("Loaded perishability rules from %s", rules_path)
            return result
        except Exception as exc:
            logger.warning("Failed to load perishability rules from %s: %s", rules_path, exc)

    logger.info("Using built-in perishability defaults")
    return dict(_DEFAULT_RULES)


def get_perishability(commodity: str, rules: dict[str, str]) -> str:
    """Return the perishability category for a commodity, defaulting to SEMI_DURABLE."""
    return rules.get(commodity, "SEMI_DURABLE")
