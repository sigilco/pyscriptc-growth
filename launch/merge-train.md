# Merge-train assessment for the green non-stacked PRs (2026-12-27)

Scope: the 33 green non-stacked mergeable PRs #2584, #2586, #2587, #2588, #2589,
#2591, #2592, #2593, #2603, #2605, #2607, #2609, #2619, #2627, #2632, #2633, #2634, #2635, #2636,
#2637, #2638, #2639, #2643, #2644, #2645, #2646, #2648, #2652, #2654, #2656, #2659, #2660
and #2661. This list excludes every registered stack.

Numeric order is the right first-order dependency order, with #2585 now closed because #2665 is the stronger duplicate for #2527 and #2590 closed because #2709 is the stronger duplicate for #2273. A local merge simulation against master
`0db088ef` merged cleanly through #2592. These are the expected intervention points if the owner
approves the full train:

1. After #2592, #2593 conflicts only in generated census pins. Regenerate; do not hand-merge them.
2. After #2593, #2607 conflicts only in generated census pins. Regenerate.
3. At #2632, keep both census explanatory comments in `tests/test_census_self.py` and regenerate
   the sdk pin. The conflict is real but mechanical: #2593 moves the pin 57 -> 58 while #2632's
   annotation pass moves the old base 57 -> 51, so only regeneration can establish the combined value.
4. #2634 no longer needs the `#2585` semantic union because #2585 is closed. Keep it ahead of
   #2665; if #2665 is then accepted, its compile-option count and CLI census pin need the semantic
   union with the retired-option spellings rather than a textual pin edit.
5. #2638 and #2593 both use divergence D131. Under numeric merge order #2593 owns D131. Renumber
   #2638 to D132 only after #2593 lands; doing it earlier breaks the consecutive-number test on
   master. The renumber includes the probe filename and references, not only the ledger rows.
6. #2643 conflicts only in generated census pins. Regenerate.
7. #2644 has one adjacent `_rt_call_shape` insertion conflict in `src/pyscriptc/mirlower.py`. Keep
   both the `list(str)` and `str_repeat` rows, then regenerate the affected census pin.
8. #2659 has a trivial end-of-file union with #2627 in `tests/test_ci_workflow.py`: keep both test
   functions. The `re` import is already shared in the combined file.
9. After those interventions the rest of the train is textually clean in the full sequential
   simulation: #2645, #2646, #2648, #2652, #2654, #2656, #2660 and #2661 merge without conflicts.
10. #2654 and #2659 both touch the Windows support docs but disjoint hunks; the full simulation
   merged them cleanly. Their combined text remains complementary: host binaries are x86_64-only
   while the pure-Python wheel install chain is CI-verified on Windows x86_64.

Post-train master update: #2667 landed after the first simulation. Merging current master into the
completed train produces one extra `tests/test_census_self.py` union: #2667 and #2648 each move the
line ceiling from 143k to 144k with different explanatory comments. Keep both comments and one 144k
assertion; the combined final tree measures 143,558 lines, so the shared ceiling is honest.

Post-train candidates: #2665 is the accepted #2527 implementation and follows #2634 with the semantic union above. #2663 is outside the original train scope because it is the v0.14 WASI-discoverability
fix. It is now fully green; if the owner adds it after the train, the only extra intervention is
a semantic union in `docs/reference/cli.md`: keep #2634's retired-`PYSC_LINKER` environment text while
taking #2663's four-WASI-target `--emit bin` paragraph, then regenerate the `pyscriptc.cli._main`
census pin. The #2516 span-synthesis fix needs no post-train candidate: #2584 already carries it as
the first PR in the train.

Consumer-patch integration evidence, current master `e6e48403`: the six green consumer-reported PRs
merge serially in numeric order #2681, #2682, #2683, #2684, #2685 and #2686. The only textual conflict
is the generated `pyscriptc.emit.llvm._exprs` census pin when #2682 follows #2681. Regeneration gives
the combined value 152 (master 142, plus the disjoint 7 and 3 shard movements); never hand-merge that
file. After that regeneration the remaining four merges are textually clean. The combined tree passes
the six patches' targeted union, 76 passed and 4 skipped, and `tests/test_census_self.py` passes under
the existing 144k line ceiling. This simulation does not include the 35-PR train, so treat it as the
consumer-first integration path rather than proof of the post-train order.

Follow-up performance candidate #2704 is fully green and independent of the row stacks. It touches only
`ps_rt.c`, one runtime test file and one new differential probe; pairwise `git merge-tree` checks are
clean against each of #2681 through #2686, including the two other `ps_rt.c` patches. It can therefore
join the consumer-first path after #2686 without a generated-artifact intervention, subject to the
normal fresh CI pass after the base moves.

Follow-up wasm allocation candidate #2705 is independent of #2704 and the row stacks. It touches only
`ps_objcore.zig` plus one new differential probe, so it has no generated-artifact intervention. A
pairwise `git merge-tree` check against #2704 is clean. Subject to green CI, it can join the same
consumer-first tail after #2704; keep the fresh-CI requirement because runtime object layout affects
every target lane.

Follow-up slice-scan candidate #2706 is also independent of the row stacks. It touches `ps_rt.c` plus
one new differential probe, has no generated-artifact intervention, and its pairwise `git merge-tree`
checks are clean against #2681, #2683, #2704 and #2705. It can join the consumer-first tail after
#2705, subject to fresh CI after the base moves.

Follow-up slice-comparison candidate #2707 is likewise independent of the row stacks. Pairwise
`git merge-tree` checks are clean against #2683 through #2686 and #2704 through #2706. Against #2681
and #2682 the only textual conflict is the generated `_exprs` census pin, never a source hunk; a
scratch merge in consumer-first order regenerates that pin to the measured combined value 159 and
passes the six focused slice-compare/runtime-declaration tests. Its rerun is fully green including
`ci-ok`, so it can join the tail after #2706 subject to the same fresh-CI rule. By contrast, the
#2705 and #2706 full-workflow reruns still produced zero-step macOS job cancellations, so those two
needed a later capacity retry rather than code repair. The retries have now made both fully green
including `ci-ok`. #2708 is also fully green including `ci-ok` after its census-pin repair and the
same capacity retry.

Consumer-first combined-tree validation, current master `e6e48403`: a scratch merge of #2681 through
#2686 in numeric order plus #2704, #2705 and #2706 needed only the documented `_exprs` census-pin
regeneration to the measured combined value 152. The resulting tree passes 77 targeted tests with 1
skip, including the string/unicode/slice, scalar-list, wasm and census selection. Its allocation-churn,
reverse-unicode and slice-scan probes are byte-exact against pinned CPython on stdout, stderr and exit
0 natively and under wasmtime. The exact #2674 one-million-character repro exits 0 in 0.03 seconds
with 2,944 KB peak RSS natively. A five-million multiply-add repeat loop measures about 331M
multiply-adds/s under wasmtime and 621M/s natively on the combined tree, so the numeric-access part of
#2677 is no longer the 27-43M/s shape reported before #2682.

2026-12-28 validation: a fresh latest-check scan still shows all 35 open, mergeable and green after
discarding superseded authorship-guard attempts. The macOS embed cancellation on #2656 has also been
rerun successfully, leaving no live cancellation in the train.

Release-critical candidates #2709 and #2710 are independent of the compiler and consumer tail.
#2709 touches only `release.yml` and the release-only step tests; #2710 touches only `bench.yml`
and the same test file. They are not textually trivial: both add a `_named_run_script` helper with
different signatures. The validated resolution keeps #2710's generic helper and passes `RELEASE_YML`
as its first argument in #2709's test. With that resolution, #2709 + #2710 + #2717 merge cleanly and
12/12 release-step tests pass. They should join before the next rc because #2709 pins, repairs and
verifies the draft-release tag for #2273 while #2710 keeps the same-tag bench race from dropping the
release's benchmark assets. #2709 is fully
green including `ci-ok` after the successful serial Apple retry; #2710 is now fully green the same way.
Release-critical candidate #2717 touches only `release.yml` and the same release-only test file. It
prevents the v0.12/v0.13 duplicate runtime rows in `sha256sums.txt` and is now fully green including
`ci-ok` after one capacity-probing serial Apple retry succeeded when the repository queue emptied.
CI-capacity candidate #2711 is also independent of the compiler tail. It touches only `ci.yml` and
its static workflow test, keeps the same Darwin and iOS coverage, and halves the number of queued
macOS jobs per PR. It is not release content, but merging it before the next implementation batch
would reduce the manual retry loop documented in `design/macos-capacity-2026-12.md`. Its first
serial Apple retry is now fully green, including the combined Darwin/iOS lane and `ci-ok`.
#2627 already carries the smaller classifier fix that keeps prose-only `ARCHITECTURE.md` edits out
of the full matrix without weakening the conservative `.github/` classification. A duplicate opened
as #2712 was closed without merging.
#2619 already removes the repeated stale-authorship artifact by reading the current PR body rather
than the frozen pull-request event payload. A duplicate opened as #2713 was closed without merging.

Performance stack #2715 (#2682, then #2714, then #2716) is the numeric list-access lane. #2682 was
already fully green before stacking. #2714 adds scalar list writes with exact negative-index and
IndexError behavior, keeps live membership indexes valid, measures about 10x faster native plus about
7x under wasmtime on write-dominated loops, and is now fully green including `ci-ok` after the serial
Apple retry. Its pairwise merge with #2707 has clean source hunks; the only textual conflict is the
generated `_exprs` census pin, so whichever lands second regenerates that pin rather than hand-merging
it. It is release-adjacent performance scope, not release critical path unless the owner accepts the
consumer-performance cluster. #2716 extends the same lane for spare-capacity scalar appends; its
scratch integration behind the consumer cluster through #2707 plus #2714 needed only that generated pin
regeneration (combined measured `_exprs` value 160), then passed 308 focused tests with 10 skips, the
scalar-write differential probe as `MATCH`, the census pin test, lint, and the new `numeric:refill`
scaling receipt byte-matched against CPython. The exact #2674 one-million-character repro still exits 0
in that integrated tree: 0.03s and 2,944 KB peak RSS natively, 0.08s and 33,808 KB under wasmtime.
#2716 is now fully green including `ci-ok` after the serial Apple retries recorded in
`design/macos-capacity-2026-12.md`.

