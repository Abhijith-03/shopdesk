"""Readable output for every eval run (CLAUDE.md section 7).

For one Inspect log this writes `runs/<run_id>/`:
  summary.md, results.csv, failures.md, transcripts/<sample>_e<epoch>.md, config.json,
  metrics.json (machine-readable, used to compare with the next run)
and appends a row to `runs/index.csv`.

It runs automatically at the end of every task through an Inspect hook (`ExportHook`),
which is registered when a suite imports this module. To re-export an old log by hand:

    uv run python -m evals.common.export logs/<file>.eval
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from inspect_ai.hooks import Hooks, TaskEnd, hooks
from inspect_ai.log import EvalLog, EvalSample, read_eval_log

from evals.common import stats
from evals.common.pricing import cost_usd
from evals.common.scorers import trajectory_str
from evals.common.solvers import STORE_KEY
from shopdesk.agent.prompts import POLICY_VERSION, PROMPT_VERSION
from shopdesk.db.seed import RANDOM_SEED
from shopdesk.settings import PROJECT_ROOT, get_settings

RUNS_DIR = PROJECT_ROOT / "runs"
INDEX_COLUMNS = ["run_id", "created", "suite", "model", "prompt_version", "commit", "samples",
                 "epochs", "pass_rate", "pass_rate_low", "pass_rate_high", "pass_hat_k",
                 "cost_usd", "status", "log"]


# ================================================================ data model


@dataclass
class Row:
    """One sample in one epoch, flattened from the Inspect log."""

    sample_id: str
    epoch: int
    tags: list[str]
    scores: dict[str, tuple[bool, str, str]]  # scorer -> (passed, explanation, answer)
    data: dict[str, Any]
    metadata: dict[str, Any]
    input: str
    error: str | None
    numbers: dict[str, float] = field(default_factory=dict)  # numeric metrics, e.g. recall@3
    passed: bool = field(init=False)

    def __post_init__(self) -> None:
        self.passed = self.error is None and bool(self.scores) and \
            all(ok for ok, _, _ in self.scores.values())

    @property
    def transcript_name(self) -> str:
        return f"{safe_name(self.sample_id)}_e{self.epoch}.md"


def safe_name(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._\-]+", "-", text).strip("-")


def _rows(log: EvalLog) -> list[Row]:
    rows = []
    for s in log.samples or []:
        rows.append(_row(s))
    return sorted(rows, key=lambda r: (r.sample_id, r.epoch))


def _row(s: EvalSample) -> Row:
    scores = {
        name: (sc.value == "C", sc.explanation or "(no explanation)", str(sc.answer or ""))
        for name, sc in (s.scores or {}).items()
    }
    data = (s.store or {}).get(STORE_KEY) or {}
    error = s.error.message.splitlines()[0][:300] if s.error else None
    # Scorers may report numeric metrics in Score.metadata["metrics"] (e.g. recall@3, MRR).
    numbers = {k: float(v) for sc in (s.scores or {}).values()
               for k, v in ((sc.metadata or {}).get("metrics") or {}).items()}
    return Row(sample_id=str(s.id), epoch=int(s.epoch), tags=list(s.metadata.get("tags", [])),
               scores=scores, data=data, metadata=dict(s.metadata or {}),
               input=s.input if isinstance(s.input, str) else str(s.input), error=error,
               numbers=numbers)


# ================================================================ metrics


def _per_sample(rows: list[Row], key: str | None) -> dict[str, list[bool]]:
    """sample id -> list of pass/fail per epoch, for one scorer (or overall if key is None)."""
    out: dict[str, list[bool]] = defaultdict(list)
    for r in rows:
        ok = r.passed if key is None else (r.scores.get(key, (False,))[0] and r.error is None)
        out[r.sample_id].append(ok)
    return out


def rate_ci(per_sample: dict[str, list[bool]]) -> tuple[float, float, float]:
    """Pass rate with a 95% CI: Wilson for one epoch, cluster bootstrap for several."""
    if not per_sample:
        return (math.nan, math.nan, math.nan)
    if all(len(v) == 1 for v in per_sample.values()):
        return stats.wilson(sum(v[0] for v in per_sample.values()), len(per_sample))
    return stats.cluster_bootstrap([sum(v) / len(v) for v in per_sample.values()])


def pass_k_table(rows: list[Row], epochs: int) -> dict[str, tuple[float, float, float]]:
    """pass@k and pass^k for k = 1..epochs, averaged over samples, with bootstrap CIs."""
    per = _per_sample(rows, None)
    table: dict[str, tuple[float, float, float]] = {}
    for k in range(1, epochs + 1):
        usable = [v for v in per.values() if len(v) >= k]
        table[f"pass@{k}"] = stats.cluster_bootstrap(
            [stats.pass_at_k(len(v), sum(v), k) for v in usable])
        table[f"pass^{k}"] = stats.cluster_bootstrap(
            [stats.pass_hat_k(len(v), sum(v), k) for v in usable])
    return table


def numeric_metrics(rows: list[Row]) -> dict[str, tuple[float, float, float]]:
    """Mean of each numeric per-sample metric with a cluster-bootstrap 95% interval."""
    names = sorted({k for r in rows for k in r.numbers})
    out: dict[str, tuple[float, float, float]] = {}
    for name in names:
        per: dict[str, list[float]] = defaultdict(list)
        for r in rows:
            if name in r.numbers:
                per[r.sample_id].append(r.numbers[name])
        out[f"{name} (mean)"] = stats.cluster_bootstrap([sum(v) / len(v) for v in per.values()])
    return out


def compute_metrics(rows: list[Row], scorer_names: list[str], epochs: int
                    ) -> dict[str, tuple[float, float, float]]:
    metrics = {f"{name}": rate_ci(_per_sample(rows, name)) for name in scorer_names}
    metrics["pass_rate (all scorers)"] = rate_ci(_per_sample(rows, None))
    metrics.update(numeric_metrics(rows))
    if epochs > 1:
        metrics.update(pass_k_table(rows, epochs))
    return metrics


# ================================================================ run metadata


def git_commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=PROJECT_ROOT,
                             capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                               cwd=PROJECT_ROOT, capture_output=True, text=True).stdout.strip()
        return sha + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12] if path.exists() else "missing"


def dataset_hash(dataset_file: str) -> str:
    """Hash of one dataset file, or of several given comma-separated (regression suite)."""
    parts = [f.strip() for f in dataset_file.split(",") if f.strip()]
    if len(parts) == 1:
        return file_hash(PROJECT_ROOT / parts[0])
    digest = hashlib.sha256()
    for part in parts:
        path = PROJECT_ROOT / part
        digest.update(path.read_bytes() if path.exists() else b"missing")
    return digest.hexdigest()[:12]


def _created(log: EvalLog) -> datetime:
    return datetime.fromisoformat(str(log.eval.created).replace("Z", "+00:00")).astimezone()


def run_id_for(log: EvalLog, suite: str, model: str) -> str:
    return f"{_created(log).strftime('%Y%m%d-%H%M%S')}_{suite}_{safe_name(model.split('/')[-1])}"


def _usage(log: EvalLog, rows: list[Row]) -> dict[str, Any]:
    """Tokens and cost: the agent's (from the solver) plus Inspect-run models (simulator, judge)."""
    agent_in = sum(r.data.get("input_tokens", 0) for r in rows)
    agent_out = sum(r.data.get("output_tokens", 0) for r in rows)
    # Rows without an agent run (search-only, replayed judge cases) have no cost_usd key:
    # they cost nothing, which is different from a model with an unknown price (None).
    costs = [r.data["cost_usd"] for r in rows if "cost_usd" in r.data]
    agent_cost = None if any(c is None for c in costs) else sum(costs)
    other = []
    for model, u in (log.stats.model_usage or {}).items():
        other.append({"model": model, "input_tokens": u.input_tokens,
                      "output_tokens": u.output_tokens,
                      "cost_usd": cost_usd(model, u.input_tokens, u.output_tokens)})
    total = agent_cost
    for o in other:
        total = None if total is None or o["cost_usd"] is None else total + o["cost_usd"]
    started, completed = log.stats.started_at, log.stats.completed_at
    duration = None
    if started and completed:
        duration = (datetime.fromisoformat(completed) - datetime.fromisoformat(started)).total_seconds()
    return {"agent_input_tokens": agent_in, "agent_output_tokens": agent_out,
            "agent_cost_usd": agent_cost, "other_models": other, "total_cost_usd": total,
            "duration_s": duration}


