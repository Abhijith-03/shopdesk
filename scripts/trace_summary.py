"""Print the latest trace(s) from logs/traces/spans.jsonl as a short indented tree.

    uv run python scripts/trace_summary.py            # last trace
    uv run python scripts/trace_summary.py --last 3   # last 3 traces

One line per span: name, latency, tokens and cost where present. Content (messages, tool
arguments) is not printed; open the JSONL file for that.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from shopdesk.settings import get_settings


def load_spans(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def describe(span: dict) -> str:
    a = span["attributes"]
    parts = [span["name"], f"{a.get('shopdesk.latency_ms', '?')} ms"]
    tin = a.get("gen_ai.usage.input_tokens", a.get("shopdesk.input_tokens"))
    tout = a.get("gen_ai.usage.output_tokens", a.get("shopdesk.output_tokens"))
    if tin is not None:
        parts.append(f"{tin}+{tout} tok")
    cost = a.get("gen_ai.usage.cost", a.get("shopdesk.cost_usd"))
    if isinstance(cost, (int, float)) and cost >= 0:
        parts.append(f"${cost:.5f}")
    if span["name"] == "shopdesk.turn":
        parts.append(f"prompt={a.get('shopdesk.prompt_version')} model={a.get('shopdesk.model')}")
    return " · ".join(parts)


def print_tree(spans: list[dict]) -> None:
    children: dict[str | None, list[dict]] = defaultdict(list)
    ids = {s["span_id"] for s in spans}
    for s in sorted(spans, key=lambda s: s["start_ns"] or 0):
        children[s["parent_id"] if s["parent_id"] in ids else None].append(s)

    def walk(parent: str | None, depth: int) -> None:
        for s in children[parent]:
            print("  " * depth + describe(s))
            walk(s["span_id"], depth + 1)

    walk(None, 0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarise recent traces.")
    parser.add_argument("--last", type=int, default=1, help="number of traces to show")
    args = parser.parse_args()
    path = get_settings().trace_dir / "spans.jsonl"
    if not path.exists():
        raise SystemExit(f"no traces at {path}; run with SHOPDESK_TRACING=jsonl")
    spans = load_spans(path)
    by_trace: dict[str, list[dict]] = defaultdict(list)
    for s in spans:
        by_trace[s["trace_id"]].append(s)
    order = sorted(by_trace, key=lambda t: min(s["start_ns"] or 0 for s in by_trace[t]))
    for trace_id in order[-args.last:]:
        print(f"trace {trace_id[:12]} ({len(by_trace[trace_id])} spans)")
        print_tree(by_trace[trace_id])


if __name__ == "__main__":
    main()
