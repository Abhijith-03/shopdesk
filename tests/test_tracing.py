"""Tracing: span tree, attributes on every span, masking, cost on model-call spans."""

from __future__ import annotations

import json

import pytest
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.trace import SpanContext, TraceFlags

from shopdesk import tracing
from shopdesk.agent.agent import ChatSession
from shopdesk.masking import mask_text, mask_value
from tests.conftest import email_for
from tests.test_agent import call, say, scripted

# ================================================================ masking


@pytest.mark.parametrize("raw, masked", [
    ("rahul.sharma@example.com", "r****@example.com"),
    ("call +91 98765 43210", "call +91 ******3210"),
    ("call 9876543210 now", "call +91 ******3210 now"),
    ("+91-9876543210", "+91 ******3210"),
])
def test_mask_text(raw, masked):
    assert mask_text(raw) == masked


@pytest.mark.parametrize("text", ["order A9001", "Rs 12,500", "id 1234567890", "2026-12-12"])
def test_mask_text_leaves_non_personal_numbers(text):
    assert mask_text(text) == text


def test_mask_value_handles_sequences_and_non_strings():
    assert mask_value(["a.b@example.com", 3]) == ["a****@example.com", 3]
    assert mask_value(42) == 42


# ================================================================ enrichment


def _span(name: str, attributes: dict) -> ReadableSpan:
    ctx = SpanContext(trace_id=1, span_id=2, is_remote=False, trace_flags=TraceFlags(1))
    return ReadableSpan(name=name, context=ctx, attributes=attributes,
                        start_time=1_000_000_000, end_time=1_250_000_000)


def test_chat_span_gets_cost_latency_and_type():
    attrs = tracing._enrich(_span("chat gpt-4.1-mini", {
        "gen_ai.request.model": "gpt-4.1-mini",
        "gen_ai.usage.input_tokens": 1_000_000, "gen_ai.usage.output_tokens": 0}))
    assert attrs["gen_ai.usage.cost"] == pytest.approx(0.40)
    assert attrs["shopdesk.latency_ms"] == 250.0
    assert attrs["langfuse.observation.type"] == "generation"


def test_unknown_model_gets_no_cost():
    attrs = tracing._enrich(_span("chat mystery", {"gen_ai.request.model": "mystery"}))
    assert "gen_ai.usage.cost" not in attrs


# ================================================================ end to end (JSONL)


@pytest.fixture
def traced_settings(settings, tmp_path):
    s = settings.model_copy(update={"tracing": "jsonl", "trace_dir": tmp_path / "traces"})
    yield s
    tracing._providers.clear()  # do not leak a provider into other tests


def test_scripted_conversation_produces_a_complete_masked_trace(conn, traced_settings):
    email = email_for(conn, "A9001")
    model = scripted([
        call("get_order", order_id="A9001", email=email),
        call("check_return_eligibility", order_id="A9001"),
        say("Eligible. What is the reason?"),
    ])
    ChatSession(conn, traced_settings, model=model, conversation_id="conv-trace").send(
        f"Return A9001 please, my email is {email}")

    path = traced_settings.trace_dir / "spans.jsonl"
    raw = path.read_text(encoding="utf-8")
    spans = [json.loads(line) for line in raw.splitlines()]
    names = [s["name"] for s in spans]

    # The tree: one turn, the agent run, model calls and both tool calls.
    assert names.count("shopdesk.turn") == 1
    assert any(n.startswith("invoke_agent") for n in names)
    assert sum(n.startswith("chat ") for n in names) == 3
    assert "execute_tool get_order" in names and "execute_tool check_return_eligibility" in names
    root = next(s for s in spans if s["name"] == "shopdesk.turn")
    assert all(s["trace_id"] == root["trace_id"] for s in spans)
    assert root["attributes"]["shopdesk.tool_calls"] == ["get_order", "check_return_eligibility"]

    # Every span carries the turn context and a latency.
    for s in spans:
        a = s["attributes"]
        assert a["shopdesk.prompt_version"] and a["shopdesk.model"]
        assert a["shopdesk.conversation_id"] == "conv-trace"
        assert "shopdesk.latency_ms" in a

    # Personal data never reaches the exported file.
    assert email not in raw
    assert "r****@example.com" in raw


def test_tracing_off_by_default_writes_nothing(conn, settings, tmp_path):
    s = settings.model_copy(update={"trace_dir": tmp_path / "traces"})
    ChatSession(conn, s, model=scripted([say("hi")])).send("hello")
    assert not (tmp_path / "traces").exists()
