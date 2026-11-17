import numpy as np
import pandas as pd

from acfi_br.cases import case_labels, session_ids
from acfi_br.config import load_config, to_env
from acfi_br.queue import case_cost, simulate, ttt_stats
from acfi_br.windows import freq_rank, prior_window, sorted_by_group, ua_family, verb_group


def test_prior_window_counts_only_past_events_of_same_group():
    g = np.array([0, 0, 0, 1, 0])
    t = np.array([0.0, 10.0, 100.0, 5.0, 105.0])
    oc = sorted_by_group(g, t)
    out = prior_window(oc, W=20)
    # group 0: t=0 -> 0, t=10 -> 1, t=100 -> 0, t=105 -> 1 ; group 1 -> 0
    assert list(out) == [0, 1, 0, 0, 1]
    w = prior_window(oc, W=1000, weights=np.array([1, 2, 3, 9, 4.0]))
    assert list(w) == [0, 1, 3, 0, 6]


def test_categorical_codes():
    s = pd.Series(["a", "a", "b", "z"])
    assert list(freq_rank(s, fit=pd.Series(["a", "a", "b"]))) == [0, 0, 1, 500]
    assert list(verb_group(pd.Series(["ListBuckets", "DeleteTrail", "ConsoleLogin", "Foo"]))) == [4, 5, 1, 0]
    assert list(ua_family(pd.Series(["", "aws-cli/2.0", "Mozilla/5.0"]))) == [1, 4, 10]


def test_sessionisation_respects_gap_and_key():
    ts = pd.to_datetime(["2024-01-01 00:00", "2024-01-01 00:10", "2024-01-01 01:00", "2024-01-01 00:05"], utc=True)
    D = pd.DataFrame({"ts": ts, "actor": ["u", "u", "u", "v"], "src_ip": "1.1.1.1", "action": "Get", "status": "ok"})
    cid = session_ids(D, gap_min=15)
    assert cid[0] == cid[1] and cid[2] != cid[1] and cid[3] not in (cid[0], cid[2])
    assert list(case_labels(cid, [0, 1, 0, 0])[[cid[0], cid[2]]]) == [1, 0]


def test_queue_priority_and_capacity():
    arr = np.array([0.0, 0.0, 0.0])
    start = simulate(arr, prio=np.array([2, 0, 1]), service=np.array([10.0, 10.0, 10.0]), c=1)
    assert list(start) == [20.0, 0.0, 10.0]
    start2 = simulate(arr, prio=np.array([2, 0, 1]), service=10.0, c=3)
    assert list(start2) == [0.0, 0.0, 0.0]
    assert case_cost(1, 1) == 1.0 and case_cost(8, 3) == 1.0 + 0.75 + 0.5
    assert ttt_stats(np.array([3600.0, np.inf]))["within_1h"] == 0.5


def test_config_to_env(tmp_path):
    f = tmp_path / "c.yaml"
    f.write_text("notebook: v2\nquick: true\nllm_mode: advisory\ninput_dir: data/raw\n")
    env = to_env(load_config(f))
    assert env["ACFI_QUICK"] == "1" and env["ACFI_LLM_MODE"] == "advisory"
    assert env["ACFI_INPUT_DIR"].endswith("data/raw")
