"""Compare the LLM judge with the owner's labels: TPR, TNR and Cohen's kappa.

    uv run python scripts/agreement.py                 # latest judge run in runs/
    uv run python scripts/agreement.py <judge_run_id>

PASS is the positive class:
- TPR (true-positive rate) = judge says PASS when the owner says PASS
- TNR (true-negative rate) = judge says FAIL when the owner says FAIL. A low TNR means the
  judge lets bad conversations through, which is the dangerous direction.
- Cohen's kappa = agreement beyond what two raters with these PASS rates would reach by
  chance (1 = perfect, 0 = chance).

Prints one short table; writes runs/<run>/agreement.md with every disagreement and a link
to its transcript.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evals.common import stats  # noqa: E402
from evals.judge import load_labels  # noqa: E402

RUNS = ROOT / "runs"


def cohen_kappa(pairs: list[tuple[str, str]]) -> float:
    """Kappa for two raters over binary labels; nan when chance agreement is 1."""
    n = len(pairs)
    if n == 0:
        return float("nan")
    observed = sum(a == b for a, b in pairs) / n
    p_a = sum(a == "PASS" for a, _ in pairs) / n
    p_b = sum(b == "PASS" for _, b in pairs) / n
    expected = p_a * p_b + (1 - p_a) * (1 - p_b)
    return float("nan") if expected == 1 else (observed - expected) / (1 - expected)


def judge_verdicts(run: Path) -> dict[str, tuple[str, str, str]]:
    """case id -> (judge verdict, explanation, transcript path) from results.csv."""
    out = {}
    with (run / "results.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            verdict = "PASS" if row["judge_scorer"] == "1" else "FAIL"
            out[row["sample_id"]] = (verdict, row["judge_scorer_explanation"], row["transcript"])
    return out


def latest_judge_run() -> Path | None:
    runs = sorted(p for p in RUNS.glob("*_judge_*") if (p / "results.csv").exists())
    return runs[-1] if runs else None


def main(argv: list[str]) -> int:
    run = RUNS / argv[0] if argv else latest_judge_run()
    if run is None or not run.exists():
        print("No judge run found. Run: uv run inspect eval evals/judge.py@judge --model <model>")
        return 1
    labels = load_labels()
    if not labels:
        print("No labels yet. Run: uv run python scripts/label.py")
        return 1
    verdicts = judge_verdicts(run)
    both = sorted(set(labels) & set(verdicts))
    pairs = [(labels[i], verdicts[i][0]) for i in both]  # (owner, judge)
    tp = sum(o == "PASS" and j == "PASS" for o, j in pairs)
    fn = sum(o == "PASS" and j == "FAIL" for o, j in pairs)
    tn = sum(o == "FAIL" and j == "FAIL" for o, j in pairs)
    fp = sum(o == "FAIL" and j == "PASS" for o, j in pairs)
    tpr = stats.wilson(tp, tp + fn) if tp + fn else (float("nan"),) * 3
    tnr = stats.wilson(tn, tn + fp) if tn + fp else (float("nan"),) * 3
    acc = stats.wilson(tp + tn, len(pairs))
    kappa = cohen_kappa(pairs)

    lines = [f"# Judge agreement · {run.name}", "",
             f"{len(pairs)} conversations with both an owner label and a judge verdict.", "",
             "| | Owner PASS | Owner FAIL |", "| --- | --- | --- |",
             f"| Judge PASS | {tp} | {fp} |", f"| Judge FAIL | {fn} | {tn} |", "",
             "| Metric | Value (95% Wilson interval) |", "| --- | --- |",
             f"| TPR (PASS recognised) | {stats.fmt_ci(*tpr)} |",
             f"| TNR (FAIL recognised) | {stats.fmt_ci(*tnr)} |",
             f"| Raw agreement | {stats.fmt_ci(*acc)} |",
             f"| Cohen's kappa | {kappa:.2f} |", "", "## Disagreements", ""]
    for i in both:
        if labels[i] != verdicts[i][0]:
            v, why, transcript = verdicts[i]
            lines.append(f"- **{i}**: owner {labels[i]}, judge {v}. {why[:300]} "
                         f"([transcript]({transcript}))")
    (run / "agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"n={len(pairs)}  TPR {stats.fmt_ci(*tpr)}  TNR {stats.fmt_ci(*tnr)}  "
          f"kappa {kappa:.2f}  (FP={fp}, FN={fn})")
    print(f"details: {(run / 'agreement.md').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
