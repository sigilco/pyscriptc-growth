# cold quickstart verification (workstream 8 evidence, running log)

## 2026-12-25 — pip-installed v0.13.1 on the benchmark box (not yet a clean machine)

- `uv pip install pyscriptc` → `python -m pyscriptc --version` answers 0.13.1.
- compile of a hello-world program dir with `--embed-python bundle --onefile --strip-runtime`
  succeeds end-to-end in one command. 14MB binary, correct output, relocatable.
- NOTE the compile emits a deprecation hint: "`compile` is deprecated; `build <file>` carries
  the same pipeline". the launch content must use whichever spelling v0.14.0 canonizes -
  check at release cut.

## artifact found: no-HOME environments refuse to run

`env -i ./binary` dies with `onefile: no HOME and no PYSC_ONEFILE_CACHE`. the extraction
cache location resolution requires HOME; bare containers and minimal-service environments
(systemd services without home, some distroless images) hit this on first run. mitigations
that work today: PYSC_ONEFILE_CACHE env var. OPEN QUESTION for the compiler line: fall back
to TMPDIR or /tmp when HOME is absent rather than refusing - file as an issue if not already
tracked. launch-content impact: the quickstart for docker users must mention the cache var
or the fix must land before 01-06.

## Cold-machine verification (docker, 2026-12-25)

Clean-container harness: `python:X-slim` + `pip install pyscriptc==0.13.1` + compile hello-world + run. Findings:

1. **python:3.13 host: compile FAILS** — filed as [#2546](https://github.com/sigilco/pyscriptc/issues/2546). The embedded 3.14 stdlib is bytecompiled with the host interpreter; t-string syntax in annotationlib kills the compile on any host below 3.14, and `requires-python = ">=3.11"` means pip installs there happily. **Launch quickstart readers on non-3.14 pythons hit this as their first experience — the top cold-start hazard found so far.**
2. `--emit bin` is required in the spelling — without it the compile stops at LLVM IR (a `.ll` text file at the `-o` path, no error). Launch content must carry the exact validated command.
3. Output naming: with `--onefile` the artifact lands at `<output>.onefile` (the suffix IS appended even when `-o` is explicit); without onefile, `<output>` is the bundle directory. Correction of an earlier wrong note in this log.
4. ssh-audit proper-shape onefile validated end-to-end meanwhile: byte-exact 70/70-line live audit of github.com vs the pip oracle, runs under `env -i` post-#2544, 31MB (carries pip in the vtree — the closure vendoring predates the narrow-staging practice).


## Cold end-to-end VERIFIED (2026-12-25, python:3.14 full image)

The full chain works on a clean machine whose only deviation from a reader laptop is docker:
`pip install pyscriptc==0.13.1` → compile hello-world → **13.9MB hello.onefile** → copied into
`debian:bookworm-slim` (NO python, NO pip, NO venv) → runs correct output, rc=0.

Caveats the quickstart must carry:
- **python 3.14 host required** (#2546; 3.13-slim dies mid-compile). Full `python:3.14` image works.
- **slim images lack cc** — onefile needs a C compiler on PATH to build the stub. Error message is
  clean, but the quickstart should say "a system C compiler" in requirements.
- **env -i / minimal systemd environments refuse on v0.13.x** (#2543) — fixed in #2544, unreleased.
  Hard evidence the launch release must carry the island line, not v0.13.1 as-is.
- `uv tool install pyscriptc` verified working (uv picks the 3.14 interpreter on a 3.14 host; the
  shim lands in ~/.local/bin which needs PATH on some machines — uv prints its own hint). Caveat
  stands: on machines where uv resolves a <3.14 python the compile hits #2546.

## #2546 properly fixed (2026-12-25, PR #2551)

The bytecompile now runs through the pack's own CPython — validated in the exact failure
container: python:3.13 + pip install of the branch compiles hello-world to a working 14MB
onefile. **The python-3.14-host caveat evaporates for the quickstart once #2551 merges**;
`pip install pyscriptc` on any python >= 3.11 compiles working binaries. The landing install
line no longer needs the version pin.

## Console-script adoption shapes (2026-12-25 evening)

Validated on master pre-release, `--embed-python bundle --onefile --strip-runtime`:

| shape | entry | result |
| --- | --- | --- |
| package layout (`pkg/pkg/main.py`, script `pkg.main:main`) | console script | byte-correct, deps in-payload |
| src layout (`pkg/src/pkg/main.py`) | console script | byte-correct, deps in-payload |
| program directory (`__main__.py`) | module body | byte-correct, deps in-payload |
| bare flat layout (`main.py` at root, no package dir) | console script | DEAD BINARY - #2554 |

The quickstart and the Action's examples should use the package or src
layout - the shapes real projects carry. The bare-flat failure is silent
(rc=0, 2ms, no output); until #2554 lands a guard, anyone hand-writing a
minimal repro hits it. The shortest honest quickstart is therefore a
package-layout project, not a bare file.
