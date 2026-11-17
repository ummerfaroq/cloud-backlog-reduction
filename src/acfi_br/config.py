"""Experiment configs.

The notebooks read their run-level settings from ``ACFI_*`` environment
variables (cell E0.2). A YAML config maps onto those variables so every run is
described by one file in ``configs/``.
"""

from pathlib import Path

import yaml

# YAML key -> environment variable read by the notebooks
ENV_KEYS = {
    "input_dir": "ACFI_INPUT_DIR",
    "output_dir": "ACFI_OUTPUT_DIR",
    "quick": "ACFI_QUICK",
    "llm_mode": "ACFI_LLM_MODE",
    "pin_versions": "ACFI_PIN",
}

NOTEBOOKS = {
    "v1": "notebooks/acfi_br_v1.ipynb",
    "v2": "notebooks/acfi_br_v2_revised.ipynb",
}


def load_config(path):
    with open(path) as fh:
        cfg = yaml.safe_load(fh) or {}
    unknown = set(cfg) - set(ENV_KEYS) - {"notebook", "timeout"}
    if unknown:
        raise ValueError(f"Unknown config keys in {path}: {sorted(unknown)}")
    if cfg.get("notebook", "v2") not in NOTEBOOKS:
        raise ValueError(f"notebook must be one of {sorted(NOTEBOOKS)}")
    return cfg


def to_env(cfg):
    """Environment variables for a config (booleans become '1' / '0')."""
    env = {}
    for key, var in ENV_KEYS.items():
        if key not in cfg or cfg[key] is None:
            continue
        val = cfg[key]
        if isinstance(val, bool):
            val = "1" if val else "0"
        elif key in ("input_dir", "output_dir"):
            val = str(Path(val).expanduser().resolve())
        env[var] = str(val)
    return env
