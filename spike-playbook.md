# Spike playbook — assess, queue, implement, measure, contribute

The recurring sub-workflow. Runs as a loop over the queue; one project at a time, timeboxed. Auth for GitHub operations: `$GITHUB_PAT_PUBLIC` (user `espetro`). All commits/PRs owner-authored per repo policy — never bot-authored, no force-push to target repos.

## Stage A — Discovery intake (weekly, ~30 min automated)

Inputs: the incremental searches from growth-plan.md. For each new candidate, fetch via GitHub API:

```
stars, forks, pushed_at, open_issues, language, license,
uses_pyinstaller (code search), uses_nuitka/pyoxidizer,
has_binary_release_assets, typed-annotation density proxy
```

Append to `project-queue.json` with state `queued` if not already present.

## Stage B — Assessment scorecard (per candidate, automated + judgment)

Score 0-100, four weighted axes:

| axis | weight | what to measure |
|---|---|---|
| distribution pain | 35% | uses PyInstaller/Nuitka in CI (30), publishes binary release assets (25), docker image or install-size complaints in issues (15), pure-pip only (5) |
| compilability fit | 35% | typed annotations present (15), no eval/exec/importlib-dynamic plugin loading (15), dependency closure: pure-python deps only, count < 15 (15), no ctypes/native extension deps — disqualifying unless optional (0) |
| reach | 20% | stars log-scaled (10), pypistats monthly downloads log-scaled (10) |
| receptivity | 10% | pushed within 3 months (4), maintainer merges external PRs — look at recently merged non-author PRs (4), CONTRIBUTING exists (2) |

Verdicts: **spike-now** >= 55, **watch** 35-54, **skip** < 35. Disqualifiers regardless of score: GPL-incompatible license for our artifact shape, project is a library with no entry point (libraries are enterprise-lane, different playbook), dead upstream (>12 months, no maintainer response).

Compilability is the honest gate. When uncertain, bias to spike anyway but timebox harder — a failed spike still yields the compat-gap artifact.

## Stage C — Spike implementation (one project, timebox: 2 sessions max)

1. Fork + clone. Inventory entry points (`console_scripts` in pyproject/setup.cfg).
2. Baseline measurement first: build the PyInstaller/pip baseline — binary size, cold-start ms (hyperfine or 20-run loop), RSS at idle. Without this there is no story.
3. `pyscriptc compile` the entry point. Record every fence (PS code, file:line, feature).
4. Outcomes:
   - **compiles**: measure same metrics native. Run the project's own test suite or at least its `--help`/smoke paths against the binary. Byte-compare CLI output where deterministic.
   - **partial**: count the fences, classify them (already-roadmap vs new), estimate lift difficulty per fence from the compat census.
   - **fails early**: still write the gap report — which admission the subset lacks, in priority order for this project.
5. Stop at timebox regardless. An unfinished spike with a written report beats a finished one never written up.

## Stage D — Metrics/ROI one-pager (every spike, no exceptions)

Template, one page maximum:

```
# spike: <project> <version> — <date>
## baseline vs native
| metric | pip/pyinstaller | pyscriptc | delta |
| binary size MB | | | |
| cold start ms | | | |
| idle RSS MB | | | |
## what compiled / what fenced
## ROI for the project: startup x faster, distribution y smaller, AV-false-positive class removed
## ROI for pyscriptc: fences discovered/lifted, census delta
## next steps — project side: <what they would need to change>
## next steps — compiler side: <fence tickets filed/updated>
```

## Stage E — Contribution

Decision tree:

- **compiles + tests pass + maintainer receptive** → PR: adds a native-build lane to their CI (matrix job, artifacts). Body: their before/after numbers, one paragraph on what pyscriptc is, link to the compat doc. No hype. Never mark their README or default install path — an additive lane only.
- **compiles + PR premature** (young compiler, big project) → zip of binary + one-pager, sent via a respectful issue or maintainer email, offered not pushed.
- **not on GitHub** (GitLab/Bitbucket/email-driven) → zip + one-pager by email; mirror PR etiquette of that platform.
- **doesn't compile** → internal-only: compat-gap report feeds the pyscriptc roadmap. No contact. Optionally revisit when the blocking fences lift.

