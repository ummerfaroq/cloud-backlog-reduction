# 🛡️ ACFI-BR: Cloud Forensic Backlog Reduction

**How much of a cloud-forensic review backlog can be removed automatically, and with what controlled risk of missing an attack?**

*Close what is safe to close. Escalate what matters. Explain every decision.*

[![tests](https://github.com/ummerfaroq/cloud-backlog-reduction/actions/workflows/tests.yml/badge.svg)](https://github.com/ummerfaroq/cloud-backlog-reduction/actions/workflows/tests.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

<p align="center">
  <img src="assets/dashboard.png" width="100%" alt="ACFI-BR dashboard across the three datasets">
</p>

## 📖 Overview

Security teams collect far more cloud audit events than analysts can review. ACFI-BR studies
**risk-controlled triage** on three real audit datasets (AWS CloudTrail from Stratus Red Team
and flaws.cloud, and the Microsoft 365 Unified Audit Log):

- **Reduce the backlog** without discarding evidence: every event is either auto-closed,
  escalated, or left for review.
- **Control the risk** of auto-closing an attack with conformal prediction, and report every
  miss rate with an exact confidence interval.
- **Stay honest about leakage:** causal features, chronological partitions, and a
  behaviour-only view that cannot echo the labeller.

The pipeline has three stages:

1. **Stage A: case aggregation.** Bursts of events with the same actor, IP, action and status
   are merged into label-preserving cases.
2. **Stage B: conformal triage.** A calibrated risk model plus Mondrian split-conformal
   prediction sorts each event into `AUTO_CLOSE`, `ESCALATE` or `AMBIGUOUS`, with a novelty
   guard so unfamiliar events are never closed.
3. **Stage C: review support.** Ambiguous cases go to semantic clustering (review one exemplar
   per cluster) and an optional, advisory LLM tier.

A discrete-event SOC queue simulation then shows what the reduction means for analyst hours and
attack time-to-triage.

## ✨ Key Features

- **Model zoo:** classic ML, gradient boosting (XGBoost, LightGBM, CatBoost), MLP,
  FT-Transformer, Isolation Forest and a Sigma-style rule baseline, over 3 seeds.
- **Conformal guarantees:** class-conditional split-conformal at event and case level, adaptive
  conformal inference (ACI) driven only by reviewed events and random audits, and rolling-origin
  checks.
- **Explainable auto-closure:** SHAP for every closed event, auditable surrogate rules,
  counterfactuals limited to attacker-controllable features, deletion and ROAR faithfulness
  tests.
- **Robustness:** leave-one-tactic-out, drift, label noise, SigmaHQ rule baseline, evasion tests.
- **Forensic hygiene:** SHA-256 dataset hashing and a chain-of-custody log (NIST SP 800-86).

## 📊 Headline results (v2, test stream, α = 0.05)

| Dataset | Test events | Backlog removed (A+B) | Conformal auto-close | Event miss rate (95 % CI) | Analyst hours |
|---|---:|---:|---:|---|---|
| Stratus (AWS) | 426 | 93.7 % | 89.2 % | 4/45 = 8.9 % (2.5–21.2 %) | 36 → 3 |
| flaws.cloud (AWS) | 177,355 | 80.9 % | 40.0 % | 340/104,591 = 0.33 % (0.29–0.36 %) | 14,780 → 3,317 |
| O365 (M365) | 1,926 | 90.2 % | 48.1 % | 4/744 = 0.54 % (0.15–1.37 %) | 160 → 23 |

Stratus has only 45 test positives, so its interval is wide and its point estimate exceeds the
5 % target. Labels are heuristic operational labels, not analyst ground truth (see
[data/README.md](data/README.md)). The full tables are written by the notebook to
`outputs/.../tables/`.

<p align="center">
  <img src="assets/backlog_funnel.png" width="85%" alt="Review units per stage on the test stream">
</p>

## 🗂️ Repository structure

```
├── notebooks/
│   ├── acfi_br_v1.ipynb            # original study
│   └── acfi_br_v2_revised.ipynb    # revised after peer review (main results)
├── src/acfi_br/                    # reusable core: metrics, conformal, features, cases, queue
├── configs/                        # YAML run configs
├── run.py                          # runs a notebook from a config
├── tests/                          # pytest suite for the package
├── data/                           # dataset instructions (data itself is not committed)
├── docs/experiments.md             # experiment map and v1 → v2 changes
└── assets/                         # figures used in this README
```

## 🚀 Quickstart

### 1. Set up the environment

Conda (recommended):

```bash
conda env create -f environment.yaml
conda activate acfi-br
```

Or pip:

```bash
pip install -r requirements.txt
pip install -e .
```

### 2. Get the data

Download the three datasets into `data/raw/` as described in [data/README.md](data/README.md).

### 3. Run the study

```bash
# smoke test (one seed, capped sizes)
python run.py --config configs/quick.yaml

# full revised study
python run.py --config configs/v2_full.yaml

# original v1 study
python run.py --config configs/v1_full.yaml
```

Figures, tables, `config.json`, `environment.txt` and the executed notebook are written to
the `output_dir` set in the config. For the optional LLM tier, export `ANTHROPIC_API_KEY`
first. Fine-grained settings (α grid, case gap, staffing levels) are in cell **E0.2**.

**On Kaggle:** upload a notebook, attach the three datasets with *+ Add Data*, keep Internet on,
optionally add the `ANTHROPIC_API_KEY` secret and a GPU, then *Run All*.

### 4. Use the package

```python
from acfi_br import conformal_q, conformal_tiers, tier_stats

q0, q1 = conformal_q(p_cal, y_cal, alpha=0.05)     # calibrate on held-out scores
tiers = conformal_tiers(p_test, q0, q1)            # AUTO_CLOSE / AMBIGUOUS / ESCALATE
print(tier_stats(y_test, tiers))                   # backlog removed, miss rate + exact CI
```

Run the tests with `pytest`.

## 📝 Citation

If you use this work, please cite it (GitHub's *Cite this repository* button uses
[CITATION.cff](CITATION.cff)):

```bibtex
@software{acfi_br_2026,
  title   = {{ACFI-BR}: Risk-controlled backlog reduction for cloud forensic audit logs},
  author  = {Farooq, Ummer},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/ummerfaroq/cloud-backlog-reduction}
}
```

## 📃 License

Apache 2.0. See [LICENSE](LICENSE).

## 🙏 Acknowledgements

Datasets from [Invictus IR](https://github.com/invictus-ir) (Stratus Red Team CloudTrail and
O365 audit logs) and the [flaws.cloud](http://flaws.cloud) CloudTrail dataset. Baseline rules
from [SigmaHQ](https://github.com/SigmaHQ/sigma).