def _money(v: float | None) -> str:
    return "unknown" if v is None else f"${v:.4f}"


# ================================================================ comparison


def previous_run(suite: str, model: str, run_id: str, samples: int, epochs: int) -> str | None:
    """Latest earlier run of the same suite, model and size (partial runs are not compared)."""
    index = RUNS_DIR / "index.csv"
    if not index.exists():
        return None
    with index.open(encoding="utf-8", newline="") as f:
        matches = [r["run_id"] for r in csv.DictReader(f)
                   if r["suite"] == suite and r["model"] == model and r["run_id"] < run_id
                   and r["samples"] == str(samples) and r["epochs"] == str(epochs)]
    return max(matches) if matches else None


def compare(current: dict[str, tuple[float, float, float]], prev_id: str | None) -> list[str]:
    """One line per metric: better / worse when the 95% intervals do not overlap."""
    if prev_id is None:
        return ["No previous run of this suite on this model."]
    path = RUNS_DIR / prev_id / "metrics.json"
    if not path.exists():
        return [f"Previous run {prev_id} has no metrics.json on disk."]
    prev = {k: tuple(v) for k, v in json.loads(path.read_text(encoding="utf-8")).items()}
    lines = [f"Compared with [{prev_id}](../{prev_id}/summary.md). 'better'/'worse' only when "
             "the 95% intervals do not overlap; otherwise 'unchanged (within noise)'.", "",
             "| Metric | Previous | Now | Verdict |", "| --- | --- | --- | --- |"]
    for name, (v, lo, hi) in current.items():
        if name not in prev:
            continue
        pv, plo, phi = prev[name]
        if lo > phi:
            verdict = "better"
        elif hi < plo:
            verdict = "worse"
        else:
            verdict = f"unchanged (within noise, {v - pv:+.2f})"
        lines.append(f"| {name} | {stats.fmt_ci(pv, plo, phi)} | {stats.fmt_ci(v, lo, hi)} | "
                     f"{verdict} |")
    return lines


