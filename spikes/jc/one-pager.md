# jc spike

Project: kellyjonbrazil/jc - CLI tool converting command outputs to JSON.
Entry `jc.cli:main`. Closure: jc + pygments + ruamel.yaml + xmltodict,
all pure-python. 32 MB venv, 39.8 ms cold pip baseline (jc is a thin
wrapper - unusually fast startup already).

## Result (2026-12-24): island-lane success, behavioral

Compiles end-to-end (7.0 MB binary) and does real work correctly:
`/etc/passwd`-shape input through `--passwd` produces correct structured
JSON, `--ls` output matches the oracle modulo directory-state noise,
`--version` correct. Second behavioral validation in the program after
isort.

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 32 MB | 7.0 MB | 4.6x smaller |
| cold start | 39.8 ms | 42.4 ms | parity (0.94x) |
| RSS peak | (thin) | 22.9 MB | - |
| correctness | reference | correct parse output | - |

Cold-start parity rather than a win: pip-jc is already near bare-interpreter
startup, so there is little interpreter-boot overhead left to remove.
The win is packaging (4.6x smaller single file) not latency.

Outcome: island-lane-success-behavioral.
