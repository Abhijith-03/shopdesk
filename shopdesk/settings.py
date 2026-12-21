"""Application settings, read from environment variables and `.env`.

Every variable is prefixed with `SHOPDESK_` (for example `SHOPDESK_MODEL`). Provider keys
such as `OPENAI_API_KEY` keep their usual names; `get_settings()` loads `.env` into the
process environment so the model SDKs can find them.
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """All tunable values in one place. Policy limits live here so tests can vary them."""

    model_config = SettingsConfigDict(
        env_prefix="SHOPDESK_",
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Models (Pydantic AI model strings, "<provider>:<model name>").
    model: str = Field("openai:gpt-4.1-mini", description="Hosted model with strong tool calling")
    cheap_model: str = Field("ollama:qwen2.5:7b", description="Local Ollama model")
    temperature: float | None = Field(0.0, description="None = provider default")

    # Data and time. "Today" is fixed so every run is reproducible.
    db_path: Path = PROJECT_ROOT / "data" / "shopdesk.db"
    reference_date: date = date(2026, 12, 12)

    # Knowledge base (P3).
    kb_dir: Path = PROJECT_ROOT / "docs" / "policy_kb"
    models_dir: Path = PROJECT_ROOT / "data" / "models"
    embedding_model: str = "minishlab/potion-base-8M"  # model2vec static embeddings
    kb_include_superseded: bool = False  # superseded documents are left out of search
    search_top_k: int = 3
    # "rag": search_policy tool; "all_in_prompt": whole KB in the system prompt, no tool.
    agent_variant: str = "rag"
    # Extra documents added to the knowledge base (P4 uses it for distractor documents).
    kb_extra_dir: Path | None = None

    # Tracing (P3): "none", "jsonl" (logs/traces/spans.jsonl) or "langfuse" (OTLP/HTTP).
    tracing: str = "none"
    trace_dir: Path = PROJECT_ROOT / "logs" / "traces"
    langfuse_host: str = "http://localhost:3000"
    langfuse_project_id: str | None = None
    langfuse_secret_key: SecretStr | None = None

    # Agent limits.
    max_tool_calls_per_turn: int = 8
    max_model_requests_per_turn: int = 12

    # Reliability (P5).
    model_timeout_s: float = 30.0          # per model request
    model_max_retries: int = 3             # transient errors only, backoff with jitter
    fallback_model: str | None = None      # None = cheap_model; "none" = no fallback
    tool_timeout_s: float = 10.0
    max_conversation_tool_calls: int = 40  # per-conversation budgets
    max_conversation_tokens: int = 300_000
    max_conversation_cost_usd: float = 0.25
    # Fault injection for P6 (0 = off): delay before each tool, share of tool calls failing.
    fault_tool_delay_s: float = 0.0
    fault_tool_failure_rate: float = 0.0
    # Outage path: after this many tool failures in a row (timeouts, internal errors) the
    # code ends the turn with a fixed reply and a ticket. If the ticket cannot be written to
    # the database, it is appended to the outage queue file instead.
    outage_after_failures: int = 2
    outage_queue_path: Path = PROJECT_ROOT / "data" / "outage_queue.jsonl"

    # Guardrails (P5).
    guard_input: bool = True
    guard_output: bool = True
    guard_llm_model: str | None = None     # optional LLM check for weakly flagged messages
    handoff_summaries: bool = True         # model-written summaries for code-created tickets

    # Policy limits (enforced in tool code).
    refund_auto_limit_inr: int = 5000
    return_window_days: int = 30
    electronics_return_window_days: int = 10
    non_returnable_categories: tuple[str, ...] = ("innerwear", "grocery")
    max_identity_failures: int = 2


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings, loading `.env` into the environment first."""
    # override=True: the project .env wins over stale variables set in the OS environment.
    load_dotenv(ENV_FILE, override=True)
    return Settings()