Hard rules: no unsolicited PR that does not pass end-to-end. One project, one shot — no re-pitching a maintainer who declined. PRs authored as `espetro` with the session's standard commit identity.

## Queue growth — the queue is living

Spikes discover new candidates; the queue grows as it is consumed, never only shrinks:

- **Dependency promotion**: when a spike's target is blocked or shaped by a dependency (a transitive lib that dominates the fence inventory — e.g. anyio inside hatch/httpx/starlette), that dependency enters the queue as its own entry with a `spawning_project` note. Spiking the dependency often unblocks several dependents at once — dependency entries get a +10 score bonus per dependent already in the queue.
- **Neighbor discovery**: a target's README/awesome-list references, org siblings, and direct competitors are intake candidates — add with the standard weekly-intake scoring.
- **Re-entry**: blocked entries re-queue automatically when their blocker closes (compiler fix lands). The queue record carries `blocked_by` for exactly this.
- De-duplication key is the repo full_name; re-discovery updates facts, never duplicates.

## Queue operations

- `project-queue.json` is the single source of truth: one record per project with scorecard, state (`queued`/`spiking`/`done`/`blocked`/`declined`), artifacts links.
- Pick strictly top-of-queue by score among `queued`. Re-score quarterly — compiler progress moves compilability scores up over time.
- Every completed spike updates the queue record with outcome + artifact links.

## Devin operationalization

- Weekly schedule: stage A intake (one short session, appends to queue, posts the delta).
- Spike sessions: triggered manually or weekly, consume top-of-queue, follow stages C-E, update the queue file.
- The queue file lives in a sigilco growth repo (to be created) or `espetro/pyscriptc-growth` — decide at first run.


## the island-entry shim (2026-12-25, from the pipx breakthrough)

when a compile refuses with outcome=fences and no error despite every note being island-routable, the cause is the fork-in-the-road: the entry module was native-eligible, so the compiler deep-analyzed the closure cascade and a hard fence in any pulled module refused everything. the workaround is vendor-time and mechanical: force the entry to island-route with a construct outside the lowered subset.

standard shim shape (insert before the real entry call):

```python
import io
import tokenize

_tokens = len(list(tokenize.generate_tokens(io.StringIO("x=1").readline)))
if _tokens < 0:
    raise SystemExit(1)
```

proven on pipx: four refusal compiles flipped to emission, binary correct. applies to every blocked-on-compiler spike whose report shows plane=island across the notes. compile time also collapses (no deep analysis) - awscli-class closures should drop from ~23min toward the small-closure regime. when this shim works, record it in the one-pager: it is the single most important ROI datum for the plane-boundary question.

## staging completeness check (2026-12-25, from #2519)

