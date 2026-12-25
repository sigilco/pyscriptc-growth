# pip spike

date: 2026-12-25
verdict: island-lane success - shallow behavioral validation (the ecosystem keystone; #2519 third instance)

## what it is

pip itself. fully self-vendored closure (pip._vendor carries all dependencies) - the theoretically cleanest real-application closure in the ecosystem.

## behavioral validation

- `--version` correct modulo path and embedded-interpreter version (correct-by-design)
- `pip list` byte-matching oracle - reads and parses dist-info metadata from its environment correctly. trivially matching content (only pip in the closure) but the metadata machinery itself works

## notes

- staging incomplete again: 74 of 957 files - third #2519 instance, and the stall clearly favors large trees. pip worked anyway because version/list paths read only what staged
- deep validation (install/download workflows) is network+write-semantics gated; the compile-and-launch correctness is the datapoint
- pip as a self-compiled installer is a future marquee shape: a single-binary pip that installs packages is plausibly the most valuable distribution artifact the ecosystem could have


## conversion round (2026-12-25 night): pip install works end-to-end

recompiled against the post-#2520 compiler. THE CORE WORKFLOW RUNS: `pip install --target ... six` downloaded from PyPI over verified HTTPS and installed correctly (six.py + dist-info present, rc=0). pip vendored certifi resolves through the fixed resource reader. this is the env-management class's central tool doing its central job as a compiled single-file binary. verdict upgraded: full behavioral pass incl the install path.


## deep validation (2026-12-25 night)

beyond the install path: `list --format=columns`, `show six`, `--version` all byte-exact vs the oracle. second install test: click 8.5.1 installs cleanly with correct dist-info. pip is a full behavioral pass across the read and write surfaces tested.
