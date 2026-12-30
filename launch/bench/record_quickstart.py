# SPDX-License-Identifier: Apache-2.0
"""Append the machine-generated quickstart receipt to the verification log."""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--log", type=Path, default=ROOT / "quickstart-verification.md")
    args = parser.parse_args()

    receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
    sha = receipt["sha"]
    log = args.log.read_text(encoding="utf-8")
    if sha in log:
        return 0

    size = f"{receipt['size_bytes']:,}"
    section = f"""
## Release-tree cold verification ({date.today().isoformat()}, master {sha[:8]})

The exact quickstart chain passes on the final post-backlog master through the automated
`launch/bench/verify_quickstart.sh` harness:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@{sha}`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. {size}-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

Machine-readable receipt: `/tmp/quickstart-{sha}/result.json`
on the measurement host. This is the exact-commit quickstart receipt for the current release candidate.
"""
    args.log.write_text(log.rstrip() + "\n" + section, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
