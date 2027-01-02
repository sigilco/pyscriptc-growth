# Post-rc merge train, current 67-PR queue (2027-01-01, master 3adfea00)

Scope: every open PR except #2722 (standing rule: never touch). Sequential merge
simulation (`git merge-tree --write-tree` with correct two-parent chaining) in the
topo order that puts every stack member after its stack bottom: numeric order
already satisfies that for every registered stack.

Result: 30 merges textually clean, 36 conflicted. The interventions below are
classified generated (regenerate, never hand-merge) vs semantic (union resolution
needed). **The integration branch `work/postfreeze-string-integration` already
contains correct resolutions for every semantic conflict through #2906 — it is the
reference resolution for the whole train.** Do not re-derive unions by hand where
the integration tree has them validated.

## Wave order

1. **Independent non-generated lanes first** (clean in simulation): the bytearray
   constructor/display/truthiness lanes and probe-lane fixes that touch only
   product code disjoint from the hot spots.
2. **The compat-artifact-bearing lanes next**: #2789-#2821, #2856-#2873. Every one
   conflicts in `data/compat/support.json` and/or `scripts/support_data.toml` —
   generated. Regenerate support shards after each merge
   (`uv run python scripts/gen_support_table.py`); regenerate compat shards with
   `--score nightly/visible-score.json` explicitly (the script does not default to
   it — a run without it silently corrupts the document). The
   `data/compat/compat/history/*.json` add/add conflicts (#2789, #2813, #2818,
   #2821) are same-date history shards. Measured correction (validated 2026-12-31
   on #2906): even with `--previous` the regeneration rewrites and deletes
   history shards — do not rely on it. The correct procedure is: regenerate
   compat.json + fence shards, then restore history wholesale from the merge
   result's pre-regen state (`git checkout HEAD -- data/compat/compat/history/`
   after committing the merge, or from the merge tree), keeping only compat.json
   and the fence shard updates. Never union or hand-merge history shards.
