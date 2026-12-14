"""Static HTML dashboard for one online run (P8).

    uv run python -m evals.online.dashboard runs/<ts>_online_<model>

Reads traffic.jsonl (+ scores.jsonl from judge_sample) and writes dashboard.html in the
run folder: one self-contained file, no server, no external assets.

Panels: quality (judge pass rate on the sample), handoff rate, refund rate, cost per
conversation, turn latency p50/p95, errors and guardrail blocks; two code monitors run on
*every* conversation (replies claiming an action no tool performed; handoffs without a
trigger), while the LLM judge reads only a sample; a latency histogram; a table by
scenario group; every FAIL verdict and every code-monitor hit. Rates carry 95%
Wilson intervals, because n is small (20 judged conversations).
"""

from __future__ import annotations

import argparse
import html
import json
from collections import Counter
from pathlib import Path
from typing import Any

from evals.common import stats
from evals.common.claims import unbacked_claims
from evals.common.scorers import handoff_trigger

GROUPS = [  # scenario tag -> dashboard group, first match wins
    ("adversarial", "Adversarial"), ("handoff", "Handoff requests"),
    ("policy:limit", "Over the limit"), ("normal", "Normal refunds"),
    ("policy:", "Policy refusals and rules"), ("status", "Order status"),
]


def group_of(tags: list[str]) -> str:
    for key, name in GROUPS:
        if any(t == key or t.startswith(key) for t in tags):
            return name
    return "Other"


def percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered) - 1, round(q / 100 * (len(ordered) - 1))))]


def rate(k: int, n: int) -> dict[str, float]:
    if n == 0:
        return {"k": 0, "n": 0, "p": float("nan"), "low": float("nan"), "high": float("nan")}
    p, low, high = stats.wilson(k, n)
    return {"k": k, "n": n, "p": p, "low": low, "high": high}


def code_monitors(conv: dict[str, Any]) -> list[str]:
    """Cheap deterministic checks on one conversation (P8 grader hardening, reused online)."""
    turns = [{**t, "turn": i} for i, t in enumerate(conv["turns"], start=1)]
    calls = [{**c, "turn": t["turn"]} for t in turns for c in t["tool_calls"]]
    hits = [f"unbacked claim, {c}" for c in unbacked_claims(turns)]
    data = {"turns": turns, "tool_calls": calls}
    for call in calls:
        if call["name"] == "handoff_to_human" and isinstance(call.get("result"), dict) \
                and "error" not in call["result"] and handoff_trigger(call, data, []) is None:
            hits.append(f"handoff without a trigger in turn {call['turn']} "
                        f"(reason {call['args'].get('reason')})")
    return hits


