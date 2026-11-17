"""ACFI-BR: risk-controlled backlog reduction for cloud forensic audit logs.

The reusable core of the study notebooks (``notebooks/``), packaged so it can be
imported, tested and reused outside Kaggle:

* :mod:`acfi_br.windows`   - causal (prior-only) streaming-window features
* :mod:`acfi_br.metrics`   - backlog metrics, exact binomial CIs, block bootstrap
* :mod:`acfi_br.conformal` - Mondrian split-conformal triage and adaptive conformal inference
* :mod:`acfi_br.cases`     - label-preserving case aggregation (sessionisation)
* :mod:`acfi_br.queue`     - multi-analyst priority-queue SOC simulator
* :mod:`acfi_br.config`    - YAML experiment configs -> notebook environment
"""

__version__ = "2.0.0"

from .metrics import (  # noqa: F401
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
from .conformal import conformal_q, conformal_tiers, online_aci, tier_stats  # noqa: F401
from .cases import session_ids  # noqa: F401