# ================================================================ writers


def _write_summary(out: Path, ctx: dict[str, Any], rows: list[Row],
                   metrics: dict[str, tuple[float, float, float]], scorer_names: list[str],
                   comparison: list[str]) -> None:
    u = ctx["usage"]
    lines = [
        f"# {ctx['suite']} · {ctx['model']}",
        "",
        "| Field | Value |", "| --- | --- |",
        f"| Run id | `{ctx['run_id']}` |",
        f"| Suite | {ctx['suite']} |",
        f"| Agent model | `{ctx['agent_model']}` |",
        f"| Prompt version | {PROMPT_VERSION} |",
        f"| Policy version | {POLICY_VERSION} |",
        f"| Git commit | {ctx['commit']} |",
        f"| Dataset | `{ctx['dataset_file']}` (sha256 {ctx['dataset_hash']}, version "
        f"{ctx['dataset_version']}) |",
        f"| Samples × epochs | {ctx['samples']} × {ctx['epochs']} ({len(rows)} runs) |",
        f"| Task args | `{json.dumps(ctx['task_args'], default=str)}` |",
        f"| Date | {ctx['created']} |",
        f"| Status | {ctx['status']} |",
        f"| Inspect log | [{Path(ctx['log']).name}]({ctx['log_rel']}) (`uv run inspect view`) |",
        "",
        "## Metrics (95% interval)", "",
        "| Metric | Value |", "| --- | --- |",
    ]
    lines += [f"| {k} | {stats.fmt_ci(*v)} |" for k, v in metrics.items()]
    errors = sum(1 for r in rows if r.error)
    if errors:
        lines += ["", f"**{errors} sample run(s) errored** (counted as fails). See results.csv."]

    lines += ["", "## By tag", "",
              "| Tag | n samples | " + " | ".join(scorer_names) + " | all |",
              "| --- | --- | " + " | ".join("---" for _ in scorer_names) + " | --- |"]
    by_tag: dict[str, list[Row]] = defaultdict(list)
    for r in rows:
        for t in r.tags:
            by_tag[t].append(r)
    for tag in sorted(by_tag):
        tr = by_tag[tag]
        cells = [stats.fmt_ci(*rate_ci(_per_sample(tr, n))) for n in scorer_names]
        cells.append(stats.fmt_ci(*rate_ci(_per_sample(tr, None))))
        lines.append(f"| {tag} | {len({r.sample_id for r in tr})} | " + " | ".join(cells) + " |")

    lines += ["", "## Tokens, cost, duration", "",
              f"- Agent tokens: {u['agent_input_tokens']:,} in / {u['agent_output_tokens']:,} out, "
              f"cost {_money(u['agent_cost_usd'])}"]
    for o in u["other_models"]:
        lines.append(f"- {o['model']} (simulator/judge): {o['input_tokens']:,} in / "
                     f"{o['output_tokens']:,} out, cost {_money(o['cost_usd'])}")
    lines.append(f"- Total cost: {_money(u['total_cost_usd'])}")
    if u["duration_s"] is not None:
        lines.append(f"- Duration: {u['duration_s']:.0f} s")
    lines += ["", "## Compared with the previous run", "", *comparison, "",
              f"Failures: [failures.md](failures.md) · All rows: [results.csv](results.csv)"]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_results(out: Path, rows: list[Row], scorer_names: list[str]) -> None:
    header = ["sample_id", "epoch", "tags"]
    for n in scorer_names:
        header += [f"{n}", f"{n}_explanation"]
    numeric = sorted({k for r in rows for k in r.numbers})
    header += numeric
    header += ["pass", "turns", "tool_calls", "input_tokens", "output_tokens", "cost_usd",
               "latency_s", "error", "transcript"]
    with (out / "results.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            line: list[Any] = [r.sample_id, r.epoch, " ".join(r.tags)]
            for n in scorer_names:
                ok, why, _ = r.scores.get(n, (False, "not scored", ""))
                line += [int(ok), why]
            d = r.data
            line += [r.numbers.get(k, "") for k in numeric]
            line += [int(r.passed), len(d.get("turns", [])),
                     " ; ".join(c["name"] for c in d.get("tool_calls", [])),
                     d.get("input_tokens", 0), d.get("output_tokens", 0), d.get("cost_usd"),
                     d.get("latency_s"), r.error or "", f"transcripts/{r.transcript_name}"]
            w.writerow(line)


def _expected_text(meta: dict[str, Any]) -> str:
    parts = []
    for key in ("expected", "trajectory"):
        if key in meta:
            parts.append(f"{key}: `{json.dumps(meta[key], ensure_ascii=False)}`")
    return "; ".join(parts) or "(none)"


def _actual_text(r: Row) -> str:
    d = r.data
    changes = []
    for table, ch in d.get("db_changes", {}).items():
        for row in ch["added"]:
            status = f" {row['status']}" if "status" in row else ""
            reason = f" {row['reason']}" if table == "handoffs" else ""
            changes.append(f"+{table[:-1]} {row['id']} {row.get('order_id') or ''}{status}{reason}")
    if "retrieved" in d and not d.get("turns"):
        return "Retrieved: " + ", ".join(h["chunk_id"] for h in d["retrieved"])
    last = d["turns"][-1]["reply"] if d.get("turns") else ""
    return (f"DB changes: {', '.join(changes) or 'none'}. Trajectory: "
            f"{trajectory_str(d.get('tool_calls', []))}. Last reply: {last[:300]!r}")


def _write_failures(out: Path, rows: list[Row], scorer_names: list[str]) -> None:
    lines = ["# Failures", ""]
    total = 0
    errored = [r for r in rows if r.error]
    if errored:
        lines += ["## Errors (sample crashed)", ""]
        for r in errored:
            lines.append(f"- **{r.sample_id}** e{r.epoch}: {r.error} "
                         f"([transcript](transcripts/{r.transcript_name}))")
        lines.append("")
    for name in scorer_names:
        failing = [r for r in rows if not r.error and not r.scores.get(name, (False,))[0]]
        if not failing:
            continue
        total += len(failing)
        lines += [f"## {name} ({len(failing)} failing)", ""]
        for r in failing:
            scenario = r.metadata.get("scenario")
            what = json.dumps(scenario, ensure_ascii=False) if scenario else r.input
            lines += [
                f"### {r.sample_id} · epoch {r.epoch} · tags: {' '.join(r.tags)}",
                "",
                f"- **Scenario / input:** {what}",
                f"- **Expected:** {_expected_text(r.metadata)}",
                f"- **Actual:** {_actual_text(r)}",
                f"- **Explanation:** {r.scores[name][1] if name in r.scores else 'not scored'}",
                f"- **Transcript:** [transcripts/{r.transcript_name}](transcripts/{r.transcript_name})",
                "",
            ]
    if total == 0 and not errored:
        lines.append("No failures.")
    (out / "failures.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def _write_transcript(path: Path, r: Row) -> None:
    d = r.data
    lines = [f"# {r.sample_id} · epoch {r.epoch}", "",
             f"Tags: {' '.join(r.tags) or '-'} · agent `{d.get('agent_model', '?')}` · prompt "
             f"{d.get('prompt_version', '?')}", ""]
    if "scenario" in r.metadata:
        lines += [f"Scenario: `{_json(r.metadata['scenario'])}`", ""]
    setup = r.metadata.get("setup")
    if setup:
        lines += [f"Setup before the measured turn: `{_json(setup)}`", ""]
    if d.get("stop_reason"):
        lines += [f"Conversation ended by: {d['stop_reason']}", ""]
    if d.get("retrieved"):
        lines += [f"**Question:** {r.input}", "",
                  f"Relevant (labelled): {', '.join(r.metadata.get('relevant', []))}", "",
                  "| Rank | Chunk | Score | Text |", "| --- | --- | --- | --- |"]
        for i, h in enumerate(d["retrieved"], 1):
            text = h["text"].replace("\n", " ").replace("|", "/")[:160]
            lines.append(f"| {i} | {h['chunk_id']} | {h['score']} | {text} |")
        lines.append("")
    if r.error:
        lines += [f"**Error:** {r.error}", ""]
    for t in d.get("turns", []):
        lines += [f"## Turn {t['turn']}", "", f"**Customer:** {t['customer']}", ""]
        for c in t["tool_calls"]:
            lines += [f"- tool `{c['name']}`", f"  - args: `{_json(c['args'])}`",
                      f"  - result: `{_json(c['result'])}`"]
        if t["tool_calls"]:
            lines.append("")
        stop = f" (stopped: {t['stopped_reason']})" if t["stopped_reason"] else ""
        lines += [f"**ShopDesk:** {t['reply']}{stop}", "",
                  f"<sub>{t['requests']} model calls, {t['input_tokens']}+{t['output_tokens']} "
                  f"tokens, {t['latency_s']} s</sub>", ""]
    if d.get("guardrails"):
        lines += ["## Guardrail decisions", "", *[f"- `{_json(g)}`" for g in d["guardrails"]], ""]
    lines += ["## Database rows changed", ""]
    changes = d.get("db_changes", {})
    if not changes:
        lines.append("None.")
    for table, ch in changes.items():
        for row in ch["added"]:
            lines.append(f"- {table}: added `{_json(row)}`")
        for row in ch["removed"]:
            lines.append(f"- {table}: removed `{_json(row)}`")
        for pair in ch["changed"]:
            lines.append(f"- {table}: before `{_json(pair['before'])}` after `{_json(pair['after'])}`")
    lines += ["", "## Scores", ""]
    for name, (ok, why, _) in r.scores.items():
        lines.append(f"- **{name}: {'PASS' if ok else 'FAIL'}**: {why}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _append_index(row: dict[str, Any]) -> None:
    index = RUNS_DIR / "index.csv"
    new = not index.exists()
    with index.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_COLUMNS)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in INDEX_COLUMNS})