before trusting any behavioral measurement, verify the staging copy completed: compare `find pyscriptc-data/vtree -type f | wc -l` against the vtree. the compile can report success with the staging stalled (#2519). if incomplete, copy the vtree over the staging tree manually and note it in the one-pager.


### correction on the staging check (2026-12-25 night)

the file-count comparison must exclude .py files: the staged tree copies only non-.py data BY DESIGN. count `find pyscriptc-data/vtree -type f ! -name "*.py"` vs the vtree equivalent. remaining gaps after that correction are real defects. the manual top-up `cp -rn vtree/* pyscriptc-data/vtree/` is still the right workaround because .py-as-data files (virtualenv templates et al) are absent by design, not by defect.


### #2509 route-around patterns (2026-12-25 night)

the compiler discovery excludes package `__main__.py` files, so any console entry of the shape `pkg.__main__:main` compiles to a binary that dies ModuleNotFoundError. two mechanical vendor-time answers:

1. re-export shape (common): `pkg/__main__.py` just does `from pkg._cli import main` - import that module directly in the vtree entry instead. example: git-delete-merged-branches (`._cli`).
2. logic-in-main shape: `main()` is defined inside `pkg/__main__.py` itself - copy the file as `pkg/_main_impl.py` in the vtree (the rename makes it discoverable; the internal imports are absolute so the copy is behavior-identical) and import from there. example: linecast.

either way, read the actual console script and the actual `__main__.py` - never guess the entry module.

## vendor pattern: mypyc-wheel pure rebuild (2026-12-25)

some pure-python packages ship mypyc-accelerated wheels (tomli, boolean.py, license-expression). the .so is then startup-central and the closure looks extension-fenced - but it is a WHEEL ACCIDENT, not a source requirement. fix at vendor time:

```
pip install --force-reinstall --no-cache-dir --no-binary :all: <pkg>
```

verify with the hide-the-.so probe before compiling. this re-opens closures that naive intake scans mark extension-central: scan hits for tomli/boolean/license-expression shaped packages are not real fences. does NOT apply to pydantic-core/cryptography-style rust cores - those have no pure fallback.

## vendor pattern: PEP 420 namespace subpackage discovery gap (2026-12-25)

packages with `__init__.py`-less subpackage directories (observed: `path/compat/` shipping only `py38.py`) are not discovered by the compiler's closure walk - the runtime finder then raises ModuleNotFoundError on the subpackage import even though the files were vendored. vendor fix: `touch <pkg>/<subpkg>/__init__.py` - semantically identical for these shim-style subpackages, makes the tree regular-package shaped and discoverable.

## vendor pattern: dependency-pin downgrade past a hard extension (2026-12-25)

when a hard extension enters the closure through ONE dependency version, check whether an older version predates the extension dependency. observed: jsonschema >= 4.18 requires rpds-py (rust, no pure fallback) through referencing; jsonschema == 4.17.3 uses pyrsistent (pure, optional c accel) instead. sqlitebiter's closure converts clean with the pin. the downgrade changes validation-semantics surface slightly - acceptable when the fenced paths are peripheral to the tool's core job, unacceptable when they are the core job. note pyrsistent ships an optional pvectorc .so - do not copy it into the vtree; the pure fallback activates automatically.

## vendor pattern: dist-info vendoring closes the metadata fence (#2508) at vendor time (2026-12-25)

importlib.metadata resolves distributions by scanning sys.path for `*.dist-info` directories - and the payload's staged tree is on sys.path with non-.py files carried. copying the venv's dist-info directories into the vtree therefore makes `importlib.metadata.version()/entry_points()` work in the compiled binary with zero compiler changes:

```
for d in venv/lib/python*/site-packages/*.dist-info; do cp -r "$d" vtree/; done
```

proven on sqlitebiter (`No package metadata was found for nbformat` -> clean run). expected to fix the version-fallback degradations census (#2508) across the spike corpus - linecast/aws-cli/tox version lookups. the compiler-side fix (embedding dist-info automatically) remains correct post-pause work, but the fence is not blocking in the meantime.

## vendor pattern: dash-named dynamic module rewrite (2026-12-25)

rich's versioned unicode tables ship as `unicode17-0-0.py` - valid for import_module but outside payload discovery (#2522). vendor rewrite: rename the files to underscored names AND sed the constructing code consistently (`version.replace(".", "-")` -> `"_"` in rich/_unicode_data/__init__.py). semantics-preserving since the name construction and the filenames change together. generalizes to any library that computes non-identifier module names dynamically - the rewrite must cover both sides of the construction.

## vendor pattern: shadowing-module deletion (2026-12-25)

site-packages can carry BOTH `name.py` (a compat shim) and the `name/` package — kb's closure
ships `attr.py` (re-exporting dry_attr) beside real attrs. The island finder inverts CPython's
precedence (#2523: packages should win), binding the shim and breaking consumers. Vendor fix:
delete the shadowing module file from the vtree when the package is the intended binding.

## Vendor pattern 8: ctypes-loaded system libraries (the libpq class)

psycopg3 "pure python" mode is pure-python *python code* but ctypes-loads libpq from the host at
runtime. Such closures compile fully pure, and the island binary works — but inherits a host
system-library dependency that neither pip venvs nor island binaries bundle. Redistribution caveat,
not a fence: validate on a host with the library present (libpq5 for postgres), and document the
dependency in any upstream-facing artifact. Same class: libgit2/pygit2 (harder — no pure fallback),
sqlite3 (stdlib, always present), libssl (python's ssl handles it).

## Vendor pattern 9: the `from .__init__ import` idiom (#2524)

`grep -rn "^from \.__init__ import" vtree/` in the standard scan; sed each hit to `from . import`.
Behaviorally identical under both CPython and the island finder. Recurring across dbcli-family
projects (litecli, pgcli). Retires when the finder fix lands.

## Proper distribution-shape compiles (post-2026-12-25 practice)

Host-mode compiles (`--allow-host-libpython`) are build-machine-only artifacts. Anything meant
for distribution or publication compiles in the proper shape:

```
pyscriptc compile VTREE --skip-check --emit bin -o OUT \
  --embed-python bundle --onefile --strip-runtime
```

Gotchas, all empirical:
- host-staged dependency scanning whack-a-moles on compiler-host junk (hypothesis, mypyc wheels)
  for vendored closures — [#2527](https://github.com/sigilco/pyscriptc/issues/2527). Retry-loop
  with accumulating `--bundle-exclude` roots until it lands (exclusion is safe: the closure is
  self-contained, host staging contributes nothing).
- `--onefile` REQUIRES `--embed-python bundle`; host+onefile silently emits a broken binary
  ([#2526](https://github.com/sigilco/pyscriptc/issues/2526)).
- onefile extraction: first run extracts to `~/.cache/pyscriptc/onefile/<sha256>/` — once per
  binary version, not per launch. Verified by strace.
- the onefile carries a fixed ~14MB embedded-interpreter+stdlib cost after stripping: size-negative
  for ultra-light closures, amortized for real applications.

## Vendor pattern 10: the virtualenv python-discovery probe's tkinter detection

`python_discovery/_py_info_collect.py` (virtualenv's interpreter-probe script, vendored by tox/hatch/pipenv-class closures) detect-imports `tkinter`/`_tkinter` inside try/except guards to report tk availability. The compile's static scan sees the imports and refuses under the `safe` stdlib trim (PS4301), which excludes tkinter unconditionally. The probe is dead code in the island lane in practice — but compile-time doesn't know that. Vendor fix: sed the guarded import lines to `raise ImportError` — the probe's except path then reports tk as unavailable, which is the honest answer inside an island binary anyway. Compile-side answer (tracked upstream): try/except-ImportError-guarded stdlib imports should tolerate trim absence.

## Exclude-file gotcha: the trailing newline

`"--bundle-exclude" matching is exact-string` — and a `--bundle-exclude` list built with `"\n".join(roots)` (no trailing newline) concatenates the last root with whatever is appended later, producing a garbage token that matches nothing. Always write the trailing newline. Symptom in the compile log: `warning: pygmentscharset_normalizer declared extern` — two roots fused.

## Dist-infos are plugin registries, not just version metadata

Vendor pattern 4 (dist-info vendoring) matters beyond `importlib.metadata.version`: plugin systems resolve extensions through entry-point groups — markdown extensions (`markdown.extensions` group, e.g. `toc`), pytest plugins (`pytest11`), sphinx extensions, flake8 plugins. Missing dist-infos degrade these silently to fallback import paths that fail (`ModuleNotFoundError: No module named 'toc'` — markdown falling back to dot-notation import of the bare name). Vendor ALL dist-infos of the closure's packages, not only the application's.

## Exclude practice for fully-vendored closures: every scan root

For a fully-vendored closure the correct `--bundle-exclude` list is EVERY third-party import root, not only roots absent from the vtree. Two independent staging paths exist: the vtree data tree (the program's own files — vendored package data rides here, always staged) and the host-scan site-packages staging. Vendored packages need nothing from the host scan; leaving them unexcluded makes the scan copy the HOST's copies of the same packages plus their host-resolved transitive dependencies — duplicated weight at best, compiler-host junk (the ziglang-class leak) at worst. Symptom: a 7MB closure producing a 106MB onefile. Compile-time check: `third_party_roots(vtree, [])` is the exclude list.

## Vendor pattern 11: conditional-import visibility

Packages that import submodules behind `try/except ImportError` or
`if TYPE_CHECKING: ... else:` chains (uvicorn's supervisor selection the
canonical case) are invisible to static analysis in the fallback branch:
the analysis resolves the first import, the fallback module never enters
the payload, and the runtime dies `ModuleNotFoundError` when the first
import legitimately fails. The fix is explicit imports of every
conditional branch in the shim, themselves guarded:

```python
try:
    import pkg.optional_branch
except ImportError:
    pass
```

## Fence family: sys.__stdout__ detachment (closed in pyscriptc#2532)

Anything resolving the original stdout through `sys.__stdout__` -
subprocess's `stderr=STDOUT`-over-`stdout=None` fallback the universal
case - died `ValueError: underlying buffer has been detached` in island
binaries. Fixed boot-side; regression test diffs against CPython.

## Crash-class conversion lesson (pyscriptc#2534)

A lowering crash (ValueError escaping slot_size for dynamic elements)
kills the WHOLE compile where a refusal would island-route just the
offending module. When a spike compile dies in compiler internals, the
first question is never "can the construct be supported" but "can the
crash become a refusal" - the island carries the semantics either way,
and the conversion is usually a few lines. sqlalchemy's closure was one
such conversion away from compiling.

## Compile host integration branch

Spike compiles should run off a worktree carrying every unmerged fix:
`compile-host` in /tmp/wt-reader-fix merges the open fix branches
(exclude-closure-prune + stage-sources + stdout-dunder-fix +
deque-slot-refusal). Recreate it after each merge train lands:

```
git checkout -B compile-host master
# merge whatever fix branches remain open
```

## the __main__.py entry rule (2026-12-25, cost an afternoon)

a program compile reads `__main__.py` as the entry point - a vtree whose shim
is named anything else compiles "successfully" into a binary that runs nothing
(rc=0, empty output, moduleTopLevel=native with zero functions). every compile
artifact from such a tree is a broken-invocation artifact: compile-TIME fence
evidence stands (analysis is tree-wide, not entry-rooted), but any runtime
silence is meaningless. name the shim `__main__.py`, keep the shim.py copy for
readability. corollary: because analysis is tree-wide, hiding the closure from
the compiler with dynamic imports does NOT work - every vendored module is
analyzed regardless of reachability.

## vendor the full pip closure, never iterate (2026-12-25, the httpcore2/truststore lesson)

whack-a-mole vendoring (compile, hit ModuleNotFoundError, vendor one more,
recompile) costs a full compile cycle per missing dep - at ~4min per compile
that is an hour per project. the correct practice: after `uv pip install` into
the oracle venv, diff `ls site-packages` (minus dist-info/__pycache__) against
the vtree and vendor EVERY difference, including renamed forks (httpx2 uses
httpcore2 not httpcore) and unconditional-import utility deps (truststore,
docstring_parser). the Requires-Dist metadata alone is insufficient: forks
rename their import roots.

## runpy shim pattern for console scripts (2026-12-25, the poetry lesson)

some console scripts (poetry) behave differently under direct-import execution
vs `-m` execution - rc=120 silent death for poetry. the correct shim replicates
the exact `-m` context: `runpy.run_module("poetry", run_name="__main__")`
inside the program `__main__.py`. direct `main()` calls or exec'ing the
package `__main__.py` are NOT equivalent even with identical argv.

## mypyc-wheeled deps: strip the .so, keep the pure fallback (2026-12-25)

charset-normalizer and similar mypyc-wheeled packages trigger PS4302 when the
host scan resolves them - even vendored. the vendor practice: delete the
`*.so` files from the vendored package copy. these packages ship pure-python
fallbacks by design (slower, byte-identical behavior), so the closure compiles
and behaves exactly. NOTE the deeper truth: extension .so loading WORKS in
island payloads (pydantic-core/jiter/cryptography all proven), so PS4302's
"bundle carries pure Python only" premise is outdated for vendored dists -
the refusal is a host-scan artifact, tracked in #2527.
