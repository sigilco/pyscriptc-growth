# Merge-train assessment for the green non-stacked PRs (2026-12-27)

Scope: the 33 green non-stacked mergeable PRs #2584, #2585, #2586, #2587, #2588, #2589, #2590,
#2591, #2592, #2593, #2603, #2605, #2607, #2609, #2619, #2627, #2632, #2633, #2634, #2635, #2636,
#2637, #2638, #2639, #2643, #2644, #2645, #2646, #2648, #2652, #2660, #2659 and #2661. This list
excludes every registered stack and excludes #2654 until its final two zig lanes finish. #2656 is
not green because its macOS embed acceptance lane was cancelled by runner infrastructure.

Numeric order is the right first-order dependency order. A local merge simulation against master
`0db088ef` merged cleanly through #2592. These are the expected intervention points if the owner
approves the full train:

1. After #2592, #2593 conflicts only in generated census pins. Regenerate; do not hand-merge them.
2. After #2593, #2607 conflicts only in generated census pins. Regenerate.
3. At #2632, keep both census explanatory comments in `tests/test_census_self.py` and regenerate
   the sdk pin.
4. Before #2634, do a semantic rebase rather than a textual one. Its retired-option spellings meet
   #2585's `--no-host-deps` test. The correct combined assertion keeps `--no-host-deps`, uses the
   canonical `--fallback=cpython` spelling and drops the retired `--island` and
   `--allow-host-libpython` assertions. Regenerate the option-count, census pins and fence report.
5. #2638 and #2593 both use divergence D131. Under numeric merge order #2593 owns D131. Renumber
   #2638 to D132 only after #2593 lands; doing it earlier breaks the consecutive-number test on
   master.
6. #2643 conflicts only in generated census pins. Regenerate.
7. #2644 has one adjacent `_rt_call_shape` insertion conflict in `src/pyscriptc/mirlower.py`. Keep
   both the `list(str)` and `str_repeat` rows, then regenerate the affected census pin.
8. #2659 has a trivial end-of-file union with #2627 in `tests/test_ci_workflow.py`: keep both test
   functions and the `re` import.
9. #2590 and #2661 touch the same release workflow files but disjoint hunks; the simulation merged
   them cleanly.

Practical consequence: do not batch-merge the whole list blindly. Merge serially, rebase the next
PR after each landing, regenerate generated artifacts at the points above, and wait for the small
required-check surface after every rebase. The full matrix does not need to rerun on purely
mechanical regeneration commits unless GitHub already triggers it.
