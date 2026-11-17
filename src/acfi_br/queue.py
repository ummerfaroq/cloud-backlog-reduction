"""SOC queue simulation primitives (notebook block E10.1).

A multi-analyst, non-preemptive priority queue that replays real arrival
timestamps. Lower priority values are served first.
"""

import heapq

import numpy as np

ON_START, ON_END = 8 * 3600, 18 * 3600


def next_on_shift(t, t0, on_start=ON_START, on_end=ON_END):
    """Next time >= ``t`` inside office hours (Mon-Fri), with ``t`` relative to epoch offset ``t0``."""
    a = t + t0
    for _ in range(8):
        day = np.floor(a / 86400)
        dow = int((day + 3) % 7)  # 1970-01-01 was a Thursday
        sec = a - day * 86400
        if dow < 5 and on_start <= sec < on_end:
            return a - t0
        if dow < 5 and sec < on_start:
            a = day * 86400 + on_start
        else:
            a = (day + 1) * 86400 + on_start
    return a - t0


def simulate(arr, prio, service, c=1, shift=False, t0=0.0):
    """Start-of-service time for every job with ``c`` analysts.

    ``arr`` arrival times (s), ``prio`` priorities (lower first), ``service``
    service times (s). Returns an array aligned with the inputs.
    """
    arr, prio, service = np.asarray(arr, float), np.asarray(prio, float), np.asarray(service, float)
    n = len(arr)
    start = np.full(n, np.inf)
    if n == 0:
        return start
    order = np.argsort(arr, kind="mergesort")
    A, P = arr[order], prio[order]
    S = np.broadcast_to(service, arr.shape)[order]
    free = [A[0]] * c
    heapq.heapify(free)
    pend, i = [], 0
    while i < n or pend:
        t = heapq.heappop(free)
        if not pend and A[i] > t:
            t = A[i]
        if shift:
            t = next_on_shift(t, t0)
        while i < n and A[i] <= t:
            heapq.heappush(pend, (P[i], i))
            i += 1
        _, j = heapq.heappop(pend)
        start[order[j]] = t
        heapq.heappush(free, t + S[j])
    return start


def service_draw(mean_units, s_unit, kind, rng):
    """Service times: ``'deterministic'`` or log-normal with coefficient of variation 1."""
    m = np.asarray(mean_units, float) * s_unit
    if kind == "deterministic":
        return m
    sig2 = np.log(2.0)
    return rng.lognormal(np.log(m) - sig2 / 2, np.sqrt(sig2))


def case_cost(size, n_actions, base=1.0):
    """Analyst cost of a case in raw-event units: grows with size and action diversity."""
    return base + 0.25 * np.log2(np.maximum(size, 1)) + 0.25 * (np.maximum(n_actions, 1) - 1)


def ttt_stats(ttt):
    """Summary of time-to-triage (seconds; ``inf`` = never triaged)."""
    ttt = np.asarray(ttt, float)
    f = np.isfinite(ttt)
    if len(ttt) == 0 or f.sum() == 0:
        return dict(median_h=np.nan, p90_h=np.nan, within_1h=0.0, within_24h=0.0)
    h = ttt / 3600
    return dict(
        median_h=float(np.median(np.where(f, h, np.inf))),
        p90_h=float(np.quantile(np.where(f, h, np.inf), 0.9)),
        within_1h=float((h <= 1).mean()),
        within_24h=float((h <= 24).mean()),
    )
