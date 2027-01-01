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

Caveats the quickstart must carry against the launch release (master `92aab62c`):
- **any python >= 3.11 host works** — #2551 is merged, so the 3.13/3.14 mismatch no longer applies.
- **slim images lack cc** — onefile needs a C compiler on PATH to build the stub. Error message is
  clean, but the quickstart should say "a system C compiler" in requirements.
- **env -i / minimal systemd environments work on the launch tree** (#2543 fixed by merged #2544).
  v0.13.1 as published does not carry that fix, which is hard evidence the launch release must be cut.
- `uv tool install pyscriptc` verified working (the shim lands in ~/.local/bin which needs PATH on
  some machines — uv prints its own hint).

## #2546 properly fixed and merged (2026-12-25, PR #2551)

The bytecompile now runs through the pack's own CPython — validated in the exact failure
container: python:3.13 + pip install of the branch compiles hello-world to a working 14MB
onefile. **The python-3.14-host caveat is gone for the quickstart**; `pip install pyscriptc`
on any python >= 3.11 compiles working binaries. The landing install line does not need a
version pin.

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

## Release-tree cold verification (2026-12-25, master 92aab62c)

The exact quickstart chain now passes on the post-merge release tree:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@92aab62cc37d4cda181c51f644635cfb4b49f913`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14MB `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This closes the cold-start hazards for the launch quickstart: the host-python caveat (#2546) and the HOME-less runtime caveat (#2543) are both gone on the release tree.


## Slim-container toolchain gap reproduced and patched (2026-12-29)

A fresh `python:3.13-slim` container still failed current master `e6e48403` after the #2546 fix because `onefile` required a system `cc` plus zlib development files even though the wheel already carried `ziglang`. Filed as pyscriptc #2718. The branch behind pyscriptc PR #2719 was installed from source into the same clean container shape and completed `pip install` -> `build` -> `hello.onefile` -> correct output with no system compiler or zlib development files. If #2719 merges green, the quickstart no longer needs a "system C compiler" requirement for the validated Linux wheel path; it only needs the normal pyscriptc install.

## Release-tree cold verification (2026-12-25, master 570e3094)

The exact quickstart chain passes on the post-#2563 release commit:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@570e3094d29c3d55ef1db1d8880e769fd5a25896`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,028,456-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This refresh matters because #2560 changed the compiler's standalone payload and #2563 repaired the release artifact verification path. The exact-commit rehearsal for this SHA is fully green: https://github.com/sigilco/pyscriptc/actions/runs/51857666594

## Release-tree cold verification (2026-12-26, master 1da7d40)

The exact quickstart chain passes on the final launch-candidate commit:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@1da7d40e9bce15cb68fd5bdb57dc06002eb13183`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,028,476-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This is the final quickstart evidence for the original v0.13.2 candidate after the #2580/#2582 correctness train.

## Release-tree cold verification (2026-12-26, master e7ca2d51)

The exact quickstart chain passes on the owner-approved post-#2577/#2578 master:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@e7ca2d51e85e742a5fbe91f8b5f9eeb7f8d2465f`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,028,426-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This refreshes quickstart evidence for the v0.13.2 candidate after the owner-approved regex/hash and bool-ABI correctness merges.

## Release-tree cold verification (2026-12-28, master e6e48403)

The exact quickstart chain passes on current master after the browser-wasm library merge:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@e6e484038782f9fca3483cea75514e99e220a19d`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,028,462-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This refreshes quickstart evidence for the current v0.13.2 candidate. The matching exact-commit release rehearsal completed green as run `52199470123`: https://github.com/sigilco/pyscriptc/actions/runs/52199470123.

## Published compiler binary verification (2026-12-29, v0.13.1 linux x86-64)

The published GitHub release compiler binary was tested inside a clean `ubuntu:24.04` container with no Python or pip installation. With only the binary, a mounted zig 0.16 toolchain and a writable scratch home:

1. `pyscriptc --version` printed `pyscriptc 0.13.1 (targets CPython 3.14)`.
2. `pyscriptc compile hello.py --emit bin -o hello` exited 0 for the README hello-world shape.
3. the resulting 2.7 MB native `hello` binary printed `hello from a native binary` with rc=0.

This validates the compiler binary's happy path on a supported glibc. The same binary correctly fails on Ubuntu 22.04's glibc 2.35 because the release workflow intentionally builds on ubuntu-24.04; the tap formula now refuses that unsupported floor instead of installing a non-runnable binary.

## Release-tree cold verification (2026-12-30, master 5a5dcd46)

The exact quickstart chain passes on current master after the union-lane merge:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@5a5dcd46f0273b87c89171b936093ce0fe4dfb80`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,089-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0 in both containers

This is an intermediate freshness check only. The launch evidence still must be regenerated on the final merge-wave commit before the rc.

## Release-tree cold verification (2026-12-30, master 69659edf)

The exact quickstart chain passes on current master after the class-dispatch and refinement-proof merges:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@69659edf6f3d94cc9ba0a7b3f5044f249ae24813`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,000-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This is an intermediate freshness check only. The launch evidence still must be regenerated on the final merge-wave commit before the rc.

## Release-tree cold verification (2026-12-30, master ae70cbb0)

The exact quickstart chain passes on current master after the async-bridge merge:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@ae70cbb0a2ede173d5f309eeaebd01f3892d180b`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,021-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

This is an intermediate freshness check only. The launch evidence still must be regenerated on the final merge-wave commit before the rc.

## Release-tree cold verification (2026-12-30, master ed363afc)

The exact quickstart chain passes on the final post-backlog master through the automated
`launch/bench/verify_quickstart.sh` harness:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@ed363afcff0d5163d5a2c33535321da00fdccc5c`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,021-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

Machine-readable receipt: `/tmp/quickstart-ed363afcff0d5163d5a2c33535321da00fdccc5c/result.json`
on the measurement host. The receipt shape is generated fresh by the harness for every future
exact-commit refresh.

## Release-tree cold verification (2026-12-30, master d6a1a0aa)

The exact quickstart chain passes on the final post-backlog master through the automated
`launch/bench/verify_quickstart.sh` harness:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,021-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

Machine-readable receipt: `/tmp/quickstart-d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96/result.json`
on the measurement host. This is the final exact-commit quickstart receipt unless another
launch-blocking merge lands before the rc.

## Release-tree cold verification (2026-12-30, master 1039d876)

The exact quickstart chain passes on the final post-backlog master through the automated
`launch/bench/verify_quickstart.sh` harness:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,021-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

Machine-readable receipt: `/tmp/quickstart-1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa/result.json`
on the measurement host. This is the exact-commit quickstart receipt for the current release candidate.

## Release-tree cold verification (2027-01-01, master 3adfea00)

The exact quickstart chain passes on the final post-backlog master through the automated
`launch/bench/verify_quickstart.sh` harness:

1. clean `python:3.13` container, `pip install git+https://github.com/sigilco/pyscriptc.git@3adfea00aeb1f0fbf35469f7e53a978b4a46d0b9`
2. `python -m pyscriptc build app.py --skip-check --emit bin -o hello --embed-python bundle --onefile --strip-runtime`
3. 14,051,021-byte `hello.onefile` produced successfully on the 3.13 host
4. binary copied into `debian:bookworm-slim` with no python, pip, or venv: correct output, rc=0
5. the same binary under `env -i`: correct output, rc=0

Machine-readable receipt: `/tmp/quickstart-3adfea00aeb1f0fbf35469f7e53a978b4a46d0b9/result.json`
on the measurement host. This is the exact-commit quickstart receipt for the current release candidate.