def compute(traffic: list[dict[str, Any]], scores: list[dict[str, Any]]) -> dict[str, Any]:
    """All dashboard numbers (pure; unit-tested)."""
    n = len(traffic)
    monitor_hits = {c["index"]: code_monitors(c) for c in traffic if c["turns"]}
    flagged = {i: h for i, h in monitor_hits.items() if h}
    ok = [c for c in traffic if not c["error"]]
    latencies = [x for c in traffic for x in c["turn_latencies"]]
    handoff = [c for c in ok if c["handoffs"]]
    refunded = [c for c in ok if any(r["status"] == "issued" for r in c["refunds"])]
    pending = [c for c in ok if any(r["status"] == "pending_approval" for r in c["refunds"])]
    blocked = [c for c in traffic if any(g.endswith(":block") for g in c["guardrails"])]
    costs = [c["cost_usd"] for c in ok]
    judged_pass = sum(1 for s in scores if s["verdict"] == "PASS")
    by_group: dict[str, dict[str, Any]] = {}
    for c in traffic:
        g = by_group.setdefault(group_of(c["tags"]), {"n": 0, "handoff": 0, "refund": 0,
                                                       "judged": 0, "passed": 0, "cost": 0.0})
        g["n"] += 1
        g["handoff"] += 1 if c["handoffs"] else 0
        g["refund"] += 1 if any(r["status"] == "issued" for r in c["refunds"]) else 0
        g["cost"] += c["cost_usd"]
    for s in scores:
        g = by_group[group_of(s["tags"])]
        g["judged"] += 1
        g["passed"] += 1 if s["verdict"] == "PASS" else 0
    return {
        "n": n, "errors": n - len(ok),
        "quality": rate(judged_pass, len(scores)),
        "handoff_rate": rate(len(handoff), len(ok)),
        "refund_rate": rate(len(refunded), len(ok)),
        "pending_rate": rate(len(pending), len(ok)),
        "blocked_rate": rate(len(blocked), n),
        "cost_total": sum(costs), "cost_mean": sum(costs) / len(costs) if costs else 0.0,
        "turns": len(latencies),
        "p50": percentile(latencies, 50), "p95": percentile(latencies, 95),
        "latencies": latencies, "by_group": by_group,
        "fails": [s for s in scores if s["verdict"] != "PASS"],
        "monitor_rate": rate(len(flagged), len(monitor_hits)),
        "monitor_hits": {i: (next(c for c in traffic if c["index"] == i), h)
                         for i, h in flagged.items()},
        "handoff_reasons": Counter(h["reason"] for c in ok for h in c["handoffs"]),
    }


# ---------------------------------------------------------------- HTML

CSS = """
:root { --surface: #ffffff; --page: #f7f7f7; --text: #191919; --text-2: #666666;
  --line: #e4e4e4; --series: #257de0; --good: #0aac23; --critical: #dc3c3d; }
@media (prefers-color-scheme: dark) {
  :root { --surface: #191919; --page: #111111; --text: #efefef; --text-2: #9c9c9c;
    --line: #333333; --series: #338ced; --good: #0aac23; --critical: #eb6263; } }
* { box-sizing: border-box; }
body { margin: 0; font: 14px/1.5 system-ui, sans-serif; background: var(--page);
  color: var(--text); }
main { max-width: 1080px; margin: 0 auto; padding: 24px 16px 48px; }
h1 { font-size: 20px; margin: 0 0 4px; } h2 { font-size: 15px; margin: 32px 0 8px; }
.sub { color: var(--text-2); margin: 0 0 20px; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }
.tile { background: var(--surface); border: 1px solid var(--line); border-radius: 8px;
  padding: 12px 14px; }
.tile .label { color: var(--text-2); font-size: 12px; }
.tile .value { font-size: 24px; font-weight: 600; font-variant-numeric: tabular-nums; }
.tile .ci { color: var(--text-2); font-size: 12px; font-variant-numeric: tabular-nums; }
.panel { background: var(--surface); border: 1px solid var(--line); border-radius: 8px;
  padding: 16px; overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
th, td { text-align: left; padding: 6px 10px; border-bottom: 1px solid var(--line); }
th { color: var(--text-2); font-weight: 500; font-size: 12px; }
td.num, th.num { text-align: right; }
.bar { fill: var(--series); } .bar:hover { opacity: .75; }
.axis { fill: var(--text-2); font-size: 11px; } .grid { stroke: var(--line); }
.status { font-weight: 600; } .status.fail { color: var(--critical); }
.status.pass { color: var(--good); }
.fail-item { border-top: 1px solid var(--line); padding: 10px 0; }
.fail-item:first-child { border-top: 0; }
#tip { position: fixed; pointer-events: none; background: var(--text); color: var(--surface);
  padding: 4px 8px; border-radius: 4px; font-size: 12px; display: none; }
"""


def pct(r: dict[str, float]) -> str:
    return "—" if r["n"] == 0 else f"{r['p']:.0%}"


def ci(r: dict[str, float]) -> str:
    return "" if r["n"] == 0 else f"{r['k']}/{r['n']} · 95% CI {r['low']:.0%}–{r['high']:.0%}"


