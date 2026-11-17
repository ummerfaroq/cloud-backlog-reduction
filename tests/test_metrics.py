import numpy as np
import pytest

from acfi_br.metrics import (
    auc_er,
    block_bootstrap,
    clopper_pearson,
    ece,
    effort_recall,
    fmt_rate,
    thr_for_recall,
    wr_at,
    wr_oracle,
)


def test_clopper_pearson_edges_and_known_value():
    assert all(np.isnan(clopper_pearson(0, 0)))
    lo, hi = clopper_pearson(0, 10)
    assert lo == 0.0 and 0.30 < hi < 0.31  # 1 - 0.025**(1/10)
    lo, hi = clopper_pearson(10, 10)
    assert hi == 1.0 and 0.69 < lo < 0.70
    lo, hi = clopper_pearson(4, 45)
    assert lo == pytest.approx(0.0248, abs=1e-4) and hi == pytest.approx(0.2122, abs=1e-4)


def test_fmt_rate():
    assert fmt_rate(4, 45).startswith("8.89% (4/45; 95% CI 2.48–21.22%")


def test_effort_recall_perfect_and_random():
    y = np.array([1, 1, 0, 0, 0, 0, 0, 0, 0, 0])
    perfect = np.linspace(1, 0, 10)
    eff, rec = effort_recall(y, perfect)
    assert rec[1] == 1.0 and eff[-1] == 1.0
    assert auc_er(y, perfect) > 0.89
    assert auc_er(y, -perfect) < 0.2


def test_threshold_reaches_target_recall():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 2000)
    s = y * 0.5 + rng.random(2000) * 0.7
    for R in (0.9, 0.95, 0.99):
        thr = thr_for_recall(y, s, R)
        wr, rec = wr_at(y, s, thr)
        assert rec >= R
        assert 0 <= wr <= 1
    assert wr_oracle(y, s, 0.9) >= wr_at(y, s, thr_for_recall(y, s, 0.9))[0] - 1e-9


def test_ece_is_zero_for_calibrated_bins():
    p = np.array([0.0] * 50 + [1.0] * 50)
    y = np.array([0] * 50 + [1] * 50)
    assert ece(y, p) == pytest.approx(0.0)


def test_block_bootstrap_resamples_whole_units():
    units = np.repeat(np.arange(5), 4)
    vals = np.repeat(np.arange(5), 4).astype(float)
    samples, n_units = block_bootstrap(lambda idx: (len(idx), vals[idx].std()), units, B=50)
    assert n_units == 5
    assert np.all(samples[:, 0] == 20)  # 5 units x 4 events each time
