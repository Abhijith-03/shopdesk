"""Confidence intervals and pass@k / pass^k.

- `wilson`: 95% interval for a proportion from independent trials (one epoch per sample).
- `cluster_bootstrap`: 95% interval when each sample has several epochs. Epochs of the same
  sample are correlated, so we resample whole samples (clusters), not individual epochs.
- `pass_at_k`: chance that at least one of k attempts passes (unbiased estimator from
  n attempts with c passes; Chen et al. 2021).
- `pass_hat_k`: chance that all k attempts pass ("pass^k", tau-bench). This is the
  reliability number: a support agent must work every time, not once in k tries.
- `paired_change`: mean per-item change between two runs (now - before) with a 95%
  bootstrap interval over items. Used by the CI gate and the knowledge-base drift check.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence

Z95 = 1.959964
BOOTSTRAP_REPS = 2000
BOOTSTRAP_SEED = 0


def wilson(successes: int, n: int, z: float = Z95) -> tuple[float, float, float]:
    """Return (rate, low, high) for `successes` out of `n` with a Wilson score interval."""
    if n == 0:
        return (math.nan, math.nan, math.nan)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (p, max(0.0, centre - half), min(1.0, centre + half))


def cluster_bootstrap(per_sample: Sequence[float], reps: int = BOOTSTRAP_REPS,
                      seed: int = BOOTSTRAP_SEED) -> tuple[float, float, float]:
    """Return (mean, low, high): mean of per-sample values with a percentile bootstrap CI.

    `per_sample` holds one number per sample (for example the fraction of its epochs that
    passed, or its pass^k), so resampling it resamples whole clusters.
    """
    values = list(per_sample)
    if not values:
        return (math.nan, math.nan, math.nan)
    mean = sum(values) / len(values)
    if len(values) == 1:
        return (mean, mean, mean)
    rng = random.Random(seed)
    means = sorted(
        sum(rng.choices(values, k=len(values))) / len(values) for _ in range(reps)
    )
    return (mean, means[int(0.025 * reps)], means[int(0.975 * reps) - 1])


def pass_at_k(n: int, c: int, k: int) -> float:
    """P(at least one of k attempts passes), given c passes out of n attempts."""
    if k > n:
        raise ValueError(f"k={k} > n={n}")
    if n - c < k:
        return 1.0
    return 1.0 - math.comb(n - c, k) / math.comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float:
    """P(all k attempts pass), given c passes out of n attempts."""
    if k > n:
        raise ValueError(f"k={k} > n={n}")
    return math.comb(c, k) / math.comb(n, k)


def fmt_ci(rate: float, low: float, high: float) -> str:
    """'0.83 [0.71, 0.91]' (or 'n/a')."""
    if math.isnan(rate):
        return "n/a"
    return f"{rate:.2f} [{low:.2f}, {high:.2f}]"


def bootstrap_mean_ci(values: Sequence[float], reps: int = 10_000,
                      seed: int = 7) -> tuple[float, float, float]:
    """(mean, low, high): percentile bootstrap of the mean over `values` (fixed seed)."""
    if not values:
        return 0.0, 0.0, 0.0
    rng = random.Random(seed)
    vals = list(values)
    n = len(vals)
    means = sorted(sum(rng.choice(vals) for _ in range(n)) / n for _ in range(reps))
    return (sum(vals) / n, means[int(0.025 * reps)], means[int(0.975 * reps) - 1])


def paired_change(now: dict[str, float], before: dict[str, float]
                  ) -> tuple[float, float, float, list[str]]:
    """(mean change, low, high, common items) for per-item scores present in both runs."""
    common = sorted(set(now) & set(before))
    mean, low, high = bootstrap_mean_ci([now[k] - before[k] for k in common])
    return mean, low, high, common
