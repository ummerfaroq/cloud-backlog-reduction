# Data

The study uses three public cloud audit datasets. They are **not** stored in this
repository; download them into `data/raw/` (git-ignored) or attach them as Kaggle inputs.

| # | Dataset | Platform | Events | Source |
|---|---|---|---|---|
| A | Stratus Red Team | AWS CloudTrail | ~2.9 k | [invictus-ir/aws_dataset](https://github.com/invictus-ir/aws_dataset) (cloned automatically if missing) |
| B | flaws.cloud | AWS CloudTrail | ~1.94 M (3.5 years) | Kaggle: `nobukim/aws-cloudtrails-dataset-from-flaws-cloud` |
| C | Microsoft 365 Unified Audit Log | M365 / Entra ID | ~9.6 k | [invictus-ir/o365_dataset](https://github.com/invictus-ir/o365_dataset) (`auditrecords.csv`, CC BY 4.0) |

```
data/raw/
├── aws_dataset/          # Stratus Red Team CloudTrail JSON
├── flaws_cloudtrail/     # flaws.cloud CloudTrail logs
└── o365/auditrecords.csv
```

The loaders search `input_dir` recursively and match files by content, so folder
names are flexible. Every dataset is hashed (SHA-256) on load and logged in the
chain-of-custody table.

## Labels

Labels are **heuristic operational labels** from rule-based labellers (Stratus TTP /
user-agent rules, flaws.cloud three-tier rules, O365 MITRE-aligned rules), not
analyst ground truth. An event *needs review* if it is labelled Suspicious or
Malicious. The v2 notebook uses causal (prior-only) labels by default and can export
a stratified sample for two independent annotators (block E0.9); attach the filled
file as `*annotation*adjudicat*.csv` to evaluate against adjudicated labels (E16).
