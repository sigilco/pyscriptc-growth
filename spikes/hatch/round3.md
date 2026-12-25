# hatch round 3 — CONVERTED: the env-management class is closed

**Verdict**: behavioral pass — `hatch run python -c ...` executes end-to-end inside a hatch-created
virtualenv, correct output, rc=0. `hatch env show` renders correct tables; venv pip list correct.

## The emulation chain this exercises (all closed in PR #2521)

1. hatch spawns virtualenv in-process to create the venv — `binary -m virtualenv` emulation
2. virtualenv seeds the venv with sys.executable (the binary) as venv/bin/python — symlink
3. hatch probes the environment with `python -W ignore -` — stdin-script emulation
4. hatch installs build deps via pip subprocesses re-execing `sys.executable <pip>/__pip-runner__.py`
   — script-path emulation degrading through module mapping (the runner file itself is absent
   from the staged tree since data staging omits .py)
5. the venv python resolves sys.prefix to the venv (not the compile-time base python) via
   /proc/self/cmdline — pip installs land in the venv, PEP 668 does not fire
6. `pip install -e .` inside the venv completes a full hatchling build isolation cycle: rc=0,
   "Successfully installed hatchtest-0.1.0"

## Platform limitation

prefix rebasing reads /proc/self/cmdline — linux-only. The cross-platform answer is argv[0]
capture in the C boot layer, noted as follow-up design work in the PR.
