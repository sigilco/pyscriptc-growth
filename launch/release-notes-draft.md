# Release notes draft: v0.13.2rc1 / tag v0.13.2-rc.1

*Drafted 2026-12-28 against master `e6e48403` and refreshed 2026-12-30 through master `1039d876a`.
The first dry-run release bar confirmed the rc numbering and the previous base commit. Regenerate the date, base and commit list at cut time.*

## Headline

This release carries the island-lane distribution arc: real-world Python programs, including
yt-dlp, sqlite-utils and ssh-audit, have been packaged as single-file binaries that run with no
python on the target machine and do not unpack themselves to a fresh temp dir per launch. In the
public validation corpus, 97 distinct projects were assessed and 77 reached a
behavioral-validation verdict against CPython on the tested surface, including error paths where
tested: https://github.com/sigilco/pyscriptc-growth

## The distribution arc (island lane)

- **`--force-island`** (#2539): route the whole program to embedded CPython, skipping
  compile-native analysis. This is the coverage lane for real-world closures. Compile time drops
  because the catalog and lowering passes skip.
- **Payload `.py` staging** (#2531): submodule enumeration, `.py`-as-data consumers
  (virtualenv's `activate_this.py` class), and `inspect.getsource` all work in payloads.
- **Frozen-interpreter emulation** (#2521): `-m`/`-c`/script-path/stdin shapes, venv prefix
  rebasing, SIGPIPE fidelity and extensionless payload scripts. Environment-management tools
  in the corpus exercise their core workflows through this lane; tox, hatch, pipx and pipenv have
  public evidence pages, and nox is recorded in the metrics ledger.
- **Resource staging** (#2520, #2525): `importlib.resources` reads package data in payloads,
  including plane-split group closures.
- **`stderr=STDOUT` subprocess shape** (#2532): the boot rewire no longer leaves
  `sys.__stdout__` pointing at a detached husk.
- **Vendored closures satisfy themselves** (#2545): the host scan no longer stages, or
  hard-refuses on, the compiler host's same-named distributions over vendored units.
  This ends scan-junk payload corruption and repeated `--bundle-exclude` additions.
- **HOME-less environments** (#2544): onefile binaries fall back through TMPDIR to a per-uid
  cache root. Bare containers, systemd units and distroless deploys work.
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
- **Runtime correctness** (#2577, #2578): regular expressions match over code points and follow
  CPython empty-match and fullmatch behavior; boolean runtime helpers use the correct i64 ABI;
  `wfile.write` returns the written byte count.
- **Static musl transcendentals** (#2762): statically linked musl binaries no longer carry the
  glibc-only libm forwarding shim, fixing crashes and hangs in `math.exp`, `math.log`, `math.log2`,
  `math.log10`, `math.sin`, `math.cos` and `math.tan` while glibc targets keep bit-exact system-libm
  results.
- **WASI invocation discoverable** (#2579): `build --help` and getting-started now carry the exact
  wasm32 WASI target spellings, the required `--emit bin`, the wasmtime invocation, and the
  native-only/browser boundary.
- **Browser-callable WASI libraries** (#2667): `--emit lib --target wasm32-wasi-musl` now uses the
  wasm runtime object set instead of desktop objects that import `fork`/`execvp`, and writes a
  `libpyscriptc.wasm` reactor whose typed exports a web host can call after `_initialize()` and
  `ps_bind_init()`.

## Consumer performance and correctness train

- **String and bytes ownership** (#2681): element reads and slice comparisons release the input
  references and slice temporaries they touch, so long-running native and WASI services no longer
  grow linearly when scanning large strings or byte strings.
- **Scalar list reads** (#2682): `list[int]`, `list[float]` and `list[bool]` element reads use an
  inline bounds-checked lane in the native and MIR emitters, removing the per-access call cost from
  numeric inner loops while preserving negative-index and `IndexError` behavior.
- **Reverse Unicode string walks** (#2704): descending indexing, slicing and negative-step slices on
  non-ASCII strings continue from the last code-point offset memo, moving a 20,000-step scan over a
  one-million-character string from 13.7 seconds to 0.0065 seconds natively in the rehearsal receipt.
- **WASI allocation churn** (#2705): wasm targets skip the sanitizer-only ownership root-set hash and
  mutex work, moving a one-million list-construction receipt from 0.1325 seconds to 0.0906 seconds
  under wasmtime while native sanitizer anchoring stays unchanged.
- **Consuming string slices** (#2706): step-1 slice copies seed the string scan facts their bounds
  already know, so loops such as `rest = rest[50:]` do not rescan every fresh backing. A
  300,000-codepoint mixed-width receipt moves from 0.204 seconds to 0.046 seconds under wasmtime and
  from 0.136 seconds to 0.056 seconds natively.
- **String-slice comparisons** (#2707): step-1 forms such as `s[i:i + 10] == needle` compare the
  contiguous UTF-8 range in place rather than allocating and copying the slice first. The
  one-million-character consumer-shaped receipt moves from 0.067 seconds to 0.037 seconds natively
  and from 0.121 seconds to 0.068 seconds under wasmtime.
- **Slice evaluation order** (#2708): the object being sliced now evaluates before its bounds, so
  side-effecting slice expressions follow CPython's observable order.
- **Scalar list writes** (#2714): `list[int]`, `list[float]` and `list[bool]` element writes use an
  inline bounds-checked lane in both emitters while preserving exact negative-index, `IndexError`
  and live membership-index behavior. Write-dominated numeric loops measure about 10x faster
  natively and about 7x faster under wasmtime.
- **Scalar list appends** (#2716): appending to a flat numeric list with spare capacity stores the
  scalar cell in line, while growth and live membership indexes keep the runtime path. Refill-style
  numeric buffers measure about 2.5x faster natively and about 3x faster under wasmtime.
- **Reverse substring scans** (#2683): `str.rfind` and `bytes.rfind` scan from the end, removing the
  quadratic backward-search exposure while preserving overlapping-match and range semantics.
- **WASI binding ABI and reactor size** (#2684): `ps_bind_alloc` now uses the pointer-width carrier
  that `ps_bind_free` already consumed, so wasm32 hosts pass ordinary JavaScript numbers rather than
  BigInt at the allocation boundary; shipped wasm libraries also strip debug sections during linking.
- **Ranged affix tests and object reverse** (#2685): `startswith` and `endswith` accept CPython's
  start and end bounds for strings and bytes, and `list.reverse()` accepts lists of user-class
  objects.
- **Optional dynamic values** (#2686): `object | None` uses the existing dynamic-value representation,
  so optional JSON-loader style values can narrow and return `None` without the old lowering fence.

- **Dynamic container values** (#2593): `Any` inside lists and dictionaries materializes as the tagged
  dynamic-value representation instead of reinterpreting slots, widening heterogeneous container support
  while keeping wrong-arm projections honest.
- **Tuple-keyed dictionaries in MIR** (#2595, #2597, #2600): tuple-key records carry correct ownership,
  negative-zero and NaN key behavior, and construction-only exception captures in the opt-in MIR lane.
- **Compile and bundle surface** (#2665): vendored native extensions ride in island bundles,
  `--no-host-deps` suppresses compiler-host site-packages fallback for self-contained bundles,
  strict-posture hosts honor explicit `--no-strict`, and retired compatibility spellings leave the CLI.
- **FFI link vocabularies and target selection** (#2647, #2649): manifests can spell macOS frameworks,
  framework search paths and MSVC `.lib` inputs, with the Accelerate example covering the framework path;
  target-specific `[link.<target>]` rows select the effective link inputs, and compile reports now audit
  those same selected inputs in `backendBindings`.
- **Runnable wasm artifact guidance** (#2663): omitting `--emit bin` on a wasm target now prints the
  exact correction instead of silently leaving a textual LLVM artifact.
- **Stdlib pure-call row migration** (#2703): the demonstrated scalar, container, logging, sys, base64,
  math, urllib, re, time, datetime, shutil and hash constructor rows move into generated lowering rows,
  making that demonstrated surface data-driven rather than handwritten.
- **Sequence scalar MIR lanes** (#2644): `list(str)` expands characters into one pre-sized result and
  dynamic `str` repetition enters the MIR lane, avoiding iterator temporaries and repeated append growth
  while preserving byte-exact string behavior. A 500,000-character receipt measures `list(str)` at 15.93 ms
  compiled versus 46.08 ms for the previous comprehension shape.
- **Release asset integrity** (#2709, #2710, #2717): tag-triggered drafts pin and verify their tag,
  benchmark assets wait for the draft instead of vanishing, and `sha256sums.txt` checksums each bundle
  asset exactly once.
- **Raw ONNX output bytes** (#2635): output tensors now always carry owned `raw` payload bytes, and
  `InferenceSession.run_raw` returns that metadata and payload without materializing one Python object
  per output element; `run` keeps the compatibility behavior.
- **TOML temporal scalars** (#2638): TOML date, time and datetime scalars lower instead of raising
  `ValueError`, represented as normalized strings whose print shape matches CPython. The remaining
  type-sensitive representation difference is explicit divergence D131.
- **Compile discovery and browser payload cost** (#2591, #2669): sibling-module discovery in crowded
  directories now scales with plausible module names rather than every unrelated artifact (0.512 s to
  0.032 s in the 22,000-file receipt), and the browser compiler replaces its clang object step with a
  wasm-only LLVM ir2obj artifact, saving 4.5 MiB compressed while preserving object and linked-output
  hashes.

## Native lane increments

- **Async loop boundary, deterministic clock and reverse bridge** (#2734): `asyncio.run` now follows
  CPython's stop-callback ordering boundary, an unfinished root can no longer let the loop return merely
  because every cooperative primitive is parked, and an opt-in deterministic virtual clock handles
  timer-only loops. `loop.call_soon_threadsafe` and `asyncio.run_coroutine_threadsafe` now cross into the
  loop thread through a generation-checked synchronized FIFO with explicit ownership fences for containers,
  class instances and mutable callback arguments; wasm keeps the no-working-pthreads refusal.
- **Zero-cost `NewType` and refinement proofs** (#2729): scalar `NewType` declarations now compile as
  distinct compile-time types with the base representation unchanged, including chained phantom types,
  containers and optional arms. Nonzero integer proofs also flow through loop guards until the exact
  rebinding statement, so guarded division compiles without a spurious zero test while rebinding still
  preserves CPython `ZeroDivisionError` behavior.
- **Closed-world class and Protocol dispatch** (#2724): base-typed and Protocol-typed method, property
  and dunder calls now dispatch on the receiver's exact runtime layout, including structural Protocol
  conformance, nominal primary-chain substitution, cross-module overrides and exact evaluation order.
  Runtime metaclass machinery, monkeypatching, instance dictionaries, runtime class objects, Protocol data
  attributes and reflected-operator priority remain explicit fences.
- sys.getrefcount lowering (#2486); enum member `.value` through variables (#2475);
  dataclasses.asdict static unroll (#2492); bytearray kind slice 1 + split/rsplit (#2489 #2498);
  KMP substring scans close the quadratic find/count exposure (#2476 #2478);
  list concat/repeat counted in the mir lane closes the 449MB leak (#2499);
  utf8 scan word-at-a-time, 8x on concat-heavy loops (#2506);
  owned hash family covers blake2/sha3 with 12x streaming performance (#2414);
  container slot sizing refuses instead of crashing (#2534);
  mixed positional/keyword spread `super()` calls refuse instead of miscompiling (#2561);
  Task-class asyncio collision fix (#2507).
- Packaging: prebuilt runtime object tier removes first-compile cold cost (#2474);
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

## Known performance regression

- Synthetic constant-string loops regressed with the v0.14 ownership instrumentation now riding
  this line: controlled same-host A/B measurement shows `len(sys.version)` and full `sys-const`
  loop medians at 1.31x and 1.38x the pre-instrumentation compiler, while integer-only loops do
  not regress. This is launch-visible as a known microbenchmark cost, not a correctness or startup
  regression; the focused fix is tracked as #2765 under the v0.14 memory rearchitecture.

## Known correctness issues (conditional insert — include only if the rc call ships with them open)

*Prepared 2027-01-02 ahead of the rc call; both issues are pre-existing on the exact rc commit
`3adfea00`, both affect only the default non-strict compile path, and `--strict` compiles are
unaffected. Drop this section if the rc call holds for the fixes instead.*

- **Module-global multiplication mutations print stale values in default compiles** (#2901):
  in a non-strict compile, a module-level variable updated through a multiplication shape
  (`x = x * k`) can be demoted to the embedded interpreter, and the mutation does not reach the
  native module slots, so later native reads print the value from before the mutation. Addition
  and subtraction update shapes are unaffected, and `--strict` compiles compute the correct
  value. Workaround: compile with `--strict`, or accumulate through addition-shaped updates.
- **Callable-annotated module-scope decorators crash the default compile** (#2908): a decorator
  whose annotation is a `Callable` type, applied at module scope, aborts a non-strict compile
  with a `KeyError` instead of a diagnostic. Unannotated decorators compile correctly in both
  modes, and `--strict` compiles are unaffected. Workaround: compile with `--strict`, or drop
  the `Callable` annotation from the decorator.

Both fixes are v0.14 design work tracked in the v0.14.0 milestone.
