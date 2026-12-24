# isort spike

Project: timothycrosley/isort - the import sorter. Entry `isort.main:main`.
Closure: tiny - isort + mypy_extensions, BUT isort 9.x ships a
mypyc-compiled acceleration core (.so) with a pure-python fallback.

## Baseline (pip)

| metric | value |
| --- | --- |
| install size | 19 MB venv |
| cold start (`--version-number`) | 132.5 ms median |
| version output | `9.0.2 (compiled yes)` - the acceleration core loads |

## Result (2026-12-24): BYTE-EXACT behavioral validation

The closure compiles end-to-end (3.4 MB binary) and the binary **does
real work correctly**: run against an unsorted python file, the output
is byte-identical to pip isort (imports sorted, blank-line separation,
identical rewrite). First full behavioral validation of a real CLI in
the program - not just startup correctness, actual semantics.

Version output reads `9.0.2 (compiled no)`: the mypyc extension cannot
load (pyscriptc#2510) but the pure-python fallback engages correctly.
This is the important nuance on the extension fence: packages that
ship C acceleration as OPTIONAL degrade gracefully through the island
lane; packages that hard-require it (numpy) fail outright.

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 19 MB | 3.4 MB | 5.7x smaller |
| cold start | 132.5 ms | 85.8 ms | 1.54x faster |
| correctness | reference | byte-exact | - |
| acceleration | compiled yes | compiled no (pure fallback) | degraded |

Outcome: island-lane-success, behavioral. The strongest result in the
program so far: a real developer tool shipping correct behavior from a
single 3.4 MB binary.

Note: importlib.metadata apparently resolves for isort's own version
read - investigate whether the tiny closure lucked out through the
fallback paths or the fence is entry-specific (pre-commit failed here).
