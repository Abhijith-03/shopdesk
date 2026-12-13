"""OpenTelemetry tracing for ShopDesk (P3).

Pydantic AI emits the spans (`invoke_agent`, `chat <model>`, `execute_tool <name>`); this
module decides where they go and what they carry:

- `SHOPDESK_TRACING=none` (default): no tracing.
- `SHOPDESK_TRACING=jsonl`: one JSON line per span in logs/traces/spans.jsonl. Used when
  Langfuse is not running (the self-hosted stack needs ~16 GB RAM).
- `SHOPDESK_TRACING=langfuse`: OTLP/HTTP to Langfuse at `<host>/api/public/otel/v1/traces`,
  authenticated with the project's secret key as a Bearer token.

Every span gets the turn's context (conversation id, model, prompt version, agent
variant) through `ContextAttributesProcessor`. Before export, `EnrichMaskExporter`
masks emails and phone numbers in every string attribute, adds latency to every span and
cost to every model-call span.
"""

from __future__ import annotations

import json
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Any

from opentelemetry.context import Context
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import Event, ReadableSpan, Span, SpanProcessor, TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    SimpleSpanProcessor,
    SpanExporter,
    SpanExportResult,
)
from opentelemetry.trace import Tracer

from shopdesk.masking import mask_value
from shopdesk.pricing import cost_usd
from shopdesk.settings import Settings

# Attributes of the current turn, copied onto every span started inside it.
_turn_attributes: ContextVar[dict[str, Any]] = ContextVar("shopdesk_turn_attributes", default={})

OBSERVATION_TYPES = {"chat": "generation", "execute_tool": "tool", "invoke_agent": "agent"}


class ContextAttributesProcessor(SpanProcessor):
    """Copies the current turn's attributes onto every span when it starts."""

    def on_start(self, span: Span, parent_context: Context | None = None) -> None:
        for key, value in _turn_attributes.get().items():
            span.set_attribute(key, value)


def _enrich(span: ReadableSpan) -> dict[str, Any]:
    """Masked attributes plus latency, cost and the Langfuse observation type."""
    attrs = {k: mask_value(v) for k, v in (span.attributes or {}).items()}
    if span.start_time and span.end_time:
        attrs["shopdesk.latency_ms"] = round((span.end_time - span.start_time) / 1e6, 1)
    kind = span.name.split(" ", 1)[0]
    if kind in OBSERVATION_TYPES:
        attrs["langfuse.observation.type"] = OBSERVATION_TYPES[kind]
    if kind == "chat":
        model = str(attrs.get("gen_ai.request.model") or attrs.get("shopdesk.model") or "")
        cost = cost_usd(model, int(attrs.get("gen_ai.usage.input_tokens", 0) or 0),
                        int(attrs.get("gen_ai.usage.output_tokens", 0) or 0))
        if cost is not None:
            attrs["gen_ai.usage.cost"] = round(cost, 8)
    return attrs


class EnrichMaskExporter(SpanExporter):
    """Wraps another exporter: rebuilds each span with masked, enriched attributes."""

    def __init__(self, inner: SpanExporter) -> None:
        self.inner = inner

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        rebuilt = [
            ReadableSpan(
                name=s.name, context=s.context, parent=s.parent, resource=s.resource,
                attributes=_enrich(s),
                events=[Event(e.name, {k: mask_value(v) for k, v in (e.attributes or {}).items()},
                              e.timestamp) for e in s.events],
                links=s.links, kind=s.kind, status=s.status, start_time=s.start_time,
                end_time=s.end_time, instrumentation_scope=s.instrumentation_scope,
            )
            for s in spans
        ]
        return self.inner.export(rebuilt)

    def shutdown(self) -> None:
        self.inner.shutdown()

    def force_flush(self, timeout_millis: int = 30000) -> bool:
        return self.inner.force_flush(timeout_millis)


class JsonlSpanExporter(SpanExporter):
    """Appends one compact JSON object per span to a file (fallback when Langfuse is off)."""

    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def export(self, spans: Sequence[ReadableSpan]) -> SpanExportResult:
        with self.path.open("a", encoding="utf-8") as f:
            for s in spans:
                f.write(json.dumps(span_to_dict(s), ensure_ascii=False, default=str) + "\n")
        return SpanExportResult.SUCCESS

    def shutdown(self) -> None:
        return None


def span_to_dict(s: ReadableSpan) -> dict[str, Any]:
    ctx = s.context
    return {
        "name": s.name,
        "trace_id": f"{ctx.trace_id:032x}" if ctx else None,
        "span_id": f"{ctx.span_id:016x}" if ctx else None,
        "parent_id": f"{s.parent.span_id:016x}" if s.parent else None,
        "start_ns": s.start_time,
        "end_ns": s.end_time,
        "status": s.status.status_code.name if s.status else None,
        "attributes": dict(s.attributes or {}),
    }


def _exporter(settings: Settings) -> tuple[SpanExporter, bool]:
    """The inner exporter for the configured backend, and whether to batch it."""
    if settings.tracing == "jsonl":
        return JsonlSpanExporter(settings.trace_dir / "spans.jsonl"), False
    if settings.tracing == "langfuse":
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

        if settings.langfuse_secret_key is None or not settings.langfuse_project_id:
            raise ValueError("SHOPDESK_TRACING=langfuse needs SHOPDESK_LANGFUSE_SECRET_KEY "
                             "and SHOPDESK_LANGFUSE_PROJECT_ID in .env")
        headers = {
            "Authorization": f"Bearer {settings.langfuse_secret_key.get_secret_value()}",
            "langfuse-project-id": settings.langfuse_project_id,
            "x-langfuse-ingestion-version": "4",
        }
        endpoint = settings.langfuse_host.rstrip("/") + "/api/public/otel/v1/traces"
        return OTLPSpanExporter(endpoint=endpoint, headers=headers), True
    raise ValueError(f"unknown SHOPDESK_TRACING={settings.tracing!r}")


def build_tracer_provider(settings: Settings, exporter: SpanExporter | None = None
                          ) -> TracerProvider | None:
    """A tracer provider for the settings (or for a given exporter, used in tests)."""
    if exporter is None and settings.tracing == "none":
        return None
    batch = False
    if exporter is None:
        exporter, batch = _exporter(settings)
    provider = TracerProvider(resource=Resource.create({"service.name": "shopdesk"}))
    provider.add_span_processor(ContextAttributesProcessor())
    wrapped = EnrichMaskExporter(exporter)
    provider.add_span_processor(BatchSpanProcessor(wrapped) if batch
                                else SimpleSpanProcessor(wrapped))
    return provider


_providers: dict[tuple[str, str, str, str | None], TracerProvider | None] = {}


def get_tracer_provider(settings: Settings) -> TracerProvider | None:
    """One provider per tracing configuration for the whole process."""
    key = (settings.tracing, str(settings.trace_dir), settings.langfuse_host,
           settings.langfuse_project_id)
    if key not in _providers:
        _providers[key] = build_tracer_provider(settings)
    return _providers[key]


@contextmanager
def turn_span(tracer: Tracer | None, attributes: dict[str, Any]) -> Iterator[Any]:
    """Root span for one customer turn; its attributes are copied onto all child spans.

    Yields the span (or None when tracing is off) so the caller can add the turn's
    results (tokens, cost, tools used) once they are known.
    """
    token = _turn_attributes.set(attributes)
    try:
        if tracer is None:
            yield None
            return
        with tracer.start_as_current_span("shopdesk.turn", attributes=attributes) as span:
            yield span
    finally:
        _turn_attributes.reset(token)
