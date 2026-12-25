# pipx round 2 — CONVERTED

**Verdict**: behavioral pass — `pipx install pycowsay` end-to-end: isolated venv creation, pip
install into it, app exposure, the installed app runs correctly, `pipx list` renders correct
metadata (venvs, apps, python version).

## The compile-side lesson

pipx5 vs pipx4: identical vtree, identical compiler — the only difference was the entry shim.
Without the tokenize preamble the entry is native-eligible, the compiler deep-analyzes the
closure, and pip's vendored `pip._internal.metadata._json` crashes lowering with
"PS0001: expression needs a span" (#2516 family). With the shim the entry island-routes and the
same closure compiles clean. The shim is not optional for closures vendoring pip.

## Chain exercised

venv creation via virtualenv emulation, pip runner-script re-exec emulation, venv prefix
rebasing — the same arc as hatch round 3, plus pipx's shared-libs resolution.
