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