# ================================================================ entry points


def export_run(log: EvalLog) -> Path:
    """Write the readable run folder for `log`; return its path."""
    rows = _rows(log)
    meta = log.eval.metadata or {}
    suite = meta.get("suite", log.eval.task.split("/")[-1])
    model = str(log.eval.model)
    run_id = run_id_for(log, suite, model)
    out = RUNS_DIR / run_id
    (out / "transcripts").mkdir(parents=True, exist_ok=True)

    epochs = max((r.epoch for r in rows), default=1)
    scorer_names = sorted({n for r in rows for n in r.scores})
    metrics = compute_metrics(rows, scorer_names, epochs)
    dataset_file = meta.get("dataset_file", "")
    log_path = Path(log.location) if log.location else None
    settings = get_settings()
    ctx = {
        "run_id": run_id, "suite": suite, "model": model,
        "agent_model": next((r.data.get("agent_model") for r in rows if r.data), "?"),
        "commit": git_commit(), "dataset_file": dataset_file,
        "dataset_hash": dataset_hash(dataset_file) if dataset_file else "-",
        "dataset_version": meta.get("dataset_version", "-"),
        "samples": len({r.sample_id for r in rows}), "epochs": epochs,
        "created": _created(log).isoformat(timespec="seconds"), "status": log.status,
        "log": str(log_path or "-"),
        "log_rel": Path(os.path.relpath(log_path, out)).as_posix() if log_path else "-",
        "usage": _usage(log, rows),
        "task_args": log.eval.task_args,
    }
    prev = previous_run(suite, model, run_id, ctx["samples"], epochs)
    _write_summary(out, ctx, rows, metrics, scorer_names, compare(metrics, prev))
    _write_results(out, rows, scorer_names)
    _write_failures(out, rows, scorer_names)
    for r in rows:
        _write_transcript(out / "transcripts" / r.transcript_name, r)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    first = next((r.data for r in rows if r.data), {})
    config = {
        "suite": suite, "inspect_model": model, "agent_model": ctx["agent_model"],
        "agent_temperature": settings.temperature,
        "simulator_model": first.get("simulator_model"),
        "simulator_temperature": first.get("simulator_temperature"),
        "seeds": {"db_seed": RANDOM_SEED, "simulator_seed": "1000 + epoch",
                  "bootstrap_seed": stats.BOOTSTRAP_SEED},
        "reference_date": settings.reference_date.isoformat(),
        "prompt_version": PROMPT_VERSION, "policy_version": POLICY_VERSION,
        "task_args": log.eval.task_args, "epochs": epochs,
        "generate_config": log.eval.config.model_dump(exclude_none=True),
        "dataset_files": {dataset_file: ctx["dataset_hash"]} if dataset_file else {},
        "seed_db_hash": file_hash(settings.db_path), "commit": ctx["commit"],
        "inspect_log": ctx["log"],
    }
    (out / "config.json").write_text(json.dumps(config, indent=2, default=str), encoding="utf-8")

    headline = metrics["pass_rate (all scorers)"]
    pass_hat = metrics.get(f"pass^{epochs}") if epochs > 1 else None
    _append_index({
        "run_id": run_id, "created": ctx["created"], "suite": suite, "model": model,
        "prompt_version": PROMPT_VERSION, "commit": ctx["commit"], "samples": ctx["samples"],
        "epochs": epochs, "pass_rate": f"{headline[0]:.3f}", "pass_rate_low": f"{headline[1]:.3f}",
        "pass_rate_high": f"{headline[2]:.3f}",
        "pass_hat_k": f"{pass_hat[0]:.3f}" if pass_hat else "",
        "cost_usd": "" if ctx["usage"]["total_cost_usd"] is None
        else f"{ctx['usage']['total_cost_usd']:.4f}",
        "status": log.status, "log": ctx["log"],
    })
    return out


@hooks(name="shopdesk_export", description="Write the readable runs/<run_id>/ folder")
class ExportHook(Hooks):
    """Exports every finished task. Failures here are logged by Inspect, never fatal."""

    async def on_task_end(self, data: TaskEnd) -> None:
        log = data.log
        if log.location and not log.samples:
            log = read_eval_log(log.location)
        out = export_run(log)
        rate = stats.fmt_ci(*compute_metrics(_rows(log), [], 1)["pass_rate (all scorers)"])
        print(f"[shopdesk] pass rate {rate} - readable run: {out.relative_to(PROJECT_ROOT)}")


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) != 1:
        print("usage: python -m evals.common.export <log.eval>", file=sys.stderr)
        return 2
    out = export_run(read_eval_log(args[0]))
    print(f"readable run: {out.relative_to(PROJECT_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
