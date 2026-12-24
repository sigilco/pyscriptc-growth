# pipx spike

Project: pypa/pipx - the python application installer. Entry `pipx.main:cli`.
Closure: pure-python and tiny (argcomplete, click, filelock, packaging,
platformdirs, userpath). 23 MB venv, 261.9 ms cold pip baseline.

## Result (2026-12-24): blocked-on-compiler

The compile hard-fails before producing a binary:

```
PS0001: duplicate function __init__.geteuid
```

platformdirs 4.16's `_runtime.py` carries the universal platform-shim
idiom: `def geteuid` inside `if sys.platform == "win32"` and
`from os import geteuid` in the else-branch. The IR validation reads
both as live definitions and aborts - even without --strict, so the
graceful island fallback never engages. Filed as pyscriptc#2511.

platformdirs is nearly ubiquitous (virtualenv, hatch, black, pipx all
transit it), so this single refusal gates a large fraction of the
queue's compile attempts. Version-sensitive: hatch's spike vendored an
older platformdirs without the shim module and compiled clean.

Outcome: blocked-on-compiler. No baseline numbers meaningful beyond the
pip reference.
