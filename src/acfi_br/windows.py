"""Causal streaming-window primitives (notebook block E2.1).

Every behavioural feature is computed only from events that arrived *before* the
current one, so the features are deployable on a live stream and do not leak the
future (or echo whole-dataset aggregates used by the heuristic labellers).
"""

import numpy as np
import pandas as pd

OK_STATUS = {"none", "", "success", "succeeded", "true", "nan"}


def sorted_by_group(gcode, t):
    """Sort events by (group, time) and build a composite key for window searches.

    Returns ``(order, composite_key)``; compute it once per grouping key and pass
    it to :func:`prior_window`.
    """
    gcode = np.asarray(gcode)
    t = np.asarray(t, dtype=np.float64)
    order = np.lexsort((np.arange(len(t)), t, gcode))
    g, tt = gcode[order], t[order]
    span = (tt.max() - tt.min()) + 10 * 86400 + 1
    comp = g.astype(np.float64) * span + (tt - tt.min())
    return order, comp


def prior_window(oc, W, weights=None):
    """Number (or weighted sum) of *prior* events of the same group in ``[t - W, t]``.

    ``oc`` is the ``(order, composite_key)`` pair from :func:`sorted_by_group`.
    Runs in ``O(n log n)``.
    """
    order, comp = oc
    n = len(order)
    pos = np.arange(n)
    left = np.searchsorted(comp, comp - W, side="left")
    if weights is None:
        res = pos - left
    else:
        w = np.asarray(weights)[order].astype(np.float64)
        cs = np.r_[0.0, np.cumsum(w)]
        res = cs[pos] - cs[left]
    out = np.empty(n, dtype=np.float64)
    out[order] = res
    return out


def freq_rank(s, cap=500, fit=None):
    """Frequency-rank code learned on ``fit`` (the training partition) only.

    Values unseen in ``fit`` map to ``cap``.
    """
    vc = (s if fit is None else fit).value_counts()
    rank = pd.Series(np.arange(len(vc)), index=vc.index).clip(upper=cap)
    return s.map(rank).fillna(cap).astype(np.float32).values


def verb_group(action):
    """Coarse verb family of a CloudTrail / M365 operation name (0 = other)."""
    a = action.astype(str)
    conds = [
        a.str.contains(r"Login|LoggedIn|AssumeRole|SessionToken|FederationToken|Authenticat", regex=True),
        a.str.contains(r"Alert", regex=True),
        a.str.contains(r"Download|FileSync", regex=True),
        a.str.match(r"^(Get|List|Describe|Head|Lookup|Search|Preview|Select|FileAccessed|FilePreviewed|MailItemsAccessed)"),
        a.str.match(r"^(Delete|Remove|Detach|Stop|Terminate|Disable|HardDelete|SoftDelete|Revoke|Purge)"),
        a.str.match(r"^(Create|Run|Start|New-|Add|Put|Attach|Import|Invite|Upload|FileUploaded)"),
        a.str.match(r"^(Update|Set|Modify|Enable|Change|Replace|Consent|Copy|Reboot)"),
    ]
    return np.select(conds, [1, 2, 3, 4, 5, 6, 7], default=0).astype(np.float32)


def ua_family(ua):
    """User-agent family code (0 = other, 1 = empty, ... 10 = browser)."""
    u = ua.str.lower()
    conds = [
        u.eq(""),
        u.str.contains("aws internal|amazonaws.com|aws-internal"),
        u.str.contains("console|signin"),
        u.str.contains("aws-cli"),
        u.str.contains("boto|botocore|aws-sdk"),
        u.str.contains("terraform|cloudformation"),
        u.str.contains("python-requests|curl|wget|go-http|okhttp|aiohttp"),
        u.str.contains("powershell|msol"),
        u.str.contains("outlook|msexchange|microsoft office"),
        u.str.contains("mozilla|chrome|safari|edge|firefox"),
    ]
    return np.select(conds, list(range(1, 11)), default=0).astype(np.float32)
