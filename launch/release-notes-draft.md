# Release notes draft — v0.13.2 (or whatever the cut is numbered)

*Drafted 2026-12-26 against master `1da7d40` after the island-line train and release-binary packaging fix merged.
Regenerate the commit list at cut time.*

## Headline

This release carries the island-lane distribution arc: real-world Python programs — fastapi +
pydantic v2, yt-dlp, the openai/anthropic SDKs, the django/pallets stack, tox/nox/hatch/pipx —
package as single-file binaries that run with no python on the target machine and never unpack
themselves to a temp dir per launch. 100+ real programs byte-compared against CPython
(stdout, stderr, exit codes, error paths) in the public validation corpus:
https://github.com/sigilco/pyscriptc-growth

## The distribution arc (island lane)

- **`--force-island`** (#2539): route the whole program to embedded CPython, skipping
  compile-native analysis — the coverage lane for real-world closures. Compile time collapses
  too since the catalog+lowering passes skip.
- **Payload `.py` staging** (#2531): submodule enumeration, `.py`-as-data consumers
  (virtualenv's `activate_this.py` class), and `inspect.getsource` all work in payloads.
- **Frozen-interpreter emulation** (#2521): `-m`/`-c`/script-path/stdin shapes, venv prefix
  rebasing, SIGPIPE fidelity, extensionless payload scripts — tox/nox/hatch/pipx/pipenv run
  their core workflows as single-file binaries.
- **Resource staging** (#2520, #2525): `importlib.resources` reads package data in payloads,
  including plane-split group closures.
- **`stderr=STDOUT` subprocess shape** (#2532): the boot rewire no longer leaves
  `sys.__stdout__` pointing at a detached husk.
- **Vendored closures satisfy themselves** (#2545): the host scan no longer stages — or
  hard-refuses on — the compiler host's same-named distributions over vendored units.
  Ends scan-junk payload corruption and the `--bundle-exclude` whack-a-mole.
- **HOME-less environments** (#2544): onefile binaries fall back through TMPDIR to a per-uid
  cache root — bare containers, systemd units, distroless deploys work.
- **Host python decoupled** (#2551): the stdlib is bytecompiled through the runtime pack's own
  CPython, so `pip install pyscriptc` on any supported python >= 3.11 compiles working binaries;
  cross-compile mismatches refuse early with PS4303 instead of dying inside annotationlib.
- **Standalone compiler payload complete** (#2560): the release binary now carries the owned
  hash family's vendored C inputs alongside the runtime, fixing the every-platform release
  smoke failure found by the v0.13.2 rehearsal.
- **Release prebuilt builder self-contained** (#2563): the wheel/prebuilt harvest path resolves
  the compiler's zig shim instead of requiring a host `zig` executable, so the exact-commit
  release matrix verifies without host toolchain leakage.
- **GitHub Action** (#2542): `uses: sigilco/pyscriptc@<tag>` compiles a target and artifacts
  the binary in CI with one line.
- **Bundle exclusion is transitive** (#2529): `--bundle-exclude` prunes the requirement walk,
  so excluding a distribution no longer leaves its orphaned dependencies in the payload.
- **Real-application correctness train** (#2564 #2566 #2567 #2570 #2571 #2572 #2574 #2580
  #2582): flat console scripts, package/module import precedence, dynamic non-identifier module
  names, package dunder imports, argv[0], declared pure-wheel dependency closure, guarded optional
  stdlib imports, static `sys.platform` shim branches, missing binary artifacts, and bundle-output
  dependency staging fix the behaviors and artifact contracts exercised by the launch corpus.
- **WASI invocation discoverable** (#2579): `build --help` and getting-started now carry the exact
  wasm32 WASI target spellings, the required `--emit bin`, the wasmtime invocation, and the
  native-only/browser boundary.

## Native lane increments

- sys.getrefcount lowering (#2486); enum member `.value` through variables (#2475);
  dataclasses.asdict static unroll (#2492); bytearray kind slice 1 + split/rsplit (#2489 #2498);
  KMP substring scans — the quadratic find/count exposure closes (#2476 #2478);
  list concat/repeat counted in the mir lane — the 449MB leak closes (#2499);
  utf8 scan word-at-a-time, 8x on concat-heavy loops (#2506);
  owned hash family — blake2/sha3, 12x streaming (#2414);
  container slot sizing refuses instead of crashing (#2534);
  mixed positional/keyword spread `super()` calls refuse instead of miscompiling (#2561);
  Task-class asyncio collision fix (#2507).
- Packaging: prebuilt runtime object tier — first-compile cold cost gone (#2474);
  `--emit lib` desktop lane, libpyscriptc.a host+cross (#2382);
  cached native driver opt-in (#2495).
- CLI: per-diagnostic `--warn` selectivity (#2479), so projects can silence one
  warning family without losing the rest.
- Sandboxing: compile-time permission policy, layer 1 (#2497); position doc (#2494).

## Upgrade notes

- The prebuilt Linux release binaries are built on ubuntu-24.04. Older glibc hosts can refuse
  them before `main` (ubuntu-22.04 measurably does); use the PyPI wheel on those hosts. The
  compiler still needs `clang` or `zig` on PATH to link programs.
- `compile` emits a deprecation note pointing at `build <file>`; both spellings work in this
  release.
- The compile host no longer needs to match the embedded pack's python minor for same-platform
  compiles: bytecompilation runs through the pack's own interpreter (#2551). Cross-compile packs
  that cannot execute on the host still use the guarded host path.
