"""Conformal triage (notebook blocks E6.1 and E6.5).

Mondrian (class-conditional) split-conformal prediction on a calibration partition
gives every event a prediction set within {benign, needs-review}:

* {benign}                -> ``AUTO_CLOSE`` (removed from the backlog)
* {needs-review}          -> ``ESCALATE``
* both, or empty (novel)  -> ``AMBIGUOUS``

Under exchangeability, the share of needs-review events that are auto-closed is at
most ``alpha`` (a class-conditional, finite-sample, marginal guarantee).
"""

import numpy as np

from .metrics import clopper_pearson

TIERS = ("AUTO_CLOSE", "AMBIGUOUS", "ESCALATE")


def _conformal_quantile(scores, a):
    n = len(scores)
    if n == 0:
        return np.inf
    lvl = min(1.0, np.ceil((n + 1) * (1 - a)) / n)
    return np.quantile(scores, lvl, method="higher")


def conformal_q(p_cal, y_cal, alpha, alpha_benign=0.01):
    """Calibrated quantiles ``(q0, q1)``.

    ``q1`` controls the miss rate at level ``alpha``; ``q0`` is the benign-conformity
    novelty guard at level ``alpha_benign`` (pass ``'none'`` to disable the guard).
    """
    p_cal, y_cal = np.asarray(p_cal), np.asarray(y_cal)
    q0 = np.inf if alpha_benign == "none" else _conformal_quantile(p_cal[y_cal == 0], alpha_benign)
    return q0, _conformal_quantile(1 - p_cal[y_cal == 1], alpha)


def conformal_tiers(p, q0, q1):
    """Assign tiers. Auto-close only if needs-review is excluded *and* the event conforms to benign traffic."""
    p = np.asarray(p)
    in0, in1 = p <= q0, (1 - p) <= q1
    return np.where(in0 & ~in1, "AUTO_CLOSE", np.where(in1 & ~in0, "ESCALATE", "AMBIGUOUS"))


def tier_stats(y, tiers, label3=None):
    """Backlog removed, miss rate with exact CI, and (optionally) malicious-only miss rate."""
    y, tiers = np.asarray(y), np.asarray(tiers)
    pos = y == 1
    closed = tiers == "AUTO_CLOSE"
    k, n = int((closed & pos).sum()), int(pos.sum())
    lo, hi = clopper_pearson(k, n)
    out = {
        "auto_close": closed.mean(),
        "ambiguous": (tiers == "AMBIGUOUS").mean(),
        "escalate": (tiers == "ESCALATE").mean(),
        "positives": n,
        "missed": k,
        "miss_rate": k / max(n, 1),
        "miss_ci_low": lo,
        "miss_ci_high": hi,
        "escalate_precision": (pos & (tiers == "ESCALATE")).sum() / max((tiers == "ESCALATE").sum(), 1),
        "closed_purity": (~pos & closed).sum() / max(closed.sum(), 1),
    }
    if label3 is not None:
        mal = np.asarray(label3) == 2
        km, nm_ = int((closed & mal).sum()), int(mal.sum())
        lo_m, hi_m = clopper_pearson(km, nm_)
        out.update(
            {
                "malicious": nm_,
                "malicious_missed": km,
                "malicious_miss_rate": km / max(nm_, 1),
                "malicious_miss_ci_low": lo_m,
                "malicious_miss_ci_high": hi_m,
            }
        )
    return out


def online_aci(p, y, p_cal, y_cal, alpha=0.05, alpha_benign=0.01, gamma=0.01, delay=50,
               audit_rates=(0.01, 0.05), seed=0):
    """Adaptive Conformal Inference (Gibbs & Candès, 2021) with the feedback a SOC actually has.

    Auto-closed events are never reviewed, so ACI only learns from (i) reviewed
    events and (ii) a random audit sample of closures at each rate in
    ``audit_rates`` (inverse-probability weighted). Labels arrive after ``delay``
    events. An oracle variant (every miss is known) is included for reference.

    Returns ``(closed, alpha_traces, meta)`` dicts keyed by policy name.
    """
    p, y = np.asarray(p), np.asarray(y)
    p_cal, y_cal = np.asarray(p_cal), np.asarray(y_cal)
    q0, q1s = conformal_q(p_cal, y_cal, alpha, alpha_benign)
    s_cal = np.sort(1 - p_cal[y_cal == 1])
    n = len(s_cal)

    def q_at(a):
        if a <= 0 or n == 0:
            return np.inf
        k = int(np.ceil((n + 1) * (1 - min(a, 0.999)))) - 1
        return s_cal[min(max(k, 0), n - 1)] if k < n else np.inf

    T = len(p)
    s = 1 - p
    benign_ok = p <= q0
    r = np.random.default_rng(seed)
    res, traces, meta = {"static": benign_ok & (s > q1s)}, {}, {}
    policies = [("ACI (full feedback, oracle)", None)] + [(f"ACI (audit {int(100 * a)}%)", a) for a in audit_rates]
    for name, rate in policies:
        closed = np.zeros(T, bool)
        a_t = alpha
        tr = np.empty(T)
        audited = 0
        first_seen = None
        audit_draw = r.random(T)
        for t in range(T):
            closed[t] = benign_ok[t] and s[t] > q_at(a_t)
            tr[t] = a_t
            j = t - delay
            if j >= 0:
                if not closed[j]:
                    if y[j] == 1:
                        a_t += gamma * alpha  # reviewed positive, not missed
                elif rate is None:
                    if y[j] == 1:
                        a_t += gamma * (alpha - 1)  # oracle: every miss is known
                elif audit_draw[j] < rate:
                    audited += 1
                    if y[j] == 1:
                        a_t += gamma * (alpha - 1) / rate  # IPW-weighted audited miss
                        if first_seen is None:
                            first_seen = t
        res[name], traces[name] = closed, tr
        meta[name] = {"audit_labels_spent": audited if rate else np.nan, "first_miss_detected_at_event": first_seen}
    return res, traces, meta
