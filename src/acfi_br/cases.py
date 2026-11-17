"""Stage A: label-preserving case aggregation (notebook block E7).

Events that share a key and arrive within ``gap_min`` minutes of the previous
member are merged into one case. A case is positive if any member is, so no
positive event is discarded.
"""

import numpy as np
import pandas as pd

from .utils import epoch_s

DEFAULT_KEY = ("actor", "src_ip", "action", "status")


def session_ids(D, gap_min=15, key=DEFAULT_KEY):
    """Case (session) id for every row of ``D`` (needs a tz-aware ``ts`` column and the key columns)."""
    codes = [pd.factorize(D[c].astype(str))[0].astype(np.int64) for c in key]
    k = codes[0]
    for c in codes[1:]:
        k = pd.factorize(k * (c.max() + 1) + c)[0].astype(np.int64)
    t = epoch_s(D["ts"])
    order = np.lexsort((t, k))
    ks, ts_ = k[order], t[order]
    new = np.r_[True, (ks[1:] != ks[:-1]) | ((ts_[1:] - ts_[:-1]) > gap_min * 60)]
    cid = np.empty(len(D), dtype=np.int64)
    cid[order] = np.cumsum(new) - 1
    return cid


def case_labels(cid, y):
    """Case-level label: 1 if any member event is positive."""
    return pd.Series(np.asarray(y)).groupby(np.asarray(cid)).max().to_numpy()