Registered-stack readiness at the same scan:

- Runtime ABI seam stack #2612 (#2602, #2611, #2615, #2617, #2621, #2623, #2625, #2629, #2631):
  every layer is mergeable with checks green bottom-to-top.
- Windows island stack #2658 (#2653, #2657): both layers are mergeable with checks green.
- CI perf-gate stack #2642 (#2640, #2641): both layers are mergeable with checks green.
- FFI link-input stack #2650 (#2647, #2649): #2647 is green and mergeable; #2649 is green but
  conflicts with its parent branch, so it needs the normal ready-to-merge cascading restack, not an
  early manual rebase.
- ARC stage-3 stack #2598 (#2595, #2597, #2600): #2595 and #2597 are green and mergeable; #2600 is
  green but conflicts with its parent branch, same cascading-restack rule.
- Dynval stack #2558 (#2548, #2553): bottom #2548 conflicts with master even though its checks are
  green; it stays post-release scope unless the owner widens scope and approves the restack cost.
- Lowering-row stack #2672 (#2664 through #2703): #2664 through #2695 and #2697 are mergeable with
  checks green. #2696 and #2698 through #2703 fail only the stale `re.sub` stubs-registry artifact
  that is repaired in #2695; their branches predate that lower-stack repair. Do not cherry-pick the
  repair upward. If the owner approves the stack, merge from the bottom and let GitHub restack the
  upper rows onto the repaired base before evaluating them.
- ARC hardening PR #2557 is outside the registered stacks, mergeable and green, but remains
  post-release scope under the freeze unless the owner widens v0.13.2.

Practical consequence: do not batch-merge the whole list blindly. Merge serially, rebase the next
PR after each landing, regenerate generated artifacts at the points above, and wait for the
required checks after every rebase. Most intervention points touch compiler files, so treat the
full-matrix reruns as part of the merge-train cost.

Follow-up slice evaluation-order candidate #2708 is independent of the consumer and row stacks.
Pairwise `git merge-tree` checks are clean against #2681 through #2686 and #2704 through #2707.
It corrects a pre-existing CPython-order divergence rather than a performance shape, so it should not
be folded into #2707; if accepted, it can join the tail after the consumer-performance cluster.

2026-12-29 owner scope expansion: after the six consumer patches, the owner explicitly shifted the
session to reviewing, closing and merging the roughly 100-PR backlog. The v0.13.2 freeze note in
`release-decision.md` is therefore no longer the active constraint; every merge still needs the
post-wave quickstart, comparison and exact-commit rehearsal refresh before any rc parent is chosen.
The first backlog wave merged #2557, #2584, #2586-#2589, #2591, #2603, #2605, #2609, #2619, #2632,
#2635-#2639, #2645, #2646, #2648, #2652, #2654, #2656, #2660, #2661, #2669, #2670 and #2707,
reducing the open queue from 99 to 59. Conflict repair then continued on #2592, #2593, #2607,
#2627, #2634, #2640, #2643, #2644, #2653, #2659, #2664, #2665 and the #2715 scalar-list stack.

2026-12-29 second wave: merged green runtime ownership PR #2595. The resulting generated-pin conflicts in
#2592, #2607, #2634, #2653 and #2665 were regenerated and pushed rather than hand-edited; #2597 is being
rebased onto the squashed ownership lane next because it is the dependent tuple-key MIR slice.

2026-12-29 third wave: merged green stack bottoms #2647 (FFI framework/MSVC link inputs) and #2602
(runtime-ABI MIR ownership rows). #2649's semantic merge resolution was validated against its original
branch diff, regenerated census pins and pushed; the key non-textual overlap was the example moving
Accelerate out of the top-level manifest into `[link.macos]`, so the merged tree must not carry both
rows. #2611 restacked automatically onto master after #2602. #2548 was closed without merging as the
weaker duplicate of #2593; #2553 stays open because it carries additional f-string, enumerate/zip and
comprehension scope that #2593 does not implement.

2026-12-29 queue policy: merge the independent master-targeted lanes before the long registered-stack
bottoms where possible. Landing #2611 or #2664 restacks eight or eighteen upper rows respectively and
immediately multiplies CI demand; their upper-stack queued runs were force-cancelled because GitHub
will invalidate them on the cascading restack anyway. This cancellation is capacity triage only, not
a negative review of those lanes. The release repairs #2710/#2717, the correctness lanes #2592/#2597,
#2607, #2727 and #2730, and the performance lanes #2643/#2644/#2714 are ahead of the long row train.

#2722 terminal consolidation required two real review repairs before it can merge: the compiled POSIX
shim consumed the application wake byte but then blocked on stdin instead of surfacing value 257, and
the input decoder accepted malformed UTF-8 far enough for an out-of-range scalar to crash `chr` while
the interpreted wake pipe treated every signal as a resize. Commits `8fe82b65` and `4bed8bcb` fix those
lanes. Local validation after the repairs: the compiled/interpreted wake receipt is byte-identical, the
input protocol matrix is byte-identical including malformed UTF-8, the resize receipt passes in both
worlds, the vtlib xterm conformance corpus passes 64/64 in both worlds, and the compiler TUI harness
passes 5/5.

#2597 tuple-key review found a master-visible runtime correctness bug before merge: tuple keys containing
`0.0` and `-0.0` compared equal but hashed differently, so the lookup raised `KeyError`. Commit
`9d84edb6` normalizes zero before hashing and extends the differential probe. Validation: the native
repro now prints CPython's `True`/`7`, the wasm32-wasi-musl repro matches, and `tuple_dict_keys` is a
byte-exact differential `MATCH`. The stale pre-repair CI run was force-cancelled as superseded.

Capacity triage 2026-12-29 09:20 UTC: force-cancelled the current full-CI runs of the milestone-`Future`
lanes #2640, #2649 and #2659. This is queue prioritization, not a negative review: the v0.14 release
repairs and correctness lanes were starved behind Future work, especially on the Windows runners. Those
runs can be requeued when the v0.14 candidates are merged.

