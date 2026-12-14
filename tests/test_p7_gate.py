"""P7: the CI gate's decision (pure function, no model calls)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("ci_gate", ROOT / "scripts" / "ci_gate.py")
ci_gate = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ci_gate)  # type: ignore[union-attr]

BASE = {f"c{i:02d}": 1.0 for i in range(19)} | {"c19": 1 / 3}


def test_identical_run_passes():
    assert not ci_gate.decide(dict(BASE), BASE)["significantly_worse"]


def test_one_flaky_case_dropping_does_not_fail():
    """tc32-style noise: one case 3/3 -> 2/3 must not block a pull request."""
    current = dict(BASE) | {"c03": 2 / 3, "c19": 0.0}
    d = ci_gate.decide(current, BASE)
    assert not d["significantly_worse"]
    assert {c for c, _, _ in d["dropped"]} == {"c03", "c19"}


def test_broad_regression_fails():
    """A bad prompt that breaks a third of the cases is significantly worse."""
    current = dict(BASE)
    for c in list(BASE)[:7]:
        current[c] = 0.0
    d = ci_gate.decide(current, BASE)
    assert d["significantly_worse"]
    assert d["high"] < 0


def test_missing_and_new_cases_are_reported():
    current = {k: v for k, v in BASE.items() if k != "c00"} | {"c99": 1.0}
    d = ci_gate.decide(current, BASE)
    assert d["missing"] == ["c00"] and d["new"] == ["c99"]


def test_bootstrap_is_deterministic():
    values = [0.0, -1.0, 0.0, -0.33, 0.0]
    assert ci_gate.bootstrap_mean_ci(values) == ci_gate.bootstrap_mean_ci(values)


def test_one_fully_broken_case_is_reported_as_broken():
    """3/3 -> 0/3 on one case is not significant in aggregate, so `broken` catches it."""
    current = dict(BASE) | {"c05": 0.0}
    d = ci_gate.decide(current, BASE)
    assert not d["significantly_worse"]
    assert d["broken"] == ["c05"]


def test_flaky_case_going_to_zero_is_not_broken():
    current = dict(BASE) | {"c19": 0.0}  # baseline 1/3
    assert ci_gate.decide(current, BASE)["broken"] == []
