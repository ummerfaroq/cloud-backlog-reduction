"""Small shared helpers."""

import numpy as np
import pandas as pd


def epoch_s(ts):
    """Seconds since the Unix epoch for a tz-aware datetime Series.

    Independent of the datetime64 unit (ns in pandas 2.x, us/ms possible in pandas 3).
    """
    return ((ts - pd.Timestamp("1970-01-01", tz="UTC")) / pd.Timedelta(seconds=1)).to_numpy(dtype=np.float64)
