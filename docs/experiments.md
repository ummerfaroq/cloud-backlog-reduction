# Experiment map

Both notebooks share the same block numbering. v2 adds the blocks marked **(v2)**.

| Block | Experiment | Question it answers | Techniques |
|---|---|---|---|
| E0 | Ingestion, labelling, harmonised schema, chain of custody | One pipeline for AWS and M365 | SHA-256 evidence hashing (NIST SP 800-86) |
| E0.8b–E0.9 **(v2)** | Dataset characterisation, de-duplication audit, causal vs retrospective labels, two-annotator export | Is the ground truth leaking or circular? | causal relabelling, Cohen's κ |
| E1 | Backlog anatomy | Why is there a backlog? Volume, label mix, burstiness | EDA |
| E2 | Causal feature engineering + feature views | Features available at event time only | streaming window aggregates, FULL / NO-TEXT / BEHAVIOUR-ONLY views |
| E2.3 **(v2)** | Five chronological partitions | No selection or calibration leakage | train · select · iso · cal · test, defined on time |
| E3 | Model zoo × 3 seeds | Which scorer orders the queue best | LogReg, RF, ExtraTrees, HistGB, XGBoost, LightGBM, CatBoost, MLP, FT-Transformer, Isolation Forest, Sigma-style rule, soft-vote ensemble |
| E4 | Effort-recall curves | Backlog removed at 90 / 95 / 99 % recall with deployable thresholds | gain charts, case- and time-block bootstrap CIs |
| E5 | Calibration + cost-sensitive thresholds | Can scores be trusted as probabilities? | isotonic, ECE, expected-cost curves |
| E6 | Conformal triage | Auto-close with a controlled miss rate | Mondrian split-conformal, Clopper–Pearson CIs, selective prediction |
| E6.5 | Drift-aware conformal | Does the bound survive drift? | ACI fed by reviewed events + random audits **(v2)** |
| E6.6–E6.7 **(v2)** | Novelty-guard ablation, calibration contamination, rolling origin | Is the bound respected in every window? | |
| E7 | Stage A case aggregation | Label-preserving reduction by sessionisation | case-level conformal **(v2)** |
| E8 | Stage C semantic clustering | Review one exemplar per cluster | MiniLM / LSA, DeepCASE-style baseline **(v2)** |
| E9 | LLM tier on the ambiguous band | Can an LLM resolve what ML is unsure about? | Claude structured verdicts, injection hygiene, calibrated gate and injection probes **(v2)** |
| E10 | SOC queue simulation | Backlog and attack time-to-triage under staffing levels | multi-analyst priority queue, re-opened cases, office hours **(v2)** |
| E11 | Explainable AI | Why was an event auto-closed? Is the explanation faithful? | SHAP, surrogate rules, counterfactuals, deletion test, ROAR **(v2)** |
| E12 | Robustness and construct validity | Leakage, split protocol, unseen tactics, drift, label noise | LOTO, PSI, SigmaHQ baseline and evasion test **(v2)** |
| E13 | Active learning | How many labels are needed? | uncertainty sampling (simulated oracle) |
| E14 | Cross-dataset synthesis | Workload by stage, end-to-end miss, dashboard | |
| E15 | Paper state export | Regenerate every figure | `state.pkl` |
| E16 **(v2)** | Independent annotation | Results against adjudicated labels | |

## Changes from v1 to v2

v2 was revised in response to two referee reports. The response map is the first
cell of `notebooks/acfi_br_v2_revised.ipynb` and is also exported as
`tables/T00_response_to_reviewers.csv`. In short:

* **Ground truth:** causal relabelling (prior-only aggregates), malicious-only results, two-annotator workflow.
* **Leakage:** five chronological partitions on the time axis; encoders fit on train only.
* **Guarantee wording:** class-conditional, event- or case-level, finite-sample under exchangeability, with exact CIs and dependence-aware bootstrap.
* **Units:** case-level conformal alongside event-level.
* **ACI:** only reviewed events plus a random audit sample of closures feed the adaptation.
* **LLM:** advisory by default; it can close only through a calibrated gate.
* **Queue model:** re-opened cases, size-dependent case cost, 1/3/5 analysts, log-normal service, office hours.
* **Baselines:** SigmaHQ rules, DeepCASE-style clustering, FT-Transformer with early stopping.
* **XAI:** an explanation for every auto-closure, attacker-controllable counterfactuals, ROAR.
