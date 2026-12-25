# Growth-loop analysis - first cycle (2026-12-24)

Eight applications spiked end-to-end plus one isolated extension probe,
~30 queue entries re-scored at intake by dependency-manifest scanning.
This is the synthesis the program exists to produce.

## Headline numbers

**Behavioral validations** (binary does real work, byte-checked or
output-verified against the pip oracle): isort (byte-exact import
sorting), jc (correct structured parses), jrnl (writes journal entries,
interops with pip), anyio (byte-correct task groups/semaphores/cancellation).

**Compile successes with runtime fences**: hatch (island-runs
`--version`), pre-commit (correct version when adjacent to source tree),
httpie + youtube-transcript-api (startup-fenced by resource resolution).

**Blocked**: pipx (compile aborts on the platform-shim idiom, #2511).

**ROI distribution across the island-lane wins** (vs pip venvs):

| project | size delta | cold-start delta |
| --- | --- | --- |
| hatch | 11.2x smaller | 1.35x faster |
| pre-commit | 6.2x smaller | 1.14x faster |
| isort | 5.7x smaller | 1.54x faster |
| jc | 4.6x smaller | parity (already thin) |
| jrnl | 7.1x smaller | 1.20x faster |
| anyio probe | 4.4x smaller | 1.13x faster |

Consistent shape: 4-11x smaller single-file binaries, modestly faster
cold starts, at roughly 1.2-1.4x RSS cost. The win is packaging and
distribution, not latency - except where the pip shape carries heavy
import-time work (isort).

## The blocker taxonomy, by blast radius

1. **Compiled extensions cannot execute even in the island lane
   (#2510).** ~50% of the queue's top-40 hard-fence here at intake.
   Critical refinement from the jrnl spike: the boundary is
   IMPORT-CENTRALITY not presence - lazy extensions (keyring-style
   crypto) never fire; central ones (numpy compute, duckdb engines,
   aiohttp transport, image processing) always do. Subclasses:
   optional-acceleration packages (isort's mypyc core) degrade
   gracefully to pure-python fallbacks and WORK.

2. **Payload data fidelity (#2508, #2509, resource orphans).** The
   payload embeds byte-compiled CODE but no packaging artifacts:
   dist-info metadata (pre-commit breaks when relocated), package
   `__main__.py` entry modules (the universal console-script idiom),
   package data files. Root-caused during this cycle: certifi resolves
   cacert.pem through importlib.resources EAGERLY AT IMPORT TIME, and
   payload modules carry no filesystem anchor, so the traversal orphans
   (`importlib/resources/_adapters.py:139`). Sharpened consequence:
   this is startup-impossible for the ENTIRE requests/httpx ecosystem -
   the largest application class in the queue. One payload-fidelity
   epic closes the whole family.

3. **PS0001 platform-shim duplicates (#2511).** Branch-exclusive
   definitions (`if sys.platform == X: def f` / `else: from os import f`)
   read as duplicates; the compile aborts even non-strict. platformdirs
   4.x carries it and is nearly ubiquitous - gates a large fraction of
   compile attempts outright, hatch escaped only through an older
   vendored version.

4. **PS2002 closed-table breadth.** The native lane's wall: anyio alone
   transits a dozen+ unmigrated stdlib modules. This is what stands
   between the island lane (working today) and native compilation. Not
   a correctness fence - a coverage program.

5. **PS0001-typevar hard errors** in async iterator signatures. Smaller
   blast radius but a hard error where a fence should be.

## What works best (so far)

The island lane is a universal pure-python fallback: every pure-python
closure attempted compiled END-TO-END with zero compiler interaction,
and four of them validate behaviorally. The recipe is mechanical:
vendor the closure + dist-info dirs, program-directory shape with
`__main__.py` entry, `--embed-python host`. The failures are never in
the compile machinery - they are payload fidelity (artifacts the
bundle does not carry) or extension execution.

## Recommended post-pause ordering

1. **Payload data fidelity epic** (#2508 + #2509 + resource anchoring):
   unblocks relocation correctness for everything and startup-success
   for the entire requests ecosystem. Highest ROI in the program.
2. **Extension-payload epic** (#2510): unblocks ~50% of the queue at
   intake. Larger lift, larger payoff.
3. **#2511 platform-shim**: small fix, broad compile-unblock.
4. Then the breadth program (PS2002 stdlib migration) starts paying:
   with applications RUNNING correctly through the island, native-lane
   migration becomes measurable per-module instead of theoretical.


## ROI inversion boundary (added after the yq spike)

The island lane is NOT a universal cold-start win. yq (pip cold 32ms, trivial import
work) runs 1.57x SLOWER cold and 1.6x RSS as a binary; tox (pip cold 316ms, heavy
pluggy registration) won 115ms absolute. The island lane replaces import-time work
with a fixed embedded-interpreter boot cost: closures whose pip cold start is already
near the interpreter floor gain nothing and pay the boot. Estimated crossover:
~60-80ms of pip cold start. Size wins are unconditional (4-11x across all spikes).
RSS is consistently 1.3-1.6x worse across all spikes regardless of direction.

Strategic read: the island lane is the distribution-format win; only the native
lane removes the embedded-interpreter constant. PS2002 breadth work is what turns
the latency regression class into a win.



## compile-plane gates now dominate the funnel (added after the second-cycle scan)

The funnel has shifted. First-cycle blocks were runtime-class (payload fidelity,
certifi resources); second-cycle intake scans show the compile plane itself is
now the dominant gate for modern typed python CLIs:

- virtually every post-2023 python CLI pulls rich, textual, or platformdirs
- platformdirs alone triggers #2511 (PS0001 duplicate-function on the win32
  shim idiom) - compile abort before any measurement
- rich/textual usage cascades drag generics-bearing modules into native-plane
  analysis where the typevar leak (#2514) and internal span errors abort compiles
- typing.cast in value position (click, pervasive) fences native compilation of
  the CLI-framework layer itself

Consequence for spike economics: intake re-scoring can now predict most compile
outcomes from the dependency list alone - rich/textual/platformdirs in the
closure means blocked-on-compiler with high confidence, and the marginal value
of running the compile is census confirmation only. The loop will intake-scan
in batches and spike only closures predicted clean.

Priority restatement for the post-pause roadmap: the compile-plane gates
(#2511, #2514, typing.cast erasure, span synthesis) now outrank even payload
fidelity - they prevent binaries from existing at all for the majority of
modern CLIs. Payload fidelity governs what the binaries that DO compile can do.



## the bracket: type-completeness gates the whole ecosystem (added after the mnamer spike)

The two compile-plane hard fences bracket the entire python ecosystem:

- typed-modern-python aborts on the typevar leak (#2514) - rich/textual era
- untyped-legacy-python refuses on PS1001 needs-annotation - dateutil-era libraries
  carry unannotated parameters throughout

Both fire through the same mechanism: the usage cascade pulls dependency modules
toward native-plane analysis, where the compiler's type-completeness requirement
is absolute. There is no partial-typing middle ground today - a single unannotated
parameter or unresolved typevar in any natively-analyzed module refuses or aborts
the compile.

Strategic implication: the island lane is not a stopgap, it is the load-bearing
design for real applications for the foreseeable future. Native-lane breadth work
(PS2002 coverage) matters far less than the plane-boundary question: whether
island-routed modules can be kept out of native analysis entirely (so their
annotation/typevar state never gates emission) is now the single most valuable
compiler question the growth program has surfaced. If yes, the bracket opens and
most pure-python closures compile; if the cascade is inherent, the island lane
IS the product and native migration is a per-module optimization.



## funnel exhaustion state (added after scanning the top-80)

After two nights of scanning and spiking, the queue's upper echelon is honestly
mapped. of ~80 scanned entries: 16 spiked (11 behavioral passes), ~65 skipped
with evidence, 3-4 blocked-on-compiler. the surviving unspiked entries are almost
entirely: interactive curses applications (behavioral validation not meaningful),
environment-gated tools (need docker/tmux-3.3/fpga-hardware/macos), libraries
(playbook excludes), or compile-gated closures (rich/textual/typer/cryptography
families). the scan's declared-vs-resolved false-negative rate is real but small
(~2/80).

the loop's steady state going forward: re-entry watching on the compile-plane
issues (#2511, #2513, #2514, #2515) - each closure re-enables a cohort (pipx,
rich-cli, doitlive, tqdm and every rich/textual CLI in the queue); weekly intake
for neighbor discovery; new-candidate spikes as they surface. the compile-gate
issues are now the queue's critical path, and they are compiler work.



## full behavioral-pass ROI table (regenerated 2026-12-25)

| project | size win | cold | rss cost |
| --- | --- | --- | --- |
| VirtusLab/git-machete | 15MB venv to 3.3MB | 1.35x (faster) | ~1.3-1.6x (measured on subset) |
| jmaupetit/Watson | 23MB venv to 4.1MB | 1.22x (faster) | ~1.3-1.6x (measured on subset) |
| kislyuk/yq | 18MB venv to 3.3MB | 0.64x (slower) | 1.6x worse |
| nosarthur/gita | 15MB venv to 3.3MB | 0.76x (slower) | ~1.3-1.6x (measured on subset) |
| pydoit/doit | 14MB venv to 3.1MB | 1.89x (faster) | 1.27x worse |
| pypyr/pypyr | 3.6MB | 1.07x (faster) | ~1.3-1.6x (measured on subset) |
| reorx/httpstat | 13MB venv to 3.1MB | 0.89x (slower) | ~1.3-1.6x (measured on subset) |
| wustho/epr | 3.0MB | 0.97x (slower) | ~1.3-1.6x (measured on subset) |
| aws-cli (shim) | 181MB venv to 7.1MB (25.5x) | 1.43x (faster) | - |
| tox (round 5) | 32MB venv to 5.6MB | 2.2x (faster, 0.28 vs 0.62s) | - |
| sqlite-utils | 14MB venv to 3.9MB (3.6x) | 1.00x (parity) | - |
| radon | 1.1MB venv vs 3.3MB bin (binary larger) | 1.00x (parity) | - |
| stainful | 3.6MB venv vs 3.9MB bin (parity) | 0.95x (parity) | - |
| kb | 4.4MB venv vs 3.9MB bin (parity) | - | - |

The post-emulation cohort's shape: size wins hold at 3.6-25x for real closures; cold-start wins
track import-work exactly as the model predicts, with parity at the floor. The env-management
conversions (tox/hatch/pipx) are workflow validations rather than microbenchmarks - their cold
numbers matter less than that the workflows exist at all.


## the aws-cli instance (2026-12-25)

aws-cli is the bracket thesis's most important single instance: the most-installed python CLI in the world, pure-python end to end, zero extension gates - and blocked entirely by 48 PS1001 annotation fences rooted in urllib3's unannotated core. The compile took ~23 minutes across a 168MB closure (the largest attempted) and ended in outcome=fences with no binary and rc=0 - the third independent confirmation of #2513's silent non-emission.

Two measurements this adds beyond the bracket evidence itself:

1. compile-time scaling: ~23 minutes for a 168MB / 3400-note closure vs 4-6 minutes for typical CLI closures (5-40MB). Superlinear in closure size but not catastrophically so; compile time is a CI-cost concern rather than a blocker at real-application scale.
2. the refusal boundary is not about the entry's own quality: aws-cli's entry module was native-plane eligible (topLevel: native in the report) yet the closure-wide cascade refuses on dependency code. The decision is whole-program, which is exactly why the plane-boundary question (can island-routed modules stay out of native analysis) is the program-defining one.


## compile-time scaling as an adoption cost (2026-12-25)

Observed wall-clock compile times across the spike corpus:

| closure | vtree size | compile time |
|---|---|---|
| json_repair (2 modules) | ~1MB | ~2min |
| typical CLI (5-40 wheels) | 5-40MB | 4-6min |
| aws-cli (168MB, botocore data-heavy) | 168MB | ~23min |
| ggshield (123 vendored units, typed-modern) | ~40MB | 30min+ (type inference dominated) |

Process observation during the ggshield compile: pyrefly (the type-inference pass) dominated CPU for the bulk of the wall time. Two implications:

1. compile time is a real adoption cost at the typed-modern end of the ecosystem, independent of whether the compile succeeds - a 30+ minute CI step for a single CLI is a hard sell in the growth stage.
2. the cost driver is type inference over the closure, not code generation. If island-routed modules could skip deep analysis (the plane-boundary question again), compile times would collapse alongside the refusal rate - the same architectural answer addresses both the bracket AND the compile-time cost. The evidence keeps converging on one question.


## the entry-plane breakthrough - the funnel inverts (2026-12-25, afternoon)

the central finding of the growth program so far. everything before this section reads differently in its light.

**mechanism** (confirmed in compiler source, src/pyscriptc/cli/_main.py): the compile forks on the ENTRY module's plane assignment, not closure content. entry native-eligible -> whole closure deep-analyzed -> any hard fence anywhere refuses the compile, even when every noted fence is island-routable (awscli: all 3404 notes plane=island, refused). entry island-routed -> the closure rides along with no deep analysis -> binary emitted, notes=0.

**the shim** (vendor-time, mechanical, no compiler change): force the entry to island-route with a construct outside the lowered subset. standard shape in spike-playbook.md.

**conversion evidence** - every blocked-on-compiler spike re-run with the shim converted:

| project | original failure | failure class | post-shim |
|---|---|---|---|
| pipx | outcome=fences silent | refusal, untyped-adjacent | 4.9MB binary, version+list byte-match oracle |
| bandit | span-synthesis hard crash (#2516) | crash class | 6.2MB binary, scanning byte-exact, 1.32x cold win |
| mnamer | PS1001 dateutil refusal | untyped-legacy bracket | compiles (runtime resource fence, separate artifact) |
| rich-cli | typevar hard abort (#2514) | typed-modern bracket | 7.7MB binary, version byte-exact |
| aws-cli | 48 PS1001 urllib3 refusal | untyped-legacy bracket | compiles (see its one-pager for the vendoring-shape epilogue) |

**what this means for the program**:

1. the bracket - the blocker model this analysis was built on - is not a wall. both halves were routing artifacts. the compile-plane gates (typevar #2514, span-synthesis #2516, silent non-emission #2513) remain real bugs worth fixing, but none of them gate real applications any longer.
2. the plane-boundary question is answered empirically in the affirmative: island-routed modules already skip native analysis whenever the entry island-routes. the missing surface is user control over the fork. a first-class `--island-entry` compile flag is the minimal compiler work capturing it - small, well-scoped, transformative.
3. compile time collapses with the shim: the deep analysis is where the 20-30+ minute closures burn time (pyrefly type inference dominated CPU). aws-cli recompiled in roughly half the original time even while carrying the shim only at the entry. small closures compile in minutes.
4. the binding constraint on real-world adoption is now exactly one thing: the payload-fidelity epic (resources/metadata/argv/multiprocessing). every runtime failure observed across the whole corpus is in that family. there is no longer any evidence of a compile-side wall for pure-python closures.
5. the remaining vendoring-shape lesson: runtime import-hook aliasing (awscli's TopLevelImportAliasFinder redirecting botocore/s3transfer into its own tree) is filesystem-dependent and invisible to static closure analysis - the workaround is vendoring the aliased packages top-level. one-line playbook addition.

**revised post-pause priority** (unchanged in ordering, now far better evidenced): payload-fidelity epic first, island-entry compiler surface second (small effort, removes the shim), THEN the crash/refusal bugs as correctness work rather than gate work.


## correction 2026-12-25 late afternoon: binaries are not self-contained for data

isolation testing (binary copied to a clean directory) reveals: data-file access resolves against the COMPILE-TIME STAGED vtree path baked at compile time, not against anything embedded or extracted at runtime:

- aws-cli isolated: `aws ec2 help` fails KeyError: 's3' - the service-model data was being read from /tmp/spike-awscli/pyscriptc-data/vtree all along
- black isolated: dies FileNotFoundError on .../pyscriptc-data/vtree/blib2to3/Grammar.txt - black's grammar data file

what IS self-contained: the python code itself (the island payload modules execute anywhere - botocore's logic demonstrably ran in isolation, failing only on data). what is NOT: any file access by path, whether direct (__file__-relative open) or importlib.resources-shaped. the earlier validations passed because the binaries ran in the presence of their staging directories.

this REVERSES the afternoon's resource-fence refinement: the fence is not narrower than believed but broader - it covers all data-file access, and the relocation defect is not metadata-specific but universal for any data-reading application. the payload-fidelity epic's scope is the full artifact family after all: embed-or-extract data files with correct anchoring, or the binaries are not really binaries.

the compile-time staging dir (pyscriptc-data/vtree next to the output) also explains the tox version-string leak: module __file__ values point into the staged tree because that IS the modules' filesystem anchor at runtime. the island payload is anchored to the staging dir, not embedded-anchored.

the behavioral validations already recorded remain valid as SEMANTIC evidence (the computation is correct when data resolves); what changes is the portability claim. no binary validated so far is distribution-ready.


## final correction on data access (same afternoon, converged): two-artifact relocation works

the isolation tests have a third act. copying the binary ALONE fails on data access - but copying the binary TOGETHER with its compile-time pyscriptc-data/ staging dir works anywhere, even with the original staging renamed away. verified for both black (grammar data) and aws-cli (ec2 service models). the runtime anchor is binary-relative: <binary-dir>/pyscriptc-data/vtree.

the converged model:

1. python code: embedded in the binary, self-contained everywhere
2. data files accessed by direct path reads: NOT embedded - read from the binary-adjacent pyscriptc-data/ tree, which is relocatable as a bundle. distribution format today is two-artifact (binary + data dir), not single-file
3. importlib.resources access: fails even when the files are present in the staging tree (the orphan-path adapter rejects the payload module specs) - a loader-API-shape problem, not an absence-of-files problem, possibly a small runtime fix
4. dist-info metadata: the #2508 compile-time-source resolution problem, unchanged

the payload-fidelity epic work items sharpen: (a) single-file self-containment via embed-or-extract for data files - the two-artifact interim already works for direct reads; (b) importlib.resources spec/loader anchoring - potentially small; (c) metadata fidelity. items (a) and (b) are runtime-plane work, not compiler-plane analysis work.

the spike corpus behavioral validations stand as computation-semantics evidence throughout; binary-alone portability was never claimed in the measurements themselves.

## ROI table regenerated 2026-12-25 (post-breakthrough corpus)

| project | binary MB | size ratio | cold ms | oracle cold ms | cold ratio |
|---|---|---|---|---|---|
| aws/aws-cli | 7.1 | 25.5x smaller | 244.0 | 348.8 | 1.43x |
| psf/black | 4.2 | 6.0x smaller | 117.7 | 125.2 | 1.06x |
| pylint-dev/pylint | 5.5 | 5.5x smaller | 102.2 | 134.6 | 1.32x |
| PyCQA/bandit | 6.2 | 5.2x smaller | 104.2 | 137.5 | 1.32x |
| mangiucugna/json_repair | 3.2 | 4.4x smaller | 38.3 | 48.1 | 1.26x |
| kellyjonbrazil/jello | 5.2 | 4.4x smaller | 49.0 | 45.1 | 0.92x |
| google/python-fire | 3.3 | 4.2x smaller | 82.9 | 84.7 | 1.02x |
| pypa/hatch | 10.0 | Nonex smaller | - | - | -x |
| pre-commit/pre-commit | 5.0 | Nonex smaller | - | - | -x |
| pypa/pipx | 4.9 | Nonex smaller | - | - | -x |
| kislyuk/yq | 3.5 | Nonex smaller | 50.5 | - | -x |
| pydoit/doit | 3.3 | Nonex smaller | 78.0 | - | -x |
| nosarthur/gita | 3.5 | Nonex smaller | 134.7 | - | -x |
| jmaupetit/Watson | 4.3 | Nonex smaller | 78.9 | - | -x |
| VirtusLab/git-machete | 3.5 | Nonex smaller | 66.7 | - | -x |
| reorx/httpstat | 3.2 | Nonex smaller | 43.0 | - | -x |
| pypyr/pypyr | 3.8 | Nonex smaller | 75.9 | - | -x |
| Textualize/rich-cli | 7.7 | Nonex smaller | - | - | -x |
| PyCQA/flake8 | 3.4 | Nonex smaller | - | - | -x |

19 behavioral passes. size wins unconditional 4.4-25.5x; cold wins track closure import weight, parity at worst; the island lane carries every workload shape tested - CLI plumbing, subprocess orchestration, async, static analysis, code transformation, dynamic introspection, eval-driven dispatch.


## the resource-reader conversion wave (2026-12-25 night)

PR #2520 merged (v0.14.0): 14 lines in the payload loader (`get_resource_reader` answering `FileReader` over the staged tree). the conversion evidence within hours of landing:

| project | pre-fix verdict | post-fix verdict | evidence |
| --- | --- | --- | --- |
| mnamer | runtime-fenced (startup) | behavioral pass | rename pipeline byte-exact incl ANSI, exit codes |
| gTTS | runtime-fenced (startup) | behavioral pass | generated mp3 byte-identical (19008 bytes) |
| tox | resource-walled (venv creation) | venv creation works end-to-end | remaining wall is frozen-sys.executable seeding, a different fence |

the original analysis's sharpest claim is confirmed: certifi-style eager resource resolution was the startup wall for the requests/httpx ecosystem, and closing it converts applications wholesale. httpie/youtube-transcript-api/dotdrop/ggshield conversions in flight at time of writing.

## new intake finding: pydantic-core is the modern extension gate

getsploit intake probe: pydantic_core (rust) loads on the `--help` path - startup-central, no pure fallback in pydantic v2. alongside cryptography this is the dominant extension-gate shape for post-2023 CLIs, because pydantic v2 is ubiquitous in modern python tooling. the unrealized prize quantified on getsploit: pip cold start 1040ms - the heaviest measured in the program.

## methodology: isolated-home comparison for stateful tools

fuck-data-brokers exposed a confound: tools keeping state in the user home share it between the oracle and binary runs, so run order leaks into output diffs. harness rule: stateful tools must be compared with isolated HOME directories.


## correction: the "#2519 staging stall" was a measurement artifact (2026-12-25 night)

earlier entries in this repo record staging stalls counted as total-files-staged vs total-files-in-vtree. the count was wrong: the staged tree never copies .py files BY DESIGN (the finder serves embedded sources), so .py files account for the gap in every "instance". non-.py data files stage completely and correctly. the REAL defect shape (correctly diagnosed in a controlled probe, posted on #2519): .py files read AS DATA are absent from the staged tree - virtualenv's activate_this.py templates are the marquee casualty (the actual venv-creation wall), plus inspect.getsource() on closure modules. the manual top-up workaround remains valid because it restores those .py-as-data files incidentally. all "N instances of #2519" counts in this repo should be read as instances of the .py-as-data gap where a behavioral symptom existed, or as measurement noise where none did.


## queue vein state (2026-12-25 morning, ~45 spiked / ~400 skipped)

the upper queue vein is honestly mined: positions 1-200 are processed, and the intake funnel at depth is dominated by (a) server platforms (mealie/romm/linkding/CTFd shape - extension-central plus not CLIs), (b) credential/hardware/environment-gated tools, (c) libraries. clean spikable hits now surface at roughly 1-in-15 scanned entries. the pydantic-v2-centrality pattern gained its second instance (terravision, ollama-transitive) - alongside cryptography it is the binding extension gate for post-2023 CLIs.

new-measurement ROI table (post-resource-fix compiles):

| project | size ratio | cold ratio | pip ms | bin ms |
| --- | --- | --- | --- | --- |
| khal | 5.9x smaller | 1.51x | 349 | 231 |
| linecast | 5.4x | 1.33x | 93 | 70 |
| ngxtop | 4.4x | 1.29x | 115 | 89 |
| frappe-bench | 11.4x | 1.26x | 140 | 111 |
| agent-reach | 2.4x | 1.11x | 57 | 51 |
| f-ck_data_brokers | 4.4x | 1.11x | 91 | 82 |
| ddgr | 4.4x | 1.10x | 78 | 71 |
| apio | 6.6x | 0.97x | 277 | 287 |
| streamdown | 5.1x | 0.65x | 90 | 138 |

the cold-ratio scatter confirms the import-work model with more resolution: lazy-import closures (streamdown) can be net-negative since pip pays no import cost on --help either; heavy-eager closures (khal/tzdata, bench/jinja) win big. size ratios are uniformly strong (2.4-11.4x). the distribution-format argument is unconditional; the latency argument is workload-shaped.


## pydantic-v2 centrality census (2026-12-25)

three probe-verified instances in one scan batch: getsploit, terravision (ollama-transitive), iSubRip (pydantic-settings). the mechanism in each: pydantic v2's rust core loads at import time of the config-validation layer, which modern CLIs initialize before argument parsing - so the extension is startup-central, not path-lazy, and no island routing can save the closure. as pydantic v2 adoption compounds in the post-2023 CLI generation, this single dependency family now rivals cryptography as the binding extension gate for new queue entries. reinforces the extension-module epic (#2510) as the dominant post-pause unblock: a pydantic-core offload alone would reopen a measurable fraction of the modern-CLI segment.


## vendor-time closure of fences (2026-12-25 afternoon) - the funnel math changes

two discoveries this cycle moved fences from compiler-gated to vendor-time-solvable:

1. **dist-info vendoring closes #2508**: copying site-packages `*.dist-info` directories into the vtree makes importlib.metadata resolve in the compiled binary (the staged tree carries non-.py files and sits on sys.path). proven on sqlitebiter. every version-fallback degradation in the census is retestable now, and metadata-gated startups (nbformat class) unblock without compiler work.

2. **frozen-interpreter emulation (#2521) closes the subprocess-probe shape**: the payload boot now answers `-m`/`-c` re-exec as a python. pip-audit's `[sys.executable, -m, pip, --version]` probe returns real output (`pip 25.0.1 ... python 3.14`) from inside the compiled binary. three flagship instances (pip-audit, pybuilder, virtualenv-class) share this shape. multiprocessing re-exec remains open (needs fresh-process semantics).

3. **the mypyc pure rebuild + dependency-pin patterns**: tomli/boolean/license-expression wheels are wheel accidents, rebuildable pure with --no-binary; jsonschema>=4.18's rpds-py dependency is avoidable by pinning 4.17.3 when validation paths are peripheral.

the composite effect: closures previously censused as fenced at three independent layers (extensions + metadata + subprocess-probing) can compile AND run today with vendor-time work. pip-audit is the live demonstration chain: pure rebuild (unblocks compile) + dist-info vendoring (unblocks metadata) + #2521 emulation (unblocks env probing). what remains genuinely compiler-gated after this wave: true extension cores with no pure fallback (pydantic-core, cryptography, numpy class), the multiprocessing fresh-process shape, and the .py-as-data staging gap.


## env-management class conversion (2026-12-25 evening) - the wall came down

the payload-fidelity epic's hardest documented wall - environment-management tools seeding venvs from sys.executable - is closed at the runtime layer by the emulation chain (#2521, three commits: -m/-c intercept, syntax-guard upgrade, interpreter-flag scanning). evidence chain in one afternoon: pip-audit byte-exact audits; tox full venv-create+command workflow identical to oracle at 2x wall speed; hatch env creation reaches seeding machinery (blocked only by the orthogonal .py-as-data gap, worked around by manual staging top-up). the class-wide conversion test list is now per-project verification rather than design work: pipx/poetry-envs/pdm/nox.

what remains genuinely open in the family: (1) venv python invoked with a script PATH falls through to the application (console-script shebangs hit this - the general fix is argv[1]-is-a-.py-file routing, same emulation family, not yet implemented); (2) multiprocessing re-exec needs fresh-process semantics in-process exec cannot give; (3) the .py-as-data staging gap (activate_this.py templates) needs the divergence-46 design reversal or vendor top-up; (4) pybuilder-style base-executable leakage bypasses sys.executable entirely. none of these gate the -c/-m-driven seeding and probing paths that dominate the class.


## The interpreter-emulation arc (2026-12-25) — the env-management class closes

PR #2521's frozen-interpreter emulation converted the entire env-management tool class in one day:
hatch (round 3), pipx (round 2), tox (round 5) all run their core workflows end-to-end as
single-file compiled binaries. The emulation surface, each piece root-caused from a real probe:

| shape | who needs it | mechanism |
| --- | --- | --- |
| `-m module` | pip-audit's `pip --version`, virtualenv seeding | payload-index lookup, runpy, `_main_impl` route-around |
| `-c script` | virtualenv/pybuilder introspection one-liners | python-syntax guard, in-process exec |
| `-W ignore -` stdin scripts | hatch's environment probes | flag scanning, stdin exec, bare `-` falls through |
| `<script>.py` re-exec | pip's build subprocesses (`__pip-runner__.py`) | scoped to payload tree, degrades through module mapping |
| venv prefix rebasing | pip installs into venvs | /proc/self/cmdline survives argv rewrite (linux-only) |

Two structural lessons:

1. **The island shim is mandatory for pip-vendoring closures.** pipx4 vs pipx5: identical vtree,
   identical compiler — without the tokenize preamble the entry goes native-eligible, deep
   analysis reaches pip's vendored `metadata/_json` and crashes lowering (#2516 span family).
   With the shim the same closure compiles clean.
2. **False-positive scoping is the design constraint.** Every emulation shape is gated so
   application arguments can never collide: scripts must live inside the payload tree, `-`
   must follow consumed interpreter flags, `-c` bodies must parse as python.

Platform note: prefix rebasing is linux-only (/proc); the cross-platform answer is argv[0]
capture in the C boot layer — follow-up design work, not a correctness gap on linux.

## Reproducibility milestone (2026-12-25)

`pip install pyscriptc` (0.13.1, published this morning) compiles a working binary end-to-end —
verified with a trivial program on the spike box. Caveat: published 0.13.1 predates the island
fidelity arc (#2520 resources, #2521 interpreter emulation); spikes currently run on the master
worktree. Once 0.13.2 ships with those, every spike in this repo becomes reproducible by anyone
with pip. The upstream pitch then is fully self-service: maintainer installs, vendors, compiles,
compares — no trust required.

---

# Second cycle synthesis (2026-12-25)

The corpus widened to ~70 spiked projects with wave-based neighbor
discovery. Three compiler-side arcs landed or are in flight from the
evidence this loop produced, and the funnel shape changed fundamentally.

## What the loop proved

**The compile-side wall barely exists for pure-python applications.**
The tokenize-probe shim (vendor pattern: force the entry module onto the
island lane and the whole closure rides along) converted every
refusal-class and crash-class compile gate in the corpus except two
counterexample instances (poetry's lowering-phase crash, ipython's
deep-analysis cascade — both mechanisms evidence on #2518, the proposal
for a first-class `--island-entry` flag).

**The fences that remain are runtime-fidelity, not compilation.** And
three apparently separate fence families turned out to share one root:
the payload's `.py` files never staged into the data tree. Submodule
enumeration (django/flask plugin discovery), `.py`-as-data reads
(virtualenv activation templates, ansible ansiballz), and
`inspect.getsource` all degrade from the same absence. The reversal
(pyscriptc#2531) is a single exclusion line; django converts end-to-end
with it (startproject + runserver answering live HTTP).

**The environment-management tool class is effectively open.** The
frozen-interpreter emulation arc (merged as pyscriptc#2521) answers the
re-exec shapes venv/virtualenv/pip/hatch/pipx/pipenv probes use:
`-m`/`-c`/script-path/stdin/flag-scanning, plus venv-aware prefix
rebasing. hatch, pipx, tox, pipenv all run their core workflows.

**Distribution shape is settled**: `--embed-python bundle --onefile
--strip-runtime` produces a true single file (~14MB fixed interpreter
cost, extraction cache once per binary version). The economics are
size-negative for ultra-light closures and strongly positive past a few
dependencies; the honest numbers live in
`metrics/bundle-honest-sizes.md`.

## Conversion highlights (all byte-exact-class unless noted)

- **pytest** — pass/fail/fixtures/parametrize byte-exact incl exit codes
- **django** — runserver answers live HTTP (with #2531)
- **flask** — dev server answers live HTTP
- **yt-dlp** — extraction byte-exact, download bit-identical
- **sqlite-utils, black, pylint, radon, mkdocs, sphinx, cookiecutter,
  isort, flake8, invoke, commitizen, litecli, pgcli, bilix** — see
  `spikes/` for per-project evidence
- **hatch / pipx / tox / pipenv** — env-management core workflows

## Honest negatives that shape the roadmap

- **True extension cores with no pure fallback** (pydantic-core,
  cryptography, numpy, nh3) are the hard wall: copier, fabric, twine's
  check path. This is the extension-module offload territory, not the
  island lane's.
- **nox** is one artifact away: venv creation works, `session.run`'s
  subprocess capture dies on a stdout-buffer interaction unique to nox.
- **ansible** needs the staging fix for ansiballz plus cryptography
  exclusion means vault degrades — partial conversion at best.
- **pip-tools / pypa/build / pipdeptree** — deep pip-internals fidelity
  gaps recorded with evidence shapes.

## Post-pause priority, revised by corpus evidence

1. **pyscriptc#2531 (the .py-staging reversal)** — highest leverage per
   line in the program's history: three fence families, one line.
2. **pyscriptc#2529 (transitive exclusion pruning)** — unblocks every
   requests-vendoring closure with mypyc-wheeled transitive deps.
3. **#2518 (the `--island-entry` flag)** — retires the shim, settles the
   fork mechanism the two counterexamples expose.
4. The crash-class correctness bugs (#2516 span-synthesis, #2517
   lowering KeyError) as correctness work rather than gate work.

## Third cycle synthesis (2026-12-25 afternoon)

the compile-side wall shape changed again. after #2521 (emulation), #2525 (group resources), #2529 (transitive exclusion), #2531 (.py staging), #2532 (stdout dunder), #2534 (slot refusal) the queue no longer dies in compiler internals - it dies at exactly one place: the mixed-plane seam (#2536). vendored closures statistically guarantee a compiled/island split across their modules; the crossing refuses and no force-all-island flag exists. fastapi/pydantic is the marquee instance; the same wall stands in front of every large closure whose modules are unevenly lowerable.

the seam is now the highest-ROI compiler item by a wide margin: one capability (force-all-island routing, or seam tolerance in the island->compiled direction) unblocks the entire pydantic/fastapi ecosystem plus a tail of large closures. second is the emit duplicate-collision class (#2537, textual) - smaller blast radius but a hard crash in a fully-pure closure.

the open theoretical question behind the seam: extension .so loading in embed-bundle payloads. pydantic-core is a rust extension; even with the seam closed, whether the island loader can bind a .so against the statically embedded libpython is unproven. if it cannot, the pydantic ecosystem stays fenced regardless and the honest answer is the pin-route (fastapi<0.100 + pydantic<2) or the compile-native serve/App migration path. the probe ordering matters: close the seam first, then the .so question becomes measurable.

## Fourth cycle synthesis (2026-12-25 evening): the force-island conversion event

after `--force-island` landed the conversion rate went from selective to
near-total. single afternoon-evening cascade, all byte-exact: fastapi,
pydantic 2.x standalone, pydantic-settings, faker, textual, sqlmodel,
openai, anthropic, boto3, cattrs, celery, jinja2, rich, werkzeug, drf,
whitenoise, redis-py, pymongo. the count of behavioral passes crossed 95.

what the cascade proves:

1. **the seam (#2536) was THE wall for the ecosystem era of the program.**
   every pydantic-ecosystem project, every web framework with a plugin
   closure, every SDK with a validation layer - all fenced by the same
   statistical plane-split. force-island trades native speedups these
   closures were never going to get anyway (their hot paths live in
   extensions: pydantic-core, jiter, cryptography) for a compile that
   always answers.

2. **rust extensions in-payload are the quiet enabler.** pydantic-core,
   jiter, cryptography+cffi all load from the onefile extraction cache
   with zero host dependency. the PS4302 refusal premise ("a bundle
   carries pure Python only") is outdated for the vendored shape - the
   host-scan refuses what the payload would happily carry. this is now
   the top artifact-shaped compiler friction: whack-a-mole excludes on
   every compile (hypothesis/mypy/charset-normalizer).

3. **the vendoring practice matters more than compiler features now.**
   full-pip-closure vendoring (diff site-packages vs vtree) eliminates
   the ModuleNotFoundError iteration loop; runpy shims replicate `-m`
   execution for console scripts that misbehave under direct import
   (poetry); `__main__.py` naming is load-bearing.

4. **what still fences**: process-model shapes (ansible's ansiballz
   worker fork hangs - not payload, not extensions, but fork+exec
   semantics of the module-shipping machinery), GUI/eventloop binds
   untested, and the host-scan/PS4302 artifact family above.

5. **honest framing check**: island binaries are same-interpreter
   packaging. the pitch upstream is size/cold-start/no-tempdir-unpack,
   never native compilation. binaries run 13-32MB for real closures
   (vs 60-180MB venvs) with byte-exact behavior as the validation bar.

## sizing correction of record (2026-12-25 evening)

early spike one-pagers report host-mode binary sizes (3-8MB typical) - those
binaries require a host libpython and are NOT the distribution shape. the
proper onefile shape adds the embedded CPython runtime payload: real closures
measure 13-32MB. all launch-facing numbers must come from the proper shape.
the pip-venv comparisons shift accordingly: for dependency-light closures the
size story is near-parity (ssh-audit 13.8 vs 15MB), for heavy closures a win
(fastapi 21 vs 60+MB, boto3 32.5 vs 181MB class). the distribution story -
zero install, no python on target, no per-launch unpack - is unchanged and is
the actual pitch.
