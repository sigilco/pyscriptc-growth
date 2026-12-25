# spike: hatch 1.18.2 — 2026-12-24

## baseline vs native

| metric | pip venv | pyscriptc | delta |
|---|---|---|---|
| binary size MB | 112 (venv) | n/a — no native compile | — |
| cold start ms | 92.6 median (20 runs) | n/a | — |
| idle RSS MB | ~20 (`hatch --help`) | n/a | — |

## what compiled / what fenced

Nothing of hatch compiled. The driving script (PEP 723, `dependencies = ["hatch==1.18.2"]`, entry `from hatch.cli import hatch`) compiles its own `main` native, but every hatch module — down to leaf utility modules like `hatch.utils.versions` — demotes to the island lane with one note shape:

```
PS2002 (hatch.cli): hatch.cli is not in the closed import table; it routes to the island lane (requires libpython)
```

No inner fence inside any hatch module is ever reported: the package is pre-classified to the island before per-module analysis. Control probe with `tomli==2.0.1` (trivial pure-python, zero deps) shows the identical note — so this is not hatch-specific: **in the PEP 723 invocation shape, no third-party dependency enters the compile-from-source closure at all**, contradicting the documented behavior in `docs/reference/dependencies.md` ("Declared pure-Python dependencies become compile-from-source roots"). Whether this is a wiring bug, an invocation gap (missing flag/config the docs don't name), or an unfinished piece of the dependency-compile mechanism is a compiler-side question — it is THE blocker for every growth spike, since essentially every real application imports third-party packages.

The island fallback does produce a working ELF (~5 MB, `--emit bin --allow-host-libpython`), but it links the host libpython dynamically and runs hatch through embedded CPython — no compile-native win, distribution story roughly PyInstaller-class.

## ROI for the project

None demonstrable today — no native compile. The distribution-pain premise is real (hatch publishes binary installers itself).

## ROI for pyscriptc

The first-spike finding is larger than hatch: the dependency compile-from-source path does not engage from PEP 723 scripts. Until it does, every spike in the queue will island-route identically and produce no fence data beyond PS2002.

## next steps — project side

n/a — no contact (doesn't compile; per the decision tree, silence).

## next steps — compiler side

- File/verify: why do declared pure-Python dependencies not become compile-from-source roots in the PEP 723 shape? If a flag or config exists, it must be in the docs' compile path; if not, this is the admission gap to close before the growth loop produces fence data.
- Once deps compile, re-spike hatch: expected real fences are pluggy's dynamic plugin loading, importlib.metadata entry-point scanning, and rich/click's dynamic surface.

## correction (same session, later)

The first diagnosis was partly wrong invocation, not pure compiler gap. The working multi-module shape is a program directory with `__main__.py` entry compiled with `pyscriptc compile DIR` - verified with a sibling-package probe compiling and running native. What remains true and blocks hatch: (1) third-party dependencies never enter the compile closure from any invocation shape tried, so the closure must be vendored into the program tree by hand; (2) nothing in the CLI or docs points the natural package+entry-point layout toward the working shape - the failure is a silent island demotion. Corrected details in pyscriptc#2504. The hatch re-spike with a vendored closure (hatch + click + pluggy + packaging + pathspec + platformdirs + rich + tomli + ...) is the next cycle's work - big vendoring job, expected real fences: pluggy dynamic loading, importlib.metadata, click/rich dynamic surface.

## vendored re-spike (same day, second round)

Vendored the full pip closure (41 pure-python wheels unpacked beside `__main__.py`; cffi/cryptography/backports_zstd are compiled extensions in the transitive closure through keyring - themselves a disqualifying-class finding for full-native). The compile never reaches fence inventory: the compiler hard-crashes `KeyError: 'elem'` in `restlower/_asyncio.py` `_task_method` on `import anyio` alone (minimal repro confirmed). Filed as pyscriptc#2505. Until the crash-class issue closes, hatch - and everything async-ecosystem - is blocked before measurement. Spike state: blocked-on-compiler.

## Round 3: the closure compiles end-to-end (2026-12-24, post-#2505-fix)

With the nominal-Task crash fixed (pyscriptc#2507), the vendored closure
compiles end-to-end and RUNS:

| metric | pip baseline | pyscriptc island lane | delta |
| --- | --- | --- | --- |
| install size | 112 MB venv | 10.0 MB binary | 11x smaller |
| cold start (`hatch --version`) | 92.6 ms | 68.5 ms | 1.35x faster |
| RSS peak | 20 MB | 29.2 MB | 1.5x worse |

Honest reading: the entry module island-routes (moduleTopLevel: island,
one top-level fence), so execution is the embedded-CPython lane rather
than native compilation. The win so far is packaging and startup, not
native execution. The fence inventory below names what blocks the native
lane - it is the roadmap input this program exists to collect.

### Fence inventory (compile of the full vendored closure)

**Probe: `import anyio` alone (the dependency of record), `--strict --warn all`:**

| fence | count class | examples |
| --- | --- | --- |
| PS2002 module coverage (dominant) | dozens of modules | `array`, `ast`, `codecs`, `concurrent.futures`, `contextvars`, `ipaddress`, `idna`, `asyncio.base_events` - stdlib modules outside the closed import table island-route wholesale |
| PS0001 typevar shapes | hard error | `coro.aiter.typevar.fields[2].type: unknown type kind 'typevar'` - generics in async iterator signatures are a compiler-hard-error class, not a fence |

Reading: the binding constraint for the async ecosystem is not exotic
constructs - it is the breadth of the closed import table. Every stdlib
module a program transits that the compiler has not migrated pulls the
dependent into the island lane wholesale. anyio alone transits a dozen+
unmigrated stdlib modules. Note also the pytest leak: anyio eagerly
imports its pytest-plugin modules (`_pytest.fixtures` et al), so even
test-free consumers pay that closure.

**Tooling gap found**: the compile report covers only the entry module
(`planeMap` per `__main__`); there is no aggregate per-module fence
census across the closure, and with `--warn all` the island demotions
do not name WHICH construct inside each module fenced. The inventory
above comes from `--strict` refusals, not from a census artifact.
Filed as part of pyscriptc#2504's measurement surface.



## round 4 (2026-12-25): behavioral validation achieved

the original entry baked `sys.argv = ["hatch", "--version"]` - a spike artifact
that made behavioral testing impossible. corrected to argv passthrough and
recompiled: `hatch new proj` scaffolding is byte-identical to the pip oracle
modulo the intended project-name substitution itself (every diff line is the
name string). template rendering, license text, directory structure all correct.
hatch is upgraded from island-run to behavioral pass - the heaviest closure in
the program (41 wheels) validated.
