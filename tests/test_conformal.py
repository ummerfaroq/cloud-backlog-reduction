import numpy as np

from acfi_br.conformal import conformal_q, conformal_tiers, online_aci, tier_stats


def _scores(n, rng):
    y = (rng.random(n) < 0.3).astype(int)
    p = np.clip(np.where(y == 1, rng.beta(5, 2, n), rng.beta(2, 5, n)), 0, 1)
    return p, y


def test_miss_rate_is_controlled_on_exchangeable_data():
    rng = np.random.default_rng(1)
    misses = []
    for _ in range(30):
        p_cal, y_cal = _scores(2000, rng)
        p_te, y_te = _scores(4000, rng)
        q0, q1 = conformal_q(p_cal, y_cal, alpha=0.05)
        st = tier_stats(y_te, conformal_tiers(p_te, q0, q1))
        misses.append(st["miss_rate"])
        assert st["auto_close"] > 0.05  # it does remove backlog
    assert np.mean(misses) <= 0.05 + 0.01


def test_tiers_and_novelty_guard():
    p_cal = np.r_[np.full(100, 0.1), np.full(100, 0.9)]
    y_cal = np.r_[np.zeros(100), np.ones(100)].astype(int)
    q0, q1 = conformal_q(p_cal, y_cal, alpha=0.05)
    tiers = conformal_tiers(np.array([0.1, 0.9, 0.5]), q0, q1)
    assert list(tiers) == ["AUTO_CLOSE", "ESCALATE", "AMBIGUOUS"]
    q0n, _ = conformal_q(p_cal, y_cal, alpha=0.05, alpha_benign="none")
    assert np.isinf(q0n)


def test_tier_stats_malicious_columns():
    y = np.array([1, 1, 0, 0])
    l3 = np.array([2, 1, 0, 0])
    tiers = np.array(["AUTO_CLOSE", "ESCALATE", "AUTO_CLOSE", "AMBIGUOUS"])
    st = tier_stats(y, tiers, l3)
    assert st["missed"] == 1 and st["positives"] == 2
    assert st["malicious_missed"] == 1 and st["malicious"] == 1
    assert st["auto_close"] == 0.5


def test_online_aci_runs_and_reports_policies():
    rng = np.random.default_rng(3)
    p_cal, y_cal = _scores(1000, rng)
    p, y = _scores(1500, rng)
    closed, traces, meta = online_aci(p, y, p_cal, y_cal, alpha=0.05, delay=10)
    assert set(closed) == {"static", "ACI (full feedback, oracle)", "ACI (audit 1%)", "ACI (audit 5%)"}
    for k, c in closed.items():
        assert c.shape == p.shape and c.dtype == bool
    assert traces["ACI (audit 5%)"].shape == p.shape