3. **Stacks bottom-up**: 2816 (#2780→#2815→#2894), 2819 (#2813→#2818→#2821),
   2859 (#2856→#2858→#2873), 2864 (#2850→#2863→#2866→#2868), 2871 (#2845→#2870),
   2876 (#2798→#2875), 2883 (#2806→#2882→#2892), 2886 (#2878→#2885→#2888→#2890).
   After each stack bottom lands, the stack tool rewrites member bases; never
   rebase them by hand.
4. **TIR-bearing lanes** (#2815, #2882, #2892, #2894 conflict in
   `benchmarks/compat2/probes/TIR_HASHES.json`): canonical regeneration via the
   workflow, never hand-merge.
5. **The semantic hot spots** — the real interventions:

   - `src/pyscriptc/lower/_call_attr.py`: #2796, #2808, #2845, #2870, #2880 all
     insert adjacent rows. Union — the integration tree carries the correct
     combined file.
   - `src/pyscriptc/lower/_calls.py`: #2873, #2894, #2896. Union — integration tree.
   - `src/pyscriptc/mirlower.py` + `tests/census_pins/pyscriptc.mirlower.json`:
     #2833 semantic union, then regenerate the pin (#2831, #2839, #2861 conflicts
     are pin-only — regenerate).
   - `src/pyscriptc/runtime/ps_rt.h`, `ps_seqcore.zig`, `runtime-abi.json`:
     #2885 semantic union with #2833's earlier runtime rows, #2890 follows; the
     runtime-abi.json table is a generated-adjacent contract — regenerate where
     the harness supports it, otherwise union exactly as the integration tree.
   - `src/pyscriptc/emit/llvm/_exprs.py` + `lower/_expr_compare.py` (#2835):
     semantic union, integration tree.
   - `tests/test_bytearray.py`: #2825/#2827/#2835/#2837 adjacent test insertions —
     union, integration tree.
   - `tests/test_e1_intbytes.py`: #2789/#2815/#2866 — union.
   - `tests/test_str_affix_range.py` (#2794), `tests/test_str_strip_chars.py`
     (#2870), `tests/test_ci_workflow.py` — union as in integration.
   - `docs/reference/divergences.md` + ledger: #2900 (D130) vs #2894 — the ledger
     regenerates; the markdown unions. #2894's `d39_int_base_message.py` add/add
     vs #2815: same probe both lanes added — keep one copy (identical content in
     integration).
   - `docs/superpowers/plans/*selfhost-inventory.json` (#2769): regenerate in place
     (assess + build_selfhost_inventory), never hand-merge. `tests/test_webcompiler.py`
     unions with the honest measured ceiling — already resolved in integration
     (160/184).

6. **Late lanes**: #2752 (site copy — merge nearest the launch so numbers stay
   fresh), #2776 (fuzz widening — independent, any position), #2904/#2906
   (probe/scalar-global — clean positions at the end). #2753 needs #2775/#2778
   merged FIRST so the macOS cold-cache timeout clears; then rerun #2753's CI
   before merging it.
7. **#2846/#2847** (nightly artifact PRs): superseded by newer nightlies — close,
   do not merge.
8. **Post-train**: regenerate the divergence ledger on final master (the moved
   rows the fixing lanes deliberately cause), then port the fuzz bytearray/
   memoryview/scalar-spell widenings from the integration branch to #2776
   (they cannot land before the bytearray lanes because master fences the shapes),
   and attribute the six newly byte-exact bytearray corpus probes.

## Validation already backing the train

The composition is not theoretical: `work/postfreeze-string-integration` carries
every lane through #2906, passes the focused-test unions, byte-matches all
relevant probes in strict direct/MIR, and — since 2027-01-01 — replays the fuzz
corpus byte-exact in strict (5600 contiguous seeds) AND non-strict island lanes
(200 seeds), including the widened bytearray/memoryview/round/format/empty-display
grammar. The merge train is sequencing work, not correctness risk.

## Deep-issue wave added 2027-01-02 (post-rc positions at the end)

Five new PRs join the train behind everything above, in this dependency order:

1. **#2913** (nightly-issue master gate) — CI-only, textually independent, any position.
2. **#2910** (strict-probes lane) — test infrastructure, independent.
3. **#2914** (decorator cascade, closes #2908/#2915) — touches lower/emit closure
   binding; union-resolve against earlier emitter lanes.
4. **#2916** (island writeback, closes #2901) — ps_island.c + emit/_abi.py +
   lower/_module_driver.py + runtime-abi.json row + census shards (regenerate,
   never hand-merge). Lands before #2917 since both touch the island seed plane.
5. **#2917** (island veneer carry, closes #2754) — same files as #2916 plus
   boxed.py/package.py; expect conflicts in emit/_abi.py (both add emission
   helpers beside each other — union) and census shards (regenerate after the
   union). The veneer-collision filter in package.py is independent text.
6. **#2918** (pool_map + threading args, closes #2751) — mostly additive files
   (new `_runtime_pool.py`, `lower/_poolmap.py`); conflicts limited to
   restlower/_threading.py cap constant, `__init__.py` lazy table,
   test_package_surface expectation, selfhost inventory (regenerate) and
   webcompiler ceilings (union the audit comments, take the higher numbers).

One cross-PR interaction to close after BOTH #2917 and #2918 land: the
veneer carry closure in boxed.py `veneer_sources()` needs a
`("pyscriptc._runtime_pool", ...)` entry so islanded programs spelling
`from pyscriptc import pool_map` resolve the veneer (the same bug class
#2754 fixed for parse/dump). Deliberately not pre-staged on #2917 because
the file only exists on #2918's branch and the carry could not be validated
there; it is one line plus a probe once both are on master.

All five carry their own probes and are byte-exact validated in strict and
non-strict lanes; #2916 additionally flips the probe-lane `global_mutation`
row to MATCH.
