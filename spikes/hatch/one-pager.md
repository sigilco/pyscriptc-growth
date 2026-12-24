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
