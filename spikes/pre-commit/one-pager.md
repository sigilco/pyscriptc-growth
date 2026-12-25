# pre-commit spike

Project: pre-commit/pre-commit (15.7k stars) - the git-hooks framework.
CLI entry: `pre_commit.main:main`. Closure: all pure-python wheels
(cfgv, distlib, filelock, identify, nodeenv, packaging, platformdirs,
python-discovery, PyYAML, virtualenv) - no native-extension deps, the
most compile-shaped candidate spiked so far.

## Baseline (pip, python 3.12 venv)

| metric | value |
| --- | --- |
| install size | 31 MB venv |
| cold start (`pre-commit --version`) | 142.4 ms median |
| RSS peak | 28.9 MB |

## Spike result (2026-12-24)

Vendored the 10-wheel closure into a program directory. The compile
completes end-to-end with zero compiler errors: 5.0 MB binary.

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 31 MB | 5.0 MB | 6x smaller |
| cold start | 142.4 ms | 73.0 ms | 1.95x faster |
| RSS peak | 28.9 MB | (island lane) | - |

### Finding: the importlib.metadata fence

First compile RAN but failed at runtime:
`ModuleNotFoundError: No package metadata was found for pre_commit`.
pre-commit reads its own version through `importlib.metadata.version()`,
and the vendored tree carried no dist-info directories. Re-vendoring with
the 12 dist-info directories makes the metadata resolvable in a plain
CPython path probe; recompile result below.

This is a packaging-metadata fence class distinct from the compile
fences: even a perfectly compiling application fails at runtime if the
bundle does not carry the distribution metadata its code reads. Hatch's
`hatch --version` worked because hatchling writes the version into the
source tree at build time; pre-commit reads it live from the metadata.
REAL_APPS consequence: the vendor-the-closure recipe must include
dist-info dirs, and the compile pipeline's treatment of them (payload
inclusion, importlib.metadata shimming) is a first-class fence question.


## Round 2: metadata vendored - correct output, relocation fence found

With the 12 dist-info directories vendored, the binary prints
`pre-commit 4.7.0` correctly:

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 31 MB venv | 5.0 MB binary | 6.2x smaller |
| cold start | 142.4 ms | 125.3 ms | 1.14x faster |
| RSS peak | 28.9 MB | 33.0 MB | 1.14x worse |

BUT: the binary is not relocatable. Moved away from the source tree it
fails with the same metadata error - the island payload embeds the
byte-compiled modules (imports are self-contained) but importlib.metadata
scans the filesystem sys.path, so resolution falls through to the
compile-time tree. Filed as pyscriptc#2508: the dominant version-reading
idiom in the CLI ecosystem produces binaries that work in the build
directory and break anywhere else.

Outcome: island-lane-success-with-relocation-fence. No native-lane
measurement taken (same PS2002-breadth wall as hatch; pre-commit's own
code is subprocess-orchestration that would island-route regardless).



## round 2 (2026-12-25): full behavioral validation

original spike validated --version only, and the first recompile attempt this
round silently used the old baked-argv artifact (a rejected shell command never
rewrote the entry - lesson: verify artifact contents before trusting a binary's
behavior). with proper argv passthrough:

- `pre-commit run --all-files` with a passing local system hook: byte-exact
- same with a FAILING hook (failure output formatting, exit semantics): byte-exact

hook execution, git integration, output formatting all correct in the island
lane. pre-commit is upgraded from island-run to full behavioral pass - a tier-1
tool validated end to end. 5.0MB binary vs 31MB venv.


## deep validation round 3: real hook execution (2026-12-25)

Beyond version/listing: exercised the actual hook-running workflow with `repo: local` hooks (language: system - no environment creation needed, avoiding the virtualenv resource fence documented in the tox spike).

- pass path: two passing hooks against a real git repo - byte-exact stdout vs oracle (normalized for timing), rc=0
- failure path: a failing hook - byte-exact output including the `- hook id:` / `- exit code: 1` detail lines, rc=1 matching oracle

pre-commit joins the deep-validation tier: the compiled binary executes the real workflow correctly end to end, not just its CLI surface. The git-repo interaction (config discovery, file enumeration, hook dispatch, output formatting, exit-code propagation) all correct through the island lane. Remote-repo hooks (which clone hook repos and build virtualenvs) remain fenced by the virtualenv resource wall - same shape as the tox deep finding.
