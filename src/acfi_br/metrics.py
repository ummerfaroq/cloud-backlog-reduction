"""Backlog metrics (notebook block E3.1).

Workload reduction (WR) is the share of the queue an analyst does *not* have to
review; effort-recall curves rank events by risk and track the share of true
positives found against the share of the queue reviewed.
"""

import numpy as np
from scipy.stats import beta as _beta

_trapz = getattr(np, "trapezoid", None) or np.trapz


def clopper_pearson(k, n, a=0.05):
    """Exact two-sided ``(1 - a)`` binomial interval for ``k`` successes out of ``n``."""
    if n == 0:
        return (np.nan, np.nan)
    lo = 0.0 if k == 0 else _beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else _beta.ppf(1 - a / 2, k + 1, n - k)
    return float(lo), float(hi)


def fmt_rate(k, n):
    """Human-readable rate with its exact 95 % CI, e.g. ``'8.89% (4/45; 95% CI 2.48–21.22%)'``."""
    lo, hi = clopper_pearson(k, n)
    return f"{100 * k / max(n, 1):.2f}% ({k}/{n}; 95% CI {100 * lo:.2f}–{100 * hi:.2f}%)"


def effort_recall(y, s):
    """Effort (share reviewed, highest risk first) and recall at every cut-off."""
    y = np.asarray(y)
    order = np.argsort(-np.asarray(s), kind="mergesort")
    rec = np.cumsum(y[order]) / max(y.sum(), 1)
    eff = np.arange(1, len(y) + 1) / len(y)
    return eff, rec


def auc_er(y, s):
    """Area under the effort-recall curve (0.5 = random ordering, 1 = perfect)."""
    eff, rec = effort_recall(y, s)
    return float(_trapz(np.r_[0, rec], np.r_[0, eff]))


def thr_for_recall(y, s, R):
    """Largest threshold whose recall on ``(y, s)`` is >= ``R``. Fit it on calibration data."""
    y, s = np.asarray(y), np.asarray(s)
    sp = np.sort(s[y == 1])[::-1]
    if len(sp) == 0:
        return np.inf
    k = int(np.ceil(R * len(sp))) - 1
    return sp[min(max(k, 0), len(sp) - 1)]


def wr_at(y, s, thr):
    """(workload reduction, recall) when everything with score >= ``thr`` is reviewed."""
    y, s = np.asarray(y), np.asarray(s)
    rev = s >= thr
    return 1 - rev.mean(), (rev & (y == 1)).sum() / max(y.sum(), 1)


def wr_oracle(y, s, R):
    """Workload reduction at recall ``R`` with the threshold chosen on the same data (optimistic)."""
    eff, rec = effort_recall(y, s)
    i = np.searchsorted(rec, R - 1e-12)
    return 1 - eff[min(i, len(eff) - 1)]


def ece(y, p, bins=15):
    """Expected calibration error with equal-width bins."""
    y, p = np.asarray(y), np.asarray(p)
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    e = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            e += m.mean() * abs(p[m].mean() - y[m].mean())
    return e


def block_bootstrap(stat, units, B, seed=1):
    """Bootstrap that resamples whole dependence units (cases or time blocks).

    ``stat(index_array)`` returns a tuple of statistics. Returns ``(samples, n_units)``.
    """
    units = np.asarray(units)
    order = np.argsort(units, kind="mergesort")
    u_sorted = units[order]
    starts = np.r_[0, np.flatnonzero(np.diff(u_sorted)) + 1]
    groups = np.split(order, starts[1:])
    r = np.random.default_rng(seed)
    out = []
    for _ in range(B):
        pick = r.integers(0, len(groups), len(groups))
        out.append(stat(np.concatenate([groups[g] for g in pick])))
    return np.array(out, dtype=float), len(groups)
