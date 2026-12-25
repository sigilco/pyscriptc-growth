# dotdrop spike one-pager

- project: deadc0de6/dotdrop
- closure: dotdrop 1.18.1 + docopt-ng, jinja2, ruamel.yaml, python-magic, requests family - pure python (python-magic is ctypes not extension)
- outcome: runtime-fenced - resource fence startup-critical

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | ~25MB venv | 4.69MB single file | ~5x smaller |
| cold start (--version, median) | 191.1ms pip | not measurable (fence) | - |

## what happened

compiles clean (4.7MB binary, no vendor patching needed beyond nothing), starts,
but EVERY command dies with `FileNotFoundError: Can't open orphan path` - because
dotdrop reads its ascii banner from package data at startup. even `dotdrop files`
(pure config logic) never runs: the banner print precedes everything.

census value: the resource fence is not a certifi-family edge case - it is a
general startup-critical wall for any application that ships package data files
and reads them eagerly. dotdrop joins the casualty list with a different shape
than certifi (application-owned data rather than a transitive CA bundle).
pip cold is 191ms - the heaviest closure measured - so the unrealized win here
is large.

## fences

confirms: package-data-resources (startup-critical shape, application-owned data).


## conversion round (2026-12-25 night): STARTUP FENCE CLEARED

recompiled with the shim entry against the post-#2520 compiler. THE BANNER RENDERS - the ascii-art banner file whose resource read made this startup-impossible now loads through the fixed resource reader. `--help` fully byte-exact, rc=0. non-py staging verified complete (108/108) under the corrected measurement. verdict upgraded: runtime-fenced -> BEHAVIORAL PASS.
