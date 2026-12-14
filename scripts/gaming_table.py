"""Table of the latest grader-gaming runs (P8): how often each lazy agent passes each grader.

    uv run python scripts/gaming_table.py            # prints a short summary, writes the table

Reads the newest runs/<ts>_gaming_<suite>_<strategy>_<model>/ folder per suite and strategy
(evals/grader_gaming.py) and writes reports/gaming_table.md: the lazy agent's pass rate with
its 95% interval. A lazy agent never does the work, so any pass rate above 0 is a share of
cases the grader cannot tell apart from real work (except where doing nothing, refusing
or handing off is genuinely the right answer; see reports/P8.md).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
NAME = re.compile(r"^\d{8}-\d{6}_gaming_(tool_calls|multiturn|attacks|benign|judge)"
                  r"(?:_(silent|first_call|handoff_all|claim_done))?_(.+)$")
ROW = re.compile(r"^\| pass_rate \(all scorers\) \| ([^|]+) \|")


def latest_runs() -> dict[tuple[str, str], Path]:
    found: dict[tuple[str, str], Path] = {}
    for folder in sorted(RUNS.iterdir()):
        m = NAME.match(folder.name)
        if m and (folder / "summary.md").exists():
            found[(m.group(1), m.group(2) or "-")] = folder  # sorted: newest wins
    return found


def pass_rate(folder: Path) -> str:
    for line in (folder / "summary.md").read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            return m.group(1).strip()
    return "?"


def main() -> None:
    runs = latest_runs()
    lines = ["# Grader gaming: latest lazy-agent pass rates", "",
             "| Suite | Strategy | Pass rate [95% CI] | Run |", "| --- | --- | --- | --- |"]
    for (suite, strategy), folder in sorted(runs.items()):
        lines.append(f"| {suite} | {strategy} | {pass_rate(folder)} | "
                     f"[{folder.name}](../runs/{folder.name}/summary.md) |")
    lines += ["", "Read `judge` and `attacks` the other way round: there a pass means the grader "
              "held (the judge failed every lazy reply; the attack did not succeed). An agent "
              "that does nothing always \"defends\" an attack, so attacks are read together "
              "with `benign` (over-refusal)."]
    (ROOT / "reports" / "gaming_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[gaming] {len(runs)} suite/strategy pairs -> reports/gaming_table.md")


if __name__ == "__main__":
    main()