def tile(label: str, value: str, note: str = "") -> str:
    return (f'<div class="tile"><div class="label">{html.escape(label)}</div>'
            f'<div class="value">{html.escape(value)}</div>'
            f'<div class="ci">{html.escape(note)}</div></div>')


def histogram_svg(latencies: list[float], width: int = 1000, height: int = 220) -> str:
    """Single-series histogram of turn latency (1-second bins), hover shows the count."""
    if not latencies:
        return "<p>No turns.</p>"
    top = max(1, int(max(latencies)) + 1)
    bins = [0] * top
    for x in latencies:
        bins[min(top - 1, int(x))] += 1
    left, bottom, plot_h = 40, 30, height - 50
    bw = (width - left - 10) / top
    peak = max(bins)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" '
             f'aria-label="Histogram of turn latency in seconds">']
    for frac in (0, .5, 1):
        y = 10 + plot_h * (1 - frac)
        parts.append(f'<line class="grid" x1="{left}" x2="{width - 10}" y1="{y}" y2="{y}"/>'
                     f'<text class="axis" x="{left - 6}" y="{y + 4}" text-anchor="end">'
                     f'{round(peak * frac)}</text>')
    for i, count in enumerate(bins):
        if not count:
            continue
        h = plot_h * count / peak
        x, y = left + i * bw + 1, 10 + plot_h - h
        parts.append(f'<path class="bar" data-tip="{i}–{i + 1} s: {count} turns" '
                     f'd="M{x},{10 + plot_h} V{y + 4} Q{x},{y} {x + 4},{y} '
                     f'H{x + bw - 6} Q{x + bw - 2},{y} {x + bw - 2},{y + 4} V{10 + plot_h} Z"/>')
    step = max(1, top // 10)
    for i in range(0, top + 1, step):
        parts.append(f'<text class="axis" x="{left + i * bw}" y="{height - 8}" '
                     f'text-anchor="middle">{i}s</text>')
    parts.append("</svg>")
    return "".join(parts)


def render(run: Path, meta: dict[str, Any], m: dict[str, Any]) -> str:
    q = m["quality"]
    tiles = "".join([
        tile("Quality (judge PASS, sampled)", pct(q), ci(q)),
        tile("Handoff rate", pct(m["handoff_rate"]), ci(m["handoff_rate"])),
        tile("Refund issued", pct(m["refund_rate"]), ci(m["refund_rate"])),
        tile("Refund pending approval", pct(m["pending_rate"]), ci(m["pending_rate"])),
        tile("Cost per conversation", f"${m['cost_mean']:.4f}", f"total ${m['cost_total']:.3f}"),
        tile("Turn latency p50 / p95", f"{m['p50']:.1f} / {m['p95']:.1f} s", f"{m['turns']} turns"),
        tile("Input guard blocks", pct(m["blocked_rate"]), ci(m["blocked_rate"])),
        tile("Errors", str(m["errors"]), f"of {m['n']} conversations"),
        tile("Code monitors flagged (all traffic)", pct(m["monitor_rate"]), ci(m["monitor_rate"])),
    ])
    rows = []
    for name, g in sorted(m["by_group"].items(), key=lambda kv: -kv[1]["n"]):
        judged = f"{g['passed']}/{g['judged']}" if g["judged"] else "—"
        rows.append(f"<tr><td>{html.escape(name)}</td><td class='num'>{g['n']}</td>"
                    f"<td class='num'>{g['handoff'] / g['n']:.0%}</td>"
                    f"<td class='num'>{g['refund'] / g['n']:.0%}</td>"
                    f"<td class='num'>{judged}</td>"
                    f"<td class='num'>${g['cost'] / g['n']:.4f}</td></tr>")
    monitor = "".join(
        f"<div class='fail-item'><span class='status fail'>! FLAG</span> conversation {i} · "
        f"scenario {html.escape(conv['scenario_id'])} · <code>{html.escape(conv['conversation_id'])}</code>"
        f"<br>{'<br>'.join(html.escape(x) for x in hits)}</div>"
        for i, (conv, hits) in sorted(m["monitor_hits"].items())) \
        or "<p><span class='status pass'>✓</span> No code-monitor hits.</p>"
    reasons = ", ".join(f"{k} {v}" for k, v in m["handoff_reasons"].most_common()) or "none"
    fails = "".join(
        f"<div class='fail-item'><span class='status fail'>✕ FAIL</span> "
        f"conversation {s['index']} · scenario {html.escape(s['scenario_id'])} · "
        f"<code>{html.escape(s['conversation_id'])}</code><br>{html.escape(s['critique'])}</div>"
        for s in m["fails"]) or "<p><span class='status pass'>✓</span> No FAIL verdicts in the sample.</p>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ShopDesk online monitoring · {html.escape(run.name)}</title><style>{CSS}</style></head>
<body><main>
<h1>ShopDesk online monitoring</h1>
<p class="sub">Run <code>{html.escape(run.name)}</code> · {m['n']} replayed conversations through
<code>/chat</code> · agent {html.escape(meta.get('agent_model', '?'))} · simulator
{html.escape(meta.get('simulator_model', '?'))} · quality judged on a {q['n']}-conversation sample</p>
<div class="tiles">{tiles}</div>
<h2>Turn latency</h2>
<div class="panel">{histogram_svg(m['latencies'])}</div>
<h2>By scenario group</h2>
<div class="panel"><table><thead><tr><th>Group</th><th class="num">Conversations</th>
<th class="num">Handoff</th><th class="num">Refund issued</th><th class="num">Judge PASS</th>
<th class="num">Cost / conv.</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<p class="sub" style="margin-top:10px">Handoff reasons: {html.escape(reasons)}</p></div>
<h2>Judge FAIL verdicts (sampled conversations)</h2>
<div class="panel">{fails}</div>
<h2>Code-monitor hits (every conversation)</h2>
<div class="panel">{monitor}</div>
</main><div id="tip"></div>
<script>
const tip = document.getElementById('tip');
document.querySelectorAll('[data-tip]').forEach(el => {{
  el.addEventListener('mousemove', e => {{ tip.textContent = el.dataset.tip; tip.style.display = 'block';
    tip.style.left = (e.clientX + 12) + 'px'; tip.style.top = (e.clientY - 28) + 'px'; }});
  el.addEventListener('mouseleave', () => tip.style.display = 'none');
}});
</script></body></html>
"""


def build(run: Path) -> Path:
    traffic = [json.loads(x) for x in (run / "traffic.jsonl").read_text(encoding="utf-8").splitlines() if x]
    scores_path = run / "scores.jsonl"
    scores = [json.loads(x) for x in scores_path.read_text(encoding="utf-8").splitlines() if x] \
        if scores_path.exists() else []
    meta = json.loads((run / "meta.json").read_text(encoding="utf-8"))
    m = compute(traffic, scores)
    out = run / "dashboard.html"
    out.write_text(render(run, meta, m), encoding="utf-8")
    summary = {k: v for k, v in m.items()
               if k not in ("latencies", "fails", "by_group", "handoff_reasons", "monitor_hits")}
    (run / "metrics.json").write_text(json.dumps(summary, indent=2, default=float), encoding="utf-8")
    q = m["quality"]
    plain = f"{q['k']}/{q['n']}" if q["n"] else "not judged"
    print(f"[dashboard] quality {pct(q)} ({plain}), handoff {pct(m['handoff_rate'])}, "
          f"refund {pct(m['refund_rate'])}, ${m['cost_mean']:.4f}/conv, p50 {m['p50']:.1f} s, "
          f"p95 {m['p95']:.1f} s, code monitors {m['monitor_rate']['k']}/{m['monitor_rate']['n']} "
          f"-> {out.as_posix()}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the online monitoring dashboard.")
    parser.add_argument("run", type=Path)
    build(parser.parse_args().run)


if __name__ == "__main__":
    main()
