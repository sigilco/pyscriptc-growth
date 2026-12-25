# stainful — behavioral pass (byte-exact SDK generation)

**Verdict**: behavioral pass — `generate` output byte-exact vs oracle (diff -r empty over the full generated SDK tree).
**ROI**: 3.9MB binary vs 3.6MB venv (parity — tiny closure), cold parity 0.95x. The win is single-file distribution, not size or speed.

## Why it matters

The sharpest instance of the .py-as-data gap (divergence 46) in the corpus: stainful's core function
is copying its `runtime/` support modules — all `.py` files — verbatim into generated SDKs. The staged
tree omits them BY DESIGN (data staging copies only non-.py), so generation crashed with
`FileNotFoundError: stainful/runtime` until the vendor workaround (copy the .py data files into
`pyscriptc-data/vtree/` post-compile, no recompile needed). Every .py-as-data consumer validated so
far is a generator/templating tool; this one is pure-play.

## Closure

stainful + jinja2 + markupsafe (pure fallback) + ruamel.yaml — 4 packages, no hard extensions,
entry `stainful.cli:main` behind the tokenize island shim. Compile clean and fast (~1 min).

## Config-shape fidelity note

Wrong configs produce identical errors on both sides (`organization.name is required`), including
the soft-warning stream for unrecognized keys — the diagnostics path is faithful, not just the happy path.
