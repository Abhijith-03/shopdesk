"""Re-export of shopdesk.pricing, so eval code and the app share one price table."""

from shopdesk.pricing import PRICES_USD_PER_MTOK, cost_usd, model_key

__all__ = ["PRICES_USD_PER_MTOK", "cost_usd", "model_key"]
