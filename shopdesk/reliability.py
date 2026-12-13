"""Reliability (P5): retries, fallback model, timeouts and conversation budgets.

Retries happen per *model request*, never per agent run. A model request has no side
effects, so repeating it is safe. Repeating a whole agent run could repeat tool calls
(writes), which is why refunds also carry an idempotency key.

Only transient errors are retried: rate limits, server errors, overloaded or unavailable
models, connection errors and timeouts. Quota exhausted, authentication and rejected
requests fail at once: waiting does not fix them. After the retries run out, the request
goes to the fallback model (by default the cheap local model).
"""

from __future__ import annotations

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic_ai.exceptions import (
    ModelConnectionError,
    ModelRateLimitError,
    ModelServerError,
    ModelUnavailableError,
)
from pydantic_ai.models import Model
from pydantic_ai.models.fallback import FallbackModel
from pydantic_ai.models.wrapper import WrapperModel

from shopdesk.settings import Settings

log = logging.getLogger(__name__)

TRANSIENT_ERRORS: tuple[type[Exception], ...] = (
    ModelRateLimitError,      # 429 rate limit (not insufficient_quota)
    ModelServerError,         # 5xx
    ModelUnavailableError,    # 503 / overloaded
    ModelConnectionError,     # network errors, including ModelTimeoutError
)


def is_transient(exc: BaseException) -> bool:
    """True for errors that may succeed if the same request is sent again later."""
    return isinstance(exc, TRANSIENT_ERRORS)


def backoff_delay(attempt: int, base_s: float, cap_s: float, rng: random.Random) -> float:
    """Exponential backoff with full jitter: a random wait in [0, min(cap, base * 2^attempt)].

    Jitter spreads retries from many clients over time, so they do not all hit a
    rate-limited provider again at the same moment.
    """
    return rng.uniform(0.0, min(cap_s, base_s * (2 ** attempt)))


class RetryingModel(WrapperModel):
    """Wraps a model; retries transient errors with backoff and jitter."""

    def __init__(self, wrapped: Model | str, *, max_retries: int = 3, base_s: float = 0.5,
                 cap_s: float = 8.0, rng: random.Random | None = None,
                 sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> None:
        super().__init__(wrapped)
        self.max_retries = max_retries
        self.base_s = base_s
        self.cap_s = cap_s
        self.rng = rng or random.Random()
        self.sleep = sleep
        self.retries_done = 0  # for tests and logs

    async def request(self, *args: Any, **kwargs: Any) -> Any:
        attempt = 0
        while True:
            try:
                return await self.wrapped.request(*args, **kwargs)
            except Exception as exc:
                if not is_transient(exc) or attempt >= self.max_retries:
                    raise
                delay = backoff_delay(attempt, self.base_s, self.cap_s, self.rng)
                hint = getattr(exc, "retry_after", None)  # provider's "wait this long"
                if hint:
                    delay = min(max(delay, float(hint)), self.cap_s)
                log.warning("model %s: %s, retry %d in %.2fs", self.model_name,
                            type(exc).__name__, attempt + 1, delay)
                attempt += 1
                self.retries_done += 1
                await self.sleep(delay)


def _openai_without_sdk_retries(name: str, timeout_s: float) -> Model:
    """An OpenAI model whose SDK does not retry on its own (max_retries=0), so the retry
    policy above is the only one and is applied once, not twice."""
    from openai import AsyncOpenAI
    from pydantic_ai.models.openai import OpenAIResponsesModel
    from pydantic_ai.providers.openai import OpenAIProvider

    client = AsyncOpenAI(max_retries=0, timeout=timeout_s)
    return OpenAIResponsesModel(name, provider=OpenAIProvider(openai_client=client))


def _base_model(name: str, settings: Settings) -> Model | str:
    if name.startswith("openai:"):
        return _openai_without_sdk_retries(name.split(":", 1)[1], settings.model_timeout_s)
    return name  # other providers: their own defaults


_cache: dict[tuple[str, str, int], Model] = {}


def build_model(name: str, settings: Settings) -> Model:
    """The model the agent uses: primary with retries, then the fallback with retries.

    Cached per (primary, fallback, retries), so HTTP clients are reused across requests.
    """
    fallback = settings.cheap_model if settings.fallback_model is None else settings.fallback_model
    if fallback.lower() == "none" or fallback == name:
        fallback = ""
    key = (name, fallback, settings.model_max_retries)
    if key in _cache:
        return _cache[key]
    primary = RetryingModel(_base_model(name, settings), max_retries=settings.model_max_retries)
    model: Model = primary
    if fallback:
        try:
            backup = RetryingModel(_base_model(fallback, settings),
                                   max_retries=settings.model_max_retries)
            model = FallbackModel(primary, backup)
        except Exception as exc:  # noqa: BLE001 - e.g. no Ollama configured: run without fallback
            log.warning("fallback model %s unavailable (%s); continuing without it",
                        fallback, type(exc).__name__)
    _cache[key] = model
    return model


# ---------------------------------------------------------------- budgets


def budget_exceeded(totals: dict[str, float], settings: Settings) -> str | None:
    """Name of the first per-conversation budget already used up, or None."""
    if totals.get("tool_calls", 0) >= settings.max_conversation_tool_calls:
        return "tool_calls"
    if totals.get("input_tokens", 0) + totals.get("output_tokens", 0) >= \
            settings.max_conversation_tokens:
        return "tokens"
    if totals.get("cost_usd", 0.0) >= settings.max_conversation_cost_usd:
        return "cost"
    return None