Capacity triage 2026-12-29 10:15 UTC: the backlog had 367 queued jobs against about 17 concurrent
runners, so the active validation of every non-immediate lane was force-cancelled as queue
prioritization. The immediate batch is the release/capacity lanes #2710, #2717 and #2627 only; the
user-blocker, correctness and performance lanes (#2592, #2597, #2593, #2607, #2643, #2644, #2653,
#2665 and #2714) form the next requeue batch, and the async/side/terminal lanes follow. This is not a
negative review of the cancelled lanes.

2026-12-29 release repair wave: #2710 merged at 09:51 UTC and #2717 merged at 09:52 UTC after full green
CI. The apparent branch-policy block on #2717 was not the unattributed-change approval gate; the direct
API error showed the read-only PAT lacked `workflow` scope for `.github/workflows/release.yml`, and the
workflow-scoped gh credential merged it normally. #2592 and #2597 are the first requeued lanes in the
next batch.

2026-12-29 10:06 UTC: #2627 merged after its final zig smoke lane completed green. The next validation batch
now running is #2592, #2597, #2607 and #2714. The current #2716 branch still passes its scalar-list access
matrix locally (10/10), so it remains review-clean behind #2714. The #2659 conflict with master was a
mechanical adjacent-test conflict in `tests/test_ci_workflow.py`; the resolution keeps both the windows-wheel
assertion and the merged architecture-prose assertion and passes 4/4 workflow tests.

#2597 review found a second tuple-key correctness bug before merge: a tuple key containing NaN was unfindable immediately after insertion because packed float equality used `==` and NaN is unordered. Commit `888b391d` treats two NaNs with identical bits as the same key, the only reproducible value-semantics answer once packing copies the unboxed double, and extends the differential probe. Validation: native and wasm32-wasi-musl print the CPython same-key result `True`/`7`, `tests/test_mir_leaf.py` passes 191/191 and `tests/test_tuple_dict_keys.py` passes 12/12. The PR body now records the object-identity caveat. The stale pre-repair CI run was force-cancelled as superseded.

Backlog closure review 2026-12-29 10:20 UTC: #2387 closed as a stale cycle-collector spike, not a merge candidate. The zig runtime-core consolidation retired the C release implementations its hooks patch, it still traces only list/dict shells after class-instance counting landed, and review found scan-black restoration pushing children onto the outer scan worklist. The branch remains reference material; the ARC derisking note records the required stage-4 rework. #2553 closed because its base #2548 was superseded and closed; its f-string/enumerate/zip/comprehension scope remains tracked by open issue #2540 and should be ported after #2593 lands.
#2607 additional review validation 2026-12-29 11:15 UTC: the verifier-gate branch passes 231/231 targeted tests locally (`test_mirverify_negative.py`, `test_debug.py`, `test_mir_leaf.py`). Its substantive CI is green; the remaining red is only the cancelled zero-step macOS capacity lane. Separately, review of the #2597 failure root-caused a master integration gap, not a tuple-key defect: the ABI completeness gate lacked the `ps_str_slice` row after the slice work merged. Opened #2731 with the minimal ownership-row repair, validated 3/3 ABI-contract tests locally.
2026-12-29 11:30 UTC: #2714 merged after 37 green lanes. The automatic scalar-appends restack is locally validated at the new head (10/10 scalar-list access tests), but GitHub has not yet triggered pull_request CI for the restacked SHA. Conflict resolution pushed for #2593, #2597, #2644 and the dependent #2600: each was the mechanical census-pin collision from the moving master, regenerated with `scripts/repin_census.py`; targeted validation passed 101+1skip+1xfail for #2593, 203/203 for #2597, 192/192 for #2644 and 195/195 for #2600. Master itself was red from two independent integration issues: the ABI table missed `ps_str_slice`, and the Windows x64 native lane repeatedly timed out compiling the `subreturn` helper. #2731 now carries both minimal repairs together; #2732 was closed as folded into it. Superseded master/branch CI runs were force-cancelled to keep the queue focused.
2026-12-29 11:40 UTC: review caught two ABI-contract integration details before merge. #2643 now spells `ps_str_chars` as `PsSeq*` rather than `void*`; #2644 now carries the missing `ps_str_repeat` ownership row. The row's note was corrected after reading the implementation: zero-length repetition is allocated backing, not the immortal empty singleton. To prioritize the master repair, the pre-repair master CI and the lower-priority full matrices for #2593/#2597/#2643/#2644/#2716 were force-cancelled; they need revalidation after #2731 lands anyway because their current merge base cannot pass the ABI gate. #2731 is now the only full ci matrix left in the active batch.
2026-12-29 12:15 UTC: deeper review of #2593 found a real ownership/memory-safety defect in the dynamic-map copy path: `ps_dyn_copy_map` retained every key as though it were a `PsBuf`, so a concrete `dict[int, int]` crossing into `dict[int, Any]` read beyond the scalar key cell and could retain garbage. Pushed `9edba5e5`, retaining tuple-key records or string backing according to the actual key shape and adding an int-key regression test. Validation: 70/70 focused Any/dynval tests, ruff check and format clean. The new full CI matrix was force-cancelled before its jobs fanned out so #2731's master repair keeps the Apple lane; #2593 still needs a controlled post-repair CI run.

2026-12-29 12:34 UTC: #2597 review found one more tuple-key correctness defect: missing-key errors rendered float fields with `%g`, so `2.0` printed as `2` rather than CPython's `2.0`. Pushed `dcfcfaf8`, routing float fields through `ps_f64_str` and adding the regression test. Validation: the red test failed with `(2, 'x')` before the repair, then both focused tuple-key repr tests passed; the broader `test_tuple_dict_keys.py` + `test_mir_leaf.py` selection passed 204/204, with ruff check/format clean. The push is queued behind #2731's now-running serial Apple lane. #2731's second retry used the run-level `rerun-failed-jobs` endpoint so the macOS lane and `ci-ok` requeue together; that avoids the earlier manual `ci-ok` rerun gap.

2026-12-29 12:48 UTC: #2731 merged after its serial Apple lane and `ci-ok` passed, restoring the master ABI/windows parity lanes. Post-repair integration is now staged serially to avoid the Apple queue collapse: #2716 was merged forward locally and validated with 210/210 focused scalar-list/MIR tests plus 3/3 ABI-contract tests, then pushed at `503f502d`; #2597, #2593, #2643 and #2644 have master merged locally with focused validations green (204/204 tuple/MIR/ABI, 45/45 Any/ABI, 8/8 str-list/ABI, and 195/195 str-repeat/MIR/ABI respectively) but stay unpushed until #2716's Apple lane clears. #2592 also merged master cleanly; its payload-selection unit validation passes 4/4 and the relocation acceptance probe is running.

2026-12-29 14:15 UTC: #2716's post-merge CI exposed one mechanical integration failure, not a product defect: the compiler self-census measured 144,110 lines against the stale 144,000 ceiling after the master repair/ownership wave. The ceiling moved to 145k with the measurement recorded, the focused census test passed locally, and the repair was pushed as `79fdb3ab`; the superseded CI run `52523495283` was force-cancelled HTTP 202 so the fresh run owns the serial Apple lane.

2026-12-29 14:32 UTC: the fresh #2716 Apple lane started and passed; #2597's validated master-integration merge `6a5c3480` was then pushed under the serial policy and its CI is running. Backlog triage also closed #2550 unmerged because it is a stale bot-authored receipt snapshot incompatible with sole-owner authorship, and #2734's missing milestone metadata was corrected to v0.14.0.

2026-12-29 15:05 UTC: #2597 merged through the async stack endpoint after the full fresh matrix went green. #2593 was merged forward over that master, regenerated honestly (miremit 302/mirlower 575 after integration), validated 67/67 focused Any/dynval/census tests plus ruff, and pushed at `970946e6`; the superseded prior CI run was cancelled. #2600 was rebuilt onto post-#2597 master by cherry-picking only its owned construction-only capture commit, resolving the single miremit initializer conflict as the union with the scalar-list lane, regenerating census pins, and validating 10/10 focused tests plus ruff; its broader MIR validation is running. #2643 and #2644 were merged forward locally over the same master and are being revalidated before their serial pushes.

2026-12-29 15:27 UTC: #2593's two CI repairs are pushed at `4dd98f7c`: generated support/compat shards regenerated and validated 46/46, and the `list_append` scaling control grew from 50k to 500k because #2716 pushed the old workload under the timing floor; its fresh macOS lane passed. The validated clean #2600 rebuild was force-pushed as `eea29ad7` only after that Apple lane started. Parallel local integration now has #2643/#2644/#2723/#2727/#2729/#2724/#2611/#2649/#2653/#2665/#2592/#2607 merged over current master; #2723's NUL repair passes 5/5 focused tests and #2729 passes 9/9 refinement/census tests. The #2611 ABI-table conflict was resolved semantically: master already carried 48 identical overlapping rows, so the resolution keeps master plus only the three object-layout rows unique to the branch (`ps_copy_deep`, `ps_layout_register`, `ps_seq_push`) and passes 4/4 ABI-contract tests. These lanes remain unpushed while the serial #2600 Apple lane is queued.

2026-12-29 15:54 UTC: #2593 merged after its regenerated matrix finished green, including the post-#2716 scaling-control repair. #2730's shutdown-ordering defect is repaired locally and pushed at `dc314ca6`: CPython's stop-callback boundary now drains only the ready segment already queued when root completion is observed, tasks appended behind that boundary never start, the new differential probe matches pinned CPython, and the broader async selection passes 149/149. The merge invalidated the local master integrations for #2600/#2592/#2607/#2634/#2653/#2665; their conflicts are being resolved silently. Most are generated census pins; #2634 also has the generated `examples/fence_method.report.json` collision.

2026-12-29 16:28 UTC: Consolidated the eight thin runtime-ABI ownership-table PRs #2611/#2615/#2617/#2621/#2623/#2625/#2629/#2631 into retargeted #2631 at `1f9773a0`; the redundant seven are closed. The consolidated branch carries 201 symbol rows, passes 11/11 ABI contract tests plus ruff/diff-check, and now runs one full matrix instead of eight serial ones. #2600 hit the known flaky x64 Windows helper-compile timeout while #2730's same lane passed, so that failure is being treated as environmental until evidence says otherwise.

2026-12-29 16:58 UTC: #2600+#2607 integration validation passed 67/67, confirming the verifier gate and construction-only captures compose on post-#2593 master. Opened #2740 for the recurring Windows helper timeout after root-causing it as fixture scaffolding recompiled under cold zig/Defender rather than product coverage: the ubuntu parity build now carries x64 and aarch64 helper executables and native lanes reuse them. #2721 was salvaged rather than discarded: its uncommitted hardening fixed real union ownership/layout issues, focused validation passed 54/54 plus the parallel 61/61 selection, both union probes are byte-identical under `PYSC_MIR=0` and `PYSC_MIR=1`, and the branch was squashed to sole-owner commit `b1a14eda` to satisfy the authorship contract.

2026-12-29 17:45 UTC: #2721's recovered union lane is now complete and pushed at `51bfb5d5`: direct-lane union construction temporaries are released only under a whole-program borrow proof, the MIR borrow scan is shared rather than duplicated, exact identity-equality projections release both sides, the typed-IR baseline is pinned byte-identically under the recorded host-prefix exception, and census pins were honestly regenerated. Validation: 254/254 focused union/MIR/runtime tests, the two new ownership tests, both union probes byte-identical in direct and MIR lanes, 113/113 ledger/docs tests, ruff/format/diff-check clean. Its first full matrix was deliberately cancelled after the final census repin superseded it; the fresh matrix is queued behind the serial Apple policy. #2600's post-#2740 Windows lanes all pass, confirming the helper-fixture repair; it is down to the last zig lane plus Apple capacity.

2026-12-29 18:15 UTC: the nineteen-PR row train was deliberately consolidated into retargeted #2703. This is a capacity/integration decision, not a claim that the slices were duplicates: the atomic per-row commits remain in the branch, while one consolidated matrix replaces nineteen serial matrices. Master was merged at `e7f22007`; generated compat/support/census artifacts were regenerated rather than hand-merged, compat history keeps 12 entries, the integrated self-census measures 146,661 lines under a 147k ceiling, and validation passes 41/41 census+row+call-table tests, 24/24 gate+webcompiler tests, both generated-data checks, ruff and changed-file format checks. #2664, #2671, #2673, #2687-#2688 and #2690-#2702 were closed as superseded slices. Separately #2600 is substantively green: 35 successful lanes, with only the capacity-cancelled macOS lane causing fail-closed `ci-ok`.

## 2026-12-29 capacity repair merge

- Merged #2741 after a fully green matrix, including `macos platform tests` on `macos-15`. This was a probe rather than proof of a separate Apple pool: GitHub's current hosted-runner table places `macos-latest`, `macos-15` and `macos-26` in the same arm64 standard-runner row. The merged change still reduces operational confusion and keeps the lane on the oldest sufficient image, but serial retries remain necessary.
- Refreshed #2703 onto that master after fixing its generated compat-history date inconsistency. Its refreshed docs-seams lane is green; the rest of the matrix is running.
- 2026-12-29 20:30 UTC: post-#2741 integration preparation is now staged locally. Rows+#2721 validated 97/97 plus `mixed_unions` and `re_compile_row` MATCH; rows+#2730 validated 64/64 plus all three shutdown probes and `re_compile_row` MATCH; rows+#2727 validated 73/73; rows+#2592/#2600/#2607 validated 68/42/98; rows+#2643/#2644 validated 43/41 plus `str_repeat_mir` MATCH. The full rows+#2721+#2724 integration validated 135/135 and all five union/protocol/row probes MATCH. These branches are intentionally unpushed until #2703 lands so the PR diffs do not absorb the row train.
- The first `macos-15` row lane still starved: job `162775259037` was cancelled after 16m02s without runner assignment. The read-only PAT does have permission to rerun failed jobs once the workflow completes (`rerun-failed-jobs` reaches the correct endpoint and now fails only because the run is still active), so no browser credential or matrix restart is needed.
- 2026-12-29 20:40 UTC: #2734's substantive reverse-bridge/run-boundary merge conflict is resolved locally. The resolution keeps both reset surfaces and removes the pre-barrier shutdown start; validation is 72/72 plus byte-exact reverse-bridge, reentry, all three shutdown-boundary and row probes. #2722's rows conflict is also resolved locally by correct artifact regeneration. Both remain unpushed behind #2703 for diff hygiene.
- 2026-12-29 20:52 UTC: every runnable #2703 lane was green; the only red was the zero-runner Apple cancellation plus fail-closed `ci-ok`. A single `rerun-failed-jobs` call succeeded with the correctly bound public PAT, and the Apple lane started immediately. Opened #2744 for the distinct ubuntu-side helper timeout shape: prewarm the Windows helper fixtures before the four-way probe fanout and memoize them within one battery. Validation is 9/9 parity harness tests, lint/format clean, and a real local x64+arm64 helper prewarm.

- 2026-12-29 20:57 UTC: merged #2703 after its single Apple retry completed green; every runnable lane and `ci-ok` passed. This lands the consolidated pure-row train and unblocks the already validated rows-integrated backlog branches. Post-rows validation also completed for #2649 (161 passed, 3 skipped), #2631 (49), #2653 (44) and #2665 (143 plus 5 skips).
- 2026-12-29 21:12 UTC: pushed the validated rows integrations for #2730 and #2721. #2723 was merged locally over #2730 and validated 84/84 plus byte-exact `asyncio_timer_order` and all three shutdown probes. Reopened #2739 because the ubuntu build-lane helper timeout was a distinct recurrence; #2744 now closes it. Closed Future-milestone terminal spike #2722 with the branch preserved. Integrated #2592 into #2634 locally; the only conflict was the generated cli census pin, regenerated honestly, and validation is running.
- 2026-12-29 21:15 UTC: consolidated #2592, #2634, #2653 and #2665 into #2665 because all four overlapped the compile/bundle CLI surface and would otherwise cost four serial full matrices. The integrated branch preserves the atomic commits, resolves the semantic fallback/retired-option conflicts, regenerates the cli census pin honestly (383 -> 387), moves the compile option count 44 -> 41, and validates 178/5 plus 31 docs/schema/bundle tests, ruff, diff-check and byte-exact `island_extension_import`. #2592/#2634/#2653 are closed as superseded; open PR count is 20.
- 2026-12-29 22:05 UTC: merged #2744 after 39 passed/4 skipped lanes; the Windows helper prewarm repair is on master and issue #2739 closed completed. #2665 was then fully green and merged as the consolidated compile/bundle surface lane, followed by repository-wide Apple serialization in #2742.
- 2026-12-29 23:20 UTC: merged #2727 after 42 green lanes. The remaining open set was refreshed: post-master merges were validated locally and pushed for #2600 (64/64), #2644 (41/41), #2734 (57/57) and #2721 (census/webcompiler/typed-node selection 11/11). The dependent side chain was also revalidated and pushed: #2724 44/44 and #2729 31/31. #2607's generated cli census-pin conflict was regenerated and validated 93/93, and #2649 validated 123/123 plus 3 skips. #2631 remains substantively green except its old cancelled Apple lane; it is held for exactly one controlled retry after the active zig lanes finish.
- 2026-12-29 23:40 UTC: capacity triage cancelled superseded master validation and queued dependent/Future matrices so the immediate merge candidates can use the scarce runners. This is queue prioritization only: #2600/#2631/#2721/#2734/#2644 remain the v0.14 batch; #2641/#2649/#2659 stay validated but unpushed/rerun later; #2724/#2729/#2607 rerun after their bottoms. #2640 merged through the async stack endpoint after 39 green lanes; #2631's single Apple retry was requeued with `rerun-failed-jobs` after every substantive lane passed.
- 2026-12-29 23:58 UTC: merged #2631 after the controlled Apple retry and 40 green lanes, then merged #2600 after 40 green lanes. #2607 was merged forward over the squashed #2600 master cleanly, reducing its diff to the verifier gate alone. #2721/#2644 conflicts with that master are generated census-pin collisions plus clean auto-merges; both are being regenerated and semantically revalidated before their matrices rerun.
- 2026-12-30 00:55 UTC: post-#2600 integration is now pushed for every remaining lane. #2721 at `b58015c8` passed 63/64 before the sole census failure was root-caused as the line ceiling measuring 148,095 over the union+try-write+ABI integration; the measured ceiling moved to 149k and the targeted census test passes. #2644 at `37320cf3` passed 23/23 plus ruff/diff-check. #2734 at `d04ed935` passed 59/60 before the same class of ceiling failure measured 147,167; its measured ceiling moved to 148k and passes. The #2721 -> #2724 -> #2729 cascade was rebuilt: #2724 at `332d85f7` passes 92/92 plus byte-exact class/union dispatch probes, and #2729 at `06d10c3d` passes 119/120 plus byte-exact refinement probes after the measured ceiling moved to 150k (149,037 lines). #2641, #2649 and #2659 were also merged forward and locally revalidated, but their full matrices remain deliberately cancelled as milestone-`Future` capacity. Open PR count is 9. #2607 is substantively green; its first macOS job starved without a runner and exactly one retry is queued ahead of #2721's serialized Apple lane. #2721's full non-Apple matrix is running while that retry waits.
- 2026-12-30 01:31 UTC: merged #2607 after the controlled attempt-4 Apple lane started immediately and passed; the full run is green. The cancellation pattern is now operationally clear: only one full matrix may own the Apple lane at a time, because additional waiting jobs can overflow/cancel the serialized group. #2721's non-Apple matrix has no product failure so far. A scratch post-#2607 integration of #2721 required only generated census pins, passes 136/136 focused union/MIR/verifier/census tests, and compiles `mixed_unions` in the MIR lane with both MIR and LLVM verification green. #2734's three real unit failures were fixed and pushed at `75c3c5c0`: the concurrent-cancellation reservation mirror/count is complete and `Future.exception` now uses the typed leaf constructor; focused tests pass 13/13 and both reverse-bridge probes remain byte-exact. Its fresh matrix was deliberately cancelled to keep the Apple group clear for #2607/#2721 and must be rerun after the side chain lands.
- 2026-12-30 01:50 UTC: scratch post-#2607 integration review caught one real verifier defect before the side chain landed: `MIR_RAISEMSG` is a terminator with arity 2, but the verifier approximated value ops by arity and rejected the valid abstract-dispatch lowering. Filed #2745 and prepared `work/mirverify-raisemsg`; the canonical-`is_value_op` repair passes 87/87 verifier/adapter tests and the integrated class-dispatch probe then verifies 16 MIR functions plus LLVM cleanly. Scratch post-#2607 integration also passes #2724 at 133/133 focused tests, #2729 at 116/116 plus verified nonzero/newtype compiles, #2644 at 94/94 plus a verified string-repeat compile, and #2734 at 39/39. The verifier repair branch is pushed but its PR is deliberately withheld until the Apple group is free.
- 2026-12-30 02:25 UTC: opened #2746 for the `MIR_RAISEMSG` verifier defect; every substantive lane passed, but its first serialized Apple job `162959162369` starved without runner assignment and could not be retried until the long zig lanes finish. Static/runtime review of #2734 then caught a real reverse-bridge timeout bug: fractional negative `Future.result(timeout)` values produced an invalid negative `timespec.tv_nsec`, making `pthread_cond_timedwait` return `EINVAL` forever instead of CPython's immediate timeout. Fixed locally at `277549c1` with a differential probe case; the exact updated reverse-bridge probe compiles in an isolated directory and is byte-identical to CPython for stdout/stderr/exit code, including the new fractional-negative case. The commit is deliberately unpushed while #2746 owns the serialized Apple lane. Separately, compiling a source file directly in a cluttered `/tmp` caused a multi-GB compile-memory spike; using an isolated source directory compiled normally, so that was test setup shape rather than evidence for the reverse-bridge defect.
- 2026-12-30 02:49 UTC: #2746's Apple retry `162978691286` started immediately after `rerun-failed-jobs`; #2721's held matrix was then rerun as the next single Apple waiter. Independent validation while that lane runs: #2734's unpushed `277549c1` now passes 34/34 reverse-bridge/timeout tests plus the exact updated reverse-bridge probe byte comparison; #2644 passes its 8 focused tests and both differential probes (`str_repeat_mir`, `list_str_chars`) byte-exact. No new Apple demand was created.
- 2026-12-30 02:55 UTC: merged #2746 after the Apple retry and full matrix went green. #2721's rerun Apple lane started immediately afterward and passed. With no Apple waiter remaining ahead of it, #2734 was merged forward over the verifier repair, the fractional-negative timeout fix was pushed at `3d2298e8`, and post-merge validation passed 34/34 reverse-bridge/timeout tests plus ruff/diff-check. #2734 is now the serialized Apple owner while #2721's remaining long lanes finish.
- 2026-12-30 03:15 UTC: merged #2721 after the full 38-lane matrix, including `ci-ok`, went green. GitHub required the asynchronous stacked-PR merge endpoint; squash SHA `5a5dcd46`. #2734's Apple job `162990170564` then hit another exact 15-minute zero-runner cancellation, recorded in `design/macos-capacity-2026-12.md`; its two zig lanes remain active, so it cannot yet be retried through `rerun-failed-jobs`.
- 2026-12-30 03:40 UTC: the post-#2721 #2724 cascade is resolved and pushed at `eed1153b`. The resolution regenerated compat/support/census artifacts rather than hand-merging them; validation is 65/65 focused union/dispatch/verifier/census tests, ruff and CI-shaped format checks green, and the committed class-dispatch probe byte-exact. The intermediate master validation triggered by #2721 was deliberately cancelled for capacity after its mobile archive lane failed in `setup-uv` with a GitHub API server error before checkout finished; final master validation remains required after the merge wave. #2729's cascade is locally committed at `1b85e34a` and validated 60/60 plus byte-exact `nonzero_refinement`/`newtype_phantom` probes, but remains unpushed while #2724 owns the Apple lane. #2644's post-union merge is locally committed at `56ab1997` and validated 5/5 plus both probes MATCH; #2649's is locally committed at `4ced5007` and validated 119/119.
- 2026-12-30 03:55 UTC: while #2734's sole Apple retry waits, the two milestone-`Future` infrastructure lanes were merged cleanly onto current master and revalidated without creating new CI demand: #2641 passes 49/49 release-bar/perf-smoke tests plus ruff, and #2659 passes 5/5 workflow/docs tests plus ruff and YAML parsing. They remain unpushed pending the explicit merge-or-defer decision and Apple capacity. The launch runbook owner critical path now reflects the seven-PR remainder and the already-merged list-access lanes.
- 2026-12-30 04:40 UTC: #2724's unit failure was root-caused rather than merged through: strict receiver/operand pinning creates compiler temporaries, and a module-level class expression such as `c: timedelta = a + b` could store a value that referenced `.ps_hold_1` without any module-scope assignment home, producing the emitter `KeyError`. The branch now routes temp-constructed module values through the existing synthetic initializer slot path, fixes the transparent-IR cache digest write, and updates the intentionally pinned list-append IR-shape tests. Validation is 60/60 focused tests plus byte-exact class/union dispatch probes; pushed as `9d1cd893`. Independent benchmark review found real evidence contamination: without `--no-host-deps`, the yt-dlp bundle staged host-only `certifi`/`urllib3` and sqlite staged host-only `typing_extensions`. The rebuild script now disables host dependency fallback; host-isolated sqlite and yt-dlp outputs run their measured workloads successfully.
- 2026-12-30 05:00 UTC: #2724's Windows parity failure is root-caused as cold zig target-runtime construction, not product code: empty-cache local timings were about 27s for x64 and 72s for aarch64, crossing the hosted 120s helper timeout, while warm-cache rebuild was 77ms. The branch now carries a CI-only repair at `f6441310` (300s helper timeout plus a fixed zig target-runtime cache), validated by 9/9 win-parity tests, 3/3 workflow tests, YAML parsing, ruff and CI-shaped format checks. It is deliberately unpushed until the already-running matrix finishes so the Apple/zig product signal is not discarded; that matrix's Apple lane has already passed. #2729 is fully cascaded through the same head and validated 35/35 plus byte-exact `nonzero_refinement`/`newtype_phantom` probes. With the Apple lane free, #2644's validated post-master merge was pushed at `56ab1997`; local validation is 11/11 focused MIR/string/census tests plus 12/12 ABI/borrow-table tests and both probes byte-exact.
- 2026-12-30 05:05 UTC: opened #2747 for the remaining Apple capacity hole in `embed.yml`; its ubuntu and `macos-15` embed acceptance cells both started immediately and passed in about two minutes, validating the runner-pool repair. The stale initial authorship failure was the hidden PR-banner artifact before the body cleanup; the corrected body now passes authorship. #2644's pushed matrix also has its Apple lane green with no failures so far. #2724's original matrix has all unit shards, Apple, tir-hashes and zig 0.17 green; only zig 0.16 remains before the already-validated Windows-helper cache/timeout repair can be pushed without discarding product signal.
- 2026-12-30 05:38 UTC: merged #2644 as `59ed2ec1` after 40 green lanes and #2747 as `46652a83` after 42 green lanes. Open PR backlog is now six: active v0.14 lanes #2724/#2729/#2734 and Future lanes #2641/#2649/#2659. #2724's f644 matrix has already proven the intended points before its integration rerun: the repaired `windows parity build` passed and `macos platform tests` passed. The post-#2644 #2724 conflict is only the generated miremit census pin, regenerated honestly to 259; integration validation is running locally. #2734 is much further behind: its trial merge now conflicts broadly with the already-merged union lane plus generated compat/support artifacts, so it remains behind the side chain rather than jumping the queue.
- 2026-12-30 06:00 UTC: #2724 is integrated through master `46652a83` and pushed as `a246e56c`; post-#2644 validation is 46/46 focused tests, lint/format/pre-push green, and `class_virtual_dispatch`, `union_method_dispatch`, `str_repeat_mir` and `list_str_chars` all byte-exact. Its Windows repair evidence is now concrete: the cold zig target-runtime compile took about 198 seconds, passed only because the timeout is 300 seconds, and saved the new cache. #2729 is cascaded through that bottom and pushed as `4675d06f`; validation is 64/64 focused tests plus six byte-exact probes. Its full matrix is deliberately cancelled until #2724 lands, but its TIR gate is left running. #2734's much larger union/master integration is now resolved, regenerated and pushed as `215c0078`; local validation is 82/82 focused tests plus all six async probes byte-exact. The merged census is 148,487 lines, under the existing 149k ceiling, and the llvm `_calls` census pin is honestly 56.
- 2026-12-30 06:18 UTC: the exact #2729 integrated head `4675d06f` is now receiving its full matrix because it already contains the exact #2724 tree that should squash into master; its frozen TIR gate passed and its scarce Apple lane passed in 7 minutes. #2734's frozen TIR gate also passed on `215c0078`, and broader local async validation adds 123/123 passes on top of the earlier 82/82 focused selection. The Future lanes are prepared but deliberately unpushed to avoid more matrices: #2641 36/36 plus a real perf-smoke pass, #2649 120 passed/3 skipped with merged census 148,290 under the 149k ceiling, and #2659 6/6 plus workflow YAML validation. #2724's Apple cancellation was again zero-runner capacity (runner id 0, no steps), not product signal; retry waits for its two long zig lanes so the workflow can be rerun.
- 2026-12-30 06:45 UTC: merged #2724 through the asynchronous stacked merge endpoint as squash SHA `a64fa72a`; its final matrix was 42 green, zero failed, including `macos platform tests`, both zig lanes and `ci-ok`. Because squash stacking does not preserve ancestry, #2729 was integrated with an `-s ours` merge after verifying byte-for-byte that squash commit `a64fa72a` and bottom head `a246e56c` had identical trees; its tree is unchanged, pushed head is `9a92976d`, and the superseded near-complete matrix was cancelled. #2734 is fully integrated through the side chain locally at `a3394e2e` with the tree unchanged after ancestry integration; combined validation is 114/114 focused tests, eight byte-exact probes, ruff/format/pre-push green, and honest census 149,435 under the 150k ceiling. It is deliberately unpushed until #2729 lands.
- 2026-12-30 07:15 UTC: open backlog is five PRs. #2729's rewritten squash-stack head `9a92976d` has Apple, TIR, Windows, unit shards and all fast lanes green with only the two long zig lanes left; no failures. #2734's exact combined tree passed `tests/test_census_self.py` 3/3, the broader async selection 292/292 and `test_selfhost_inventory` 2/2. Its local TIR compare differs only in the two documented environment-derived `sys.base_prefix` probes that reproduce on unmodified master, so it is not a product hash regression and the baseline was not regenerated locally. The Future lanes are re-integrated through post-#2724 master: #2641 passes 36/36 plus the real five-run release perf smoke, #2649 passes 120/120 with 3 skips and has honest census 148,864, and #2659 passes 6/6; #2659 is pushed at `5a607b01` as the first independent lane validated while the active chain waits.
- 2026-12-30 07:20 UTC: merged #2729 through the asynchronous stacked merge endpoint as squash SHA `69659edf` after its rewritten head `9a92976d` went fully green, including Apple, TIR, both long zig lanes and `ci-ok`. The squash tree was verified byte-identical to the pre-merge branch tree before cascading. #2734 therefore needed no content re-resolution: it was advanced with an `-s ours` ancestry merge whose tree is unchanged, pushed as `cd8652dc`, and its PR body now carries the exact combined validation. #2659's key evidence is already green on `5a607b01`: the new `windows wheel install smoke` completed successfully and `macos platform tests` completed successfully; only long unit/zig lanes remain. Release notes are refreshed through #2729 and the launch-copy gate still passes.
- 2026-12-30 07:52 UTC: merged #2659 fully green as squash SHA `ab64817b`; the new `windows wheel install smoke` lane itself passed before merge, so the launch-relevant Windows wheel install path is now covered on every compiler-affecting PR. Its superseded master push matrix was cancelled because further merges are imminent and final master validation remains a required post-wave gate. Independently, the master-`69659edf` comparison rebuild now validates all three launch apps end to end with `--no-host-deps`: hello, sqlite-utils and yt-dlp all compile and produce correct rc-0 workload output; exact sizes and outputs are recorded in `comparison-methodology.md`. #2641 is integrated through `69659edf` and locally validated (20/20 including census), while #2649 is integrated locally with census 3/3 and 284 passed/4 skipped/3 xfailed across the FFI, multitarget, cross-target and wasm selections.
- 2026-12-30 08:03 UTC: intermediate master-`69659edf` measurement completed only as a regression signal, not launch evidence, because the VM load average stayed above 2 while the measurement ran. Even under that noise the direction is unchanged: pyscriptc warm medians were 74.7 ms versus PyInstaller 231.6 ms for hello-cli, 301.6 ms versus 598.9 ms for sqlite-utils and 252.0 ms versus 464.5 ms for yt-dlp; pyscriptc still created zero `/tmp` extraction files versus 37/84/52 for PyInstaller. These cells must not be published or treated as final because first-run and warm timings are globally inflated; the final same-hour measurement still has to run on the final merge-wave commit under quiet conditions.
- 2026-12-30 08:14 UTC: exact pre-merge #2734 tree `cd8652dc` now has the launch-app correctness receipt, not just unit/probe validation: hello-cli, sqlite-utils and yt-dlp all compile with `--no-host-deps` and produce correct rc-0 workload output (yt-dlp 1,996 JSON bytes, stderr empty; sqlite `[{"1": 1}]`; hello `hello benchmark`). Sizes are 14,139,898 / 15,404,610 / 22,245,933 bytes. A same-machine noisy measurement also shows the same warm-start direction (69.2 ms vs 216.5 ms, 278.1 ms vs 398.9 ms, 243.2 ms vs 482.2 ms), but it remains non-publishable because the VM load average was still above 2. Worktree pruning reclaimed several gigabytes and removed only merged lanes.
- 2026-12-30 08:17 UTC: merged #2734 fully green as squash SHA `ae70cbb0`. The rerun Apple lane genuinely executed and passed, then `ci-ok` passed; before merge the exact branch tree had already compiled and run all three launch apps correctly. The squash master differs from that validated tree only through the already-merged #2659 workflow/docs/test files, not compiler or runtime sources. The superseded master push matrix was cancelled because #2641/#2649 remain imminent and final master validation is still required after the wave. Release notes are refreshed through #2734 and the launch-copy gate passes. #2641's Apple lane has now started as the next serialized Apple occupant; #2649's Apple lane was cancelled while pending behind it and will be rerun after #2641 rather than racing the scarce pool.
- 2026-12-30 08:46 UTC: merged #2641 fully green as squash SHA `39c952cf`; its final matrix had only the expected docs-seams skip. Open backlog is now one PR, #2649. Before merging #2649, review caught a real audit gap in its target-link feature: a backend manifest could select extra target-specific dynamic inputs, while `backendBindings` still reported only the base vectors even though the artifact linked the selected ones. The branch now factors target selection into `selected_link_inputs`, passes the compile target into backend provenance, and carries regression coverage for exact-row replacement plus compile-report wiring. Post-#2641 integrated validation is 131 passed/3 skipped, ruff and format green; pushed head `b797a3b5`, whose fresh full matrix is running. The earlier #2649 head had already proven Apple, both zig lanes and `ci-ok` green before this review fix invalidated the matrix.

- 2026-12-30 09:33 UTC: merged #2649 fully green as squash SHA `ed363afc`, completing the open implementation backlog. Its final matrix passed Linux unit shards, Windows wheel install smoke, macOS platform tests, both zig smoke versions, TIR, embed, engine conformance, authorship and `ci-ok`; the only non-success lane was the intentional docs-seams skip. Final master CI `52722084912` is running and must not be cancelled. Exact-commit launch evidence refresh is running locally through `launch/bench/refresh_launch_evidence.sh ed363afcff0d5163d5a2c33535321da00fdccc5c`; launch-copy automation, quickstart automation and the cold-start methodology guard were committed in the growth repo before the final measurement.

- 2026-12-30 09:53 UTC: merged #2748 fully green as squash SHA `d6a1a0aa`; open PR count is zero. This was a required launch-surface repair, not new scope: the landing page still carried the 2026-12-28 measurements and overread the single-sample first-cold cells. Final master is now `d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96`; final validation runs are embed `52725237334`, engine `52725237339`, site `52725237516` and ci `52725237679`. The still-running ed363afc ci matrix was cancelled only after being superseded by this required merge. Exact evidence refresh is running again through the automated script. The ed363afc Apple cancellations were zero-runner infrastructure events (no steps) in both the ci and embed lanes, not product failures.

- 2026-12-30 10:06 UTC: exact `d6a1a0aa` launch evidence is refreshed under quiet-host discipline: quickstart passes in clean normal and `env -i` containers; the final warm medians are hello-cli 208.9/65.7 ms, sqlite-utils 378.7/222.9 ms and yt-dlp 433.8/223.5 ms (PyInstaller/pyscriptc), with zero pyscriptc `/tmp` extraction writes in every cell. The first automated rerun exposed two harness defects rather than product failures: the rebuild was not idempotent because the compiler leaves a non-onefile output directory at the same output base, and the settle loop used awk's reserved `load` name. Both are fixed; the harness now cleans stale output bases, waits for load to settle, refuses known compile/test stragglers, refreshes copy and regenerates the final 15.067-second demo clip in one pass. An earlier noisy measurement was discarded before publication because orphaned validation processes were active; the published raw JSON is the quiet rerun.

- 2026-12-30 10:46 UTC: final master validation is fully green on exact commit `d6a1a0aa`. The replacement `macos platform tests` lane initially hit the same zero-runner infrastructure cancellation, then genuinely executed and passed in 5m31s; `ci-ok` passed at 10:45 UTC. Exact-commit release rehearsal `52733841512` has been dispatched against `d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96`. Post-freeze review also filed issue #2754 for the pre-existing island/compat veneer gap, while deferred PR #2753 now carries its generated census pins and passes the focused 14-test census/package/runtime/pool selection locally. Its v0.14 CI remains deliberately cancelled so it does not compete with the release rehearsal.
- 2026-12-30 11:20 UTC: opened post-freeze PR #2755 for issue #2754. The island facade carries the compressed pure-Python compat surface behind a lazy meta-path finder, re-seeds erased compile-time compat imports in partial-island seeds after `__future__` imports, and fixes the db rewrite's synthetic json import placement. Local validation is the island compat probe MATCH, 33 passed/5 xfailed across the island seed/program suites, 30 veneer/db/model tests, 11 shadow/package tests, census 3/3, ruff and CI-shaped format. The boxed census pin moved honestly 59 -> 68. A scratch merge-tree integration with deferred #2753 conflicted nowhere and a forced-island `pool_map` smoke compiled and printed `pool [1, 4, 9]`, confirming the conditional pool veneer inclusion shape. Exact rehearsal `52733841512` is still running; its macos-arm64 cell was a zero-runner cancellation (runner id 0, no steps) awaiting a controlled retry after active release builds settle.
## 2026-12-30 12:10 UTC — island facade hardening

- PR #2755 local follow-up `06c43584` fixes a deeper stage-2 seed defect found during review: synthesized db helpers no longer read impossible line numbers back through the user source, and their island form delegates to the pure-Python db veneer so real stdlib `sqlite3.description` semantics apply.
- Validation on the strengthened head: island/db focused suite 36 passed/5 xfailed, `island_compat_surface` probe MATCH, census/compat selection 50 passed, selfhost-inventory/divergence selection 105 passed, and a direct seed harness covered `db_query`, `db_query_one` and `db_execute`. The bundled embedded-runtime binary also printed `all 1 8 8` for the same three-helper shape.
- Scratch integration of #2755 + #2753 still compiles and runs the force-island pool smoke (`pool [1, 4, 9]`) with `_runtime_pool` present in the facade payload.
- Release rehearsal `52733841512` attempt 3 hit the same 15-minute zero-runner macOS arm64 cancellation (`runner_id: 0`, no steps); attempt 4 was queued at 12:06:44Z. This matches the current GitHub-hosted Apple Silicon capacity incident, not a product failure.

## 2026-12-30 12:30 UTC — deferred v0.14 lane review

- PR #2750 review remains positive: the reverse-bridge deterministic probe is byte-exact and `test_virtual_clock_orders_reverse_bridge_rows` passes on head `2c03dde0`.
- PR #2753 review found the same synthetic-source-span hazard in its pool support nodes. Local commit `4076b01a` marks those nodes for the #2755 seed extractor; `test_pool_map.py`/`test_runtime_pool.py` pass 9/9 and the `pool_map` probe is byte-exact. `git merge-tree` still reports a clean #2755 + #2753 integration.
- Both lanes remain unpushed/unmerged behind the v0.13.2 release freeze; pushing them now would only spend scarce Apple CI capacity.

## 2026-12-30 12:48 UTC — release capacity observation

- The exact rehearsal's `build (macos-arm64)` lane acquired a runner on attempt 5 and passed build plus full smoke at 12:42:32Z. `runtime pack (macos-arm64)` is the only remaining lane.
- Local contingency evidence: `uv run python scripts/build_runtime_pack.py --platform macos-arm64 -o /tmp/macos-runtime-pack-test` succeeds on Linux and produces a 39.3 MB pack, so the runtime-pack lane does not inherently need scarce Apple capacity; moving it to Ubuntu is a post-release hardening candidate, not a v0.13.2 freeze change.

## 2026-12-30 13:06 UTC — deferred PR hardening

- PR #2755 local head `40ecb7ab` now also passes the broader island suite: 140 passed, 10 skipped, 6 xfailed across all `tests/test_island_*` modules. This is validation only; the three strengthened commits remain unpushed behind the exact-commit release freeze.
- The stale PR #2753 CI run on remote head `b516063c` was cancelled after its final zig lanes passed because local head `4076b01a` will supersede it; this avoids tying up scarce Apple runners for a lane that cannot merge before #2755.

## 2026-12-30 13:18 UTC — production payload root cause

- Review of the exact rehearsal binary exposed a production-only #2755 gap: Nuitka's extracted payload carries data files but no `pyscriptc/*.py` module sources, so the compat facade's filesystem lookup would have produced an empty veneer set in the release compiler even though source-checkout validation passed.
- Root cause confirmed by inspecting `onefile-0.13.1-d6a1a0aa7670`: `__init__.py`, `_annotations.py`, `_runtime_model.py` and `_runtime_db.py` are absent. Nuitka explicit `--include-data-files` entries do copy `.py` files despite the suffix filter that affects directory inclusion; a minimal standalone binary also proves a compiled module's `__file__` repoints at the extracted data path after the source tree is moved away.
- Local #2755 head is now `85c761ba`: release packaging and the selfpack payload both carry the four current compat veneer sources; targeted release/selfpack tests pass 3/3 plus ruff and format checks. The commit remains unpushed behind the exact-commit rehearsal freeze.

## 2026-12-30 13:24 UTC — release workflow hardening note

- The runtime-pack cancellation exposed one release-workflow weakness outside the freeze scope: `checksums and draft release` gates on `build` and `verify` only, so it ran and produced a rehearsal bundle while `runtime pack (macos-arm64)` was cancelled. The whole run still correctly concluded failure and `--failed` requeued the missing lane, but a tag build could create a partial draft before the overall failure is obvious.
- Post-release hardening candidate: require `needs.runtime-pack.result == 'success'` and `needs.wasm-assets.result == 'success'` in that job's `if`. Not a v0.13.2 freeze change.

## 2026-12-30 13:28 UTC — exact rehearsal green

- Exact-commit release rehearsal `52733841512` on `d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96` is fully green: preflight, verify-dists, all five shipping binaries, experimental windows-arm64, browser bundle, both runtime packs, checksums and draft-release shape. `publish to PyPI` remained correctly skipped for the rehearsal.
- `build (macos-arm64)` passed build plus full smoke on attempt 5. `runtime pack (macos-arm64)` passed on attempt 7 after two zero-runner cancellations; the final checksum job then reran and uploaded the complete 291,131,145-byte release-bundle artifact at 13:27:16Z.
- The release gate for v0.13.2-rc.1 is therefore satisfied on the exact commit. Remaining owner blocker: configure `RELEASE_TOKEN` or push the rc tag manually.

## 2026-12-30 13:32 UTC — rehearsal bundle verification

- Downloaded the final 13:27:16Z `release-bundle` artifact from rehearsal `52733841512`: it contains exactly the five shipping compiler binaries, both runtime packs, the wasm bundle and `sha256sums.txt` (9 files).
- `sha256sum -c sha256sums.txt` passes for every row locally. The wasm asset is correctly stamped `0.13.1` because the rehearsal intentionally ran on the pre-release-bump parent commit; the release-bar parent-rehearsal rule covers the later version-only release commit.

## 2026-12-30 13:36 UTC — rc dry-run bar green

- Dry-run-only `cut-release` run `52760530759` created no branch, PR or tag. It computed `version 0.13.1 -> 0.13.2rc1`, tag `v0.13.2-rc.1`, base `d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96`.
- The release bar passed all rows: rc count, perf smoke and rehearsal. `HAVE_RELEASE_TOKEN` remains false, so the owner still must configure the secret or perform the manual tag path.
- Dry-run inspection also exposed a post-release hardening item: prepare-stage existing-tag and changelog-link spelling use the PEP-normalized `v0.13.2rc1`, while the actual tag stage correctly derives `v0.13.2-rc.1`. This does not block rc1 because no such tag exists and the tag stage is correct, but the release PR editor should use the hyphenated tag in the compare link.

## 2026-12-30 13:42 UTC — pool/facade integration prepared

- PR #2755 head `dde92e9c` is pushed. The authorship guard initially failed only because the PR-update tool appended the session footer after the required disclosure line; the body was repatched exactly and the guard is green.
- Scratch integration `scratch/pool-facade-integration` now merges #2755 into the #2753 branch and adds local commit `77ecf9e8`, carrying `_runtime_pool.py` in the Nuitka and selfpack compiler payloads. Validation on that exact integrated tree: 12 targeted packaging/selfpack/pool tests passed, `differential/pool_map` MATCH, and a force-island program printed `pool [1, 4, 9]`.
- This scratch commit is deliberately unpublished until #2755 lands; then it belongs in #2753 as the pool-side half of the facade packaging contract.

## 2026-12-30 14:03 UTC — offline release-bundle smoke

- The exact final rehearsal bundle's `pyscriptc-linux-x86_64` plus `pyscriptc-runtime-cp314-linux-x86_64.tar.zst` were smoke-tested inside a clean `ubuntu:24.04` container with `--network none` and only the pinned zig toolchain mounted. The compiler printed `pyscriptc 0.13.1 (targets CPython 3.14)` (expected for the pre-bump rehearsal parent), compiled a force-island program with `PYSC_RUNTIME_DIR` pointing at the exact unpacked runtime pack, and the relocatable output printed `release island ok` with empty stderr.
- Output shape: `out/bin/out` (3.2 MB), `out/lib/libpython3.14.so.1.0` (33.6 MB) and `out/lib/python314.zip` (4.6 MB).

## 2026-12-30 14:24 UTC — oracle fuzz widening prepared

- Independent of the release freeze, local branch `work/fuzz-oracle-widening` now carries `e5a477b7` for issue #2326 lane 2. The grammar adds probe-verified enumerate/zip/reversed/dict-items loops, negative/step slicing and list slice assignment, list/dict/set/nested comprehensions and generator expressions, plus bytes/str/list/builtin method-tail shapes, including nonzero-start enumerate, strict equal-length zip, reverse bytes search/split, empty partition/rpartition and newline splitlines.
- Validation on the exact branch: 11/11 generator pins, `mise run format-check` green, ruff green, and one strict-native differential run over seeds `0-399` reported 400 match / 0 differ / 0 fenced / 0 error.
- Opened as PR #2760 once PR #2755 no longer needed the scarce Apple lane. Branch pushes do not run CI in this repository; the PR now runs the full compiler matrix.

## 2026-12-30 14:29 UTC — combined v0.14 integration receipt

- Scratch integration `4531e596` now combines #2750, #2755 and #2753 plus the unpublished pool payload commit. The three-way merge is clean except for a trivial additive async-design-doc context merge.
- Validation on that exact combined tree: 15 targeted async/pool/packaging/selfpack tests passed, and all three differential probes MATCH (`asyncio_reverse_bridge_deterministic`, `pool_map`, `island_compat_surface`). This is the post-rc merge candidate order evidence: #2750, #2755, then the integrated #2753 head.

## 2026-12-30 14:28 UTC — PR #2755 Apple retry status

- The first retried `macos platform tests` job (`163314590062`) was again zero-runner-cancelled at 14:13:20Z. A second failed-only retry produced job `163326722739`, queued at 14:18:56Z. All non-Apple #2755 lanes remain green; this is still the GitHub Apple-capacity incident, not product signal. The next bounded check is scheduled for 15:45 CET.

## 2026-12-30 14:48 UTC — Intel macOS capacity experiment opened

- Opened PR #2759 (`c781b793`) moving the pull-request `macos platform tests` lane to `macos-15-intel`. The lane needs Darwin/Xcode rather than Apple Silicon; native arm64/x86_64 coverage remains in the release matrix. This is a live capacity experiment because community reports say public arm64 hosted runners are broadly timing out while Intel macOS capacity remains available.

## 2026-12-30 14:55 UTC — PR #2755 fully green

- PR #2755's fourth macOS attempt acquired a runner at 14:46 UTC and passed; `ci-ok` then passed. The exact head `dde92e9c` is fully green across 44 lanes with zero failures. It remains unmerged only because the v0.13.2 freeze keeps master at rehearsed `d6a1a0aa`. The post-rc merge order remains #2750, #2755, then integrated #2753.

## 2026-12-30 14:58 UTC — fuzz widening PR opened

- Opened PR #2760 at `e5a477b7` for issue #2326 lane 2. Local validation before opening: 11/11 generator pins, ruff/format clean, and seeds `0-399` all byte-matched strict-native versus the pinned oracle (400 match / 0 differ / 0 fenced / 0 error).

## 2026-12-30 15:14 UTC — Intel macOS lane repair under test

- PR #2759's first Intel execution acquired a runner at 14:58:30 UTC, proving pool availability, then exposed two host-architecture test-harness assumptions rather than product regressions: fake archive objects mixed host C objects with honest aarch64 zig objects, and two embed override tests implicitly resolved the host platform. Fixed locally as `537c8291`; the four focused tests pass and the resulting fake-build C/zig objects are both host x86-64 objects on Linux.
- PR #2760's arm64 macOS job never acquired a runner and was blocking the repository-wide serial Apple queue. Its CI run `52774651708` was deliberately cancelled after 31 lanes had passed with zero product failures so the fixed PR #2759 Intel lane could run; this is capacity sequencing, not fuzz-product signal. PR #2760 needs a fresh full run after the capacity lane settles.
- The fixed PR #2759 Intel job `163358976264` acquired runner `GitHub Actions 1000185729` at 15:13:17 UTC and is executing.

## 2026-12-30 15:26 UTC — fuzz widening extended before rerun

- PR #2760 is now pushed at `72fe257a` with a second validation-only widening slice: chained comparisons, conditional expressions, tuple unpacking and multiple assignment, loop `else`, subscript augmented assignment, truthiness, and combined `try`/`except`/`else`/`finally` cleanup.
- Local validation on the exact pushed head: 17/17 generator pins, ruff and repository format check clean, and seeds `0-399` all byte-matched strict-native versus the pinned oracle (400 match / 0 differ / 0 fenced / 0 error). Its fresh CI matrix is running; the Apple lane queues behind the PR #2759 Intel proof.

## 2026-12-30 15:34 UTC — Intel macOS lane passes

- PR #2759's repaired `macos platform tests` job `163358976264` completed successfully at 15:27:58 UTC. The Intel-capacity experiment is now positive product signal, not just pool availability: the Darwin/Xcode platform suite passes on `macos-15-intel` after the two host-architecture harness fixes.
- The remaining #2759 lanes are the two long zig smoke jobs; the PR still stays unmerged while the exact v0.13.2 rehearsal freeze is in force.

## 2026-12-30 15:39 UTC — fuzzer helper-call repair and object widening

- PR #2760 is now pushed at `3aa9543f`. Review of the widened grammar exposed a real generator-ordering bug: helper selection ran only after `call_helper_stmt`, so the helper-call site always saw no selected helper and cross-function shapes never executed. The generator now selects helpers before emitting the body.
- The same pushed head adds executed object-model and function-boundary shapes: class construction/method mutation, default and keyword calls, tuple returns, recursion, list copy/multiplication, dictionary update/pop, bytes decode/encode/hex, true assertions, and `while`/`else`.
- Exact-head local validation: 20/20 generator pins, ruff and repository format check clean, seeds `0-399` all byte-matched strict-native versus the pinned oracle (400 match / 0 differ / 0 fenced / 0 error). Fresh PR CI has started on the exact head.

## 2026-12-30 15:55 UTC — musl libm shim root cause fixed locally

- The musl `float_math` timeout rows are root-caused to `ps_libmshim.c`: the shim strong-defines the transcendentals even for statically linked musl, then `dlopen("libm.so.6")` fails and the shim calls the resulting null pointer. Bisect identified the system-libm shim commit as first bad; direct zig/musl C probes ruled out zig or musl alone.
- Opened issue #2761 and PR #2762 at `56cf191d`. The fix compiles the strong shim only for glibc, leaving the musl translation unit empty so the static libm implementation executes. Object-symbol proof: the musl object defines none of the shimmed symbols while the glibc object defines all seven.
- Exact local validation: x86_64 musl receipt harness 5 built / 5 ran / 5 matched, focused static-musl regression test passed, `tests/test_receipts.py` plus `tests/test_stdlib_math.py` 29 passed, `math_surface` differential probe MATCH, and the glibc target still byte-matches the pinned oracle inside Ubuntu 24.04.
- Release consequence: this bug exists on rehearsed master `d6a1a0aa`. Merging #2762 before rc invalidates the exact rehearsal and requires revalidation/rehearsal; shipping rc without it ships a known static-musl crash. This is an owner release decision, not a CI question.

## 2026-12-30 15:58 UTC — generated snapshot review

- Closed PR #2756 as noncurrent: its musl failures are real but now tracked in #2761/#2762, and the release freeze means the first post-freeze nightly supersedes the snapshot before it can land.
- Closed PR #2757 as noncurrent and unclean: `builtins.bytearray.pop` became `build-error` only because the runner lacked the zig shim, while `top100.pyparsing` is an unadjudicated compile timeout. A clean post-freeze nightly should supersede it rather than hand-editing generated data.

## 2026-12-30 16:10 UTC — capacity and fuzz lanes fully green

- PR #2759 is fully green: 40 passed, 0 failed, 4 skipped, including the Intel `macos platform tests` lane, both zig versions and `ci-ok`. It remains unmerged only because the exact-release freeze keeps master at `d6a1a0aa`.
- PR #2760 is fully green on exact head `3aa9543f`: 40 passed, 0 failed, 4 skipped, including macOS, Windows, sanitizer, wasm, both zig versions and `ci-ok`. It also remains held by the freeze.
- The nightly network receipt failure is root-caused independently of product code: the current `ubuntu-24.04` runner no longer carries libcurl development files, so the receipt compile fails before measurement. A validated fix branch is pushed as `work/pyscriptc-nightly-net-libcurl` (`d5dbc1a3f`); its PR is deliberately held until the critical #2762 matrix clears so it does not consume another serialized Apple slot.
- The same nightly baseline failure is not yet a proven product regression. The artifact shows threshold misses concentrated in filesystem/sys/island rows on an Azure 4-vCPU runner, while the committed reference was recorded on an AWS 8-vCPU host; local affected-row measurements are materially better for `os-files` and `pathlib-read`. Treat it as host-class/reference drift until a same-host A/B says otherwise.

## 2026-12-30 16:55 UTC — owner includes musl fix in launch; exact head moves

- Owner decision: treat the static-musl libm crash as launch-blocking and rerun the exact rehearsal rather than deferring the fix past v0.13.2.
- Merged PR #2762 fully green (`1b5fcdf41`), closing #2761. Because the exact rehearsal had to be rerun anyway, the already-green non-product validation/CI lanes were merged too: PR #2759 Intel PR-macOS capacity (`620729d2f`), PR #2760 oracle-fuzz widening (`c3d3258fc`), and PR #2763 nightly libcurl dependency (`1039d876a`).
- New exact master candidate: `1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa`. Replacement rehearsal dispatched as run 52795957916 with title `rehearsal 1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa`; master CI on the same SHA is running in parallel. Product v0.14 PRs #2750/#2753/#2755 remain unmerged.
- Same-host baseline refinement: exact CPython 3.14.9 affected-row runs on the AWS/glibc2.35/8-vCPU reference host class show `pathlib-read` and the island RSS rows passing, but `os-files` and `sys-const` narrowly miss the October reference margins. A same-host November-vs-current A/B is mixed rather than a uniform regression: `pathlib-read` improved while `os-files`/`sys-const` slowed, with high sub-millisecond noise. This is not pure host drift, but it is not yet a localized compiler regression either; it needs either owner-approved recalibration after the ARC performance work or a focused perf ticket.

## 2026-12-30 17:20 UTC — exact head evidence refreshed; fuzz widening staged

- Quickstart receipt for `1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa` passes end to end in clean containers, including `env -i` in Python-less Debian.
- Comparison evidence refreshed on the same exact head: warm medians now give a 1.9x-3.7x pyscriptc advantage across hello-cli/sqlite-utils/yt-dlp, with 0 temp writes. `launch/check_launch_copy.py` passes.
- Object/generator fuzz widening validated locally at 400/400 exact matches and pushed as `54b1bce95` on `work/pyscriptc-fuzz-object-widening`; its PR is deliberately held while the release rehearsal owns the Apple queue.

## 2026-12-30 17:30 UTC — baseline adjudicated as ARC string-traffic regression

- Controlled same-host A/B evidence now answers the nightly baseline question: integer-only loops do not regress, while `len(sys.version)`, constant-string comparison and full `sys-const` loops regress by 1.31x, 1.12x and 1.38x respectively in paired medians. Generated IR shows per-iteration ARC retain/release traffic around constant strings and string-length reads. Filed as focused v0.14 performance issue #2765, with raw evidence preserved under `launch/bench/evidence/`.
- The musl libm crash fix also exposes expected last-bit target-libm differences in exact transcendental digits (`math.exp(1.0)` and `math.log10(0.75)` observed). Filed documentation/adjudication issue #2766; this is not a launch blocker because the release story does not claim cross-libc transcendental byte identity.

## 2026-12-30 17:49 UTC — replacement rehearsal and bundle verification green

- Exact-commit replacement rehearsal `52795957916` on `1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa` is fully green: preflight, dist verification, every shipping compiler build, experimental windows-arm64, browser bundle, both runtime packs, checksums and draft-release shape. Master CI `52795175378` on the same commit is also fully green.
- Downloaded `release-bundle` from that run: exactly the five shipping compiler binaries, both runtime packs, the wasm bundle and `sha256sums.txt` (9 files). `sha256sum -c sha256sums.txt` passes for every row locally.
- Offline clean-container smoke passes with `--network none`: the bundle's `pyscriptc-linux-x86_64` plus exact `pyscriptc-runtime-cp314-linux-x86_64.tar.zst` compiled a force-island program using the pinned zig toolchain and `PYSC_RUNTIME_DIR`; the relocatable output printed `release island ok` with rc=0 and empty stderr. Output shape: `smoke/out/bin/out` (3.1 MB), `smoke/out/lib/libpython3.14.so.1.0` (33.6 MB) and `smoke/out/lib/python314.zip` (4.6 MB).

## 2026-12-30 17:52 UTC — exact-head rc dry-run green

- Dry-run-only `cut-release` run `52805491739` created no branch, PR or tag. It computed `version 0.13.1 -> 0.13.2rc1`, tag `v0.13.2-rc.1`, base `1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa`.
- The release bar passed all rows on the exact head: rc count, perf smoke and rehearsal. `HAVE_RELEASE_TOKEN` remains false, so the owner-controlled token/manual-tag step is now the only rc blocker.
