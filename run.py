"""Run an ACFI-BR study notebook from a YAML config.

    python run.py --config configs/v2_full.yaml
    python run.py --config configs/quick.yaml --notebook v1

The notebook is executed headless with nbconvert. Its settings come from the
config (mapped to the notebook's ``ACFI_*`` environment variables). The executed
copy, with every figure and table, is written next to the outputs.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from acfi_br.config import NOTEBOOKS, load_config, to_env  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="YAML file in configs/")
    ap.add_argument("--notebook", choices=sorted(NOTEBOOKS), help="override the notebook named in the config")
    ap.add_argument("--dry-run", action="store_true", help="print the command and environment, do not run")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    nb_key = args.notebook or cfg.get("notebook", "v2")
    nb = ROOT / NOTEBOOKS[nb_key]
    env = to_env(cfg)
    out_dir = Path(env.get("ACFI_OUTPUT_DIR", ROOT / "acfi_working"))
    out_dir.mkdir(parents=True, exist_ok=True)
    env.setdefault("ACFI_OUTPUT_DIR", str(out_dir))

    cmd = [
        sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", str(nb),
        "--output", f"executed_{nb.stem}.ipynb", "--output-dir", str(out_dir),
        f"--ExecutePreprocessor.timeout={int(cfg.get('timeout', -1))}",
    ]
    print("notebook :", nb.relative_to(ROOT))
    for k, v in sorted(env.items()):
        print(f"  {k}={v}")
    if args.dry_run:
        print(" ".join(cmd))
        return 0
    return subprocess.call(cmd, env={**os.environ, **env}, cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
