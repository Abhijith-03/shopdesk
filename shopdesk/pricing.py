"""Token prices used to estimate cost in eval reports.

USD per million tokens (input, output), from the providers' public price pages as of
2026-12. Update this table when prices change; unknown models report cost as unknown
rather than guessing. Local Ollama models cost nothing per token.
"""

from __future__ import annotations

PRICES_USD_PER_MTOK: dict[str, tuple[float, float]] = {
    "gpt-4.1": (2.00, 8.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1-nano": (0.10, 0.40),
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
}


def model_key(model: str) -> str:
    """'openai:gpt-4.1-mini' or 'openai/gpt-4.1-mini' -> 'gpt-4.1-mini'."""
    for sep in (":", "/"):
        if sep in model:
            provider, name = model.split(sep, 1)
            if provider in {"openai", "anthropic", "google", "ollama", "groq", "mistral"}:
                return name
    return model


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Estimated cost in USD, 0.0 for local and scripted (lazy:) models, None if unknown."""
    if model.startswith(("ollama:", "ollama/", "lazy:")):
        return 0.0
    price = PRICES_USD_PER_MTOK.get(model_key(model))
    if price is None:
        return None
    return (input_tokens * price[0] + output_tokens * price[1]) / 1_000_000
