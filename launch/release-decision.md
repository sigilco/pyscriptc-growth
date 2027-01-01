# Release decision needed — what ships before 01-06

The launch hard-requires a PyPI+GitHub release carrying the island line. Every load-bearing
artifact depends on it: the Action compiles with `--force-island`, the quickstart needs #2543's
homeless fix, the showcase dogfood workflow pins `pyscriptc-version`. Two options:

## Option A — cut v0.14.0 with the milestone incomplete

- v0.14.0 milestone = the native-surface rearchitecture: 17 open implementation issues, paused
  per the spike-loop reprioritization. Shipping v0.14.0 now means the milestone either gets
  re-scoped (issues moved to v0.15.0) or the version ships with its namesake work unfinished.
- COST: versioning semantics — anyone reading the milestone expects memory-management
  rearchitecture. The 0.14 line was publicly framed as "we cant ship any longer without memory
  mgmt" internally, though nothing public promises it.
- GAIN: one train, no cherry-pick branch, the master the launch validates is the master that ships.

## Option B — cut v0.13.2 with the island line cherry-picked

- Cherry-pick set: the island emulation + payload-fidelity arc (#2521 #2525 #2529 #2531 #2532
  #2534 #2535 #2539 #2544 #2545 #2551 once merged). These are precisely the launch-relevant fixes.
- COST: a release branch, cherry-pick validation (the island tests are the evidence — they are
  self-contained), and master/v0.13.2 divergence to manage for exactly one release cycle.
- GAIN: v0.14.0 keeps its meaning; the native-surface work resumes post-launch without a
  versioning asterisk. The launch story never mentions version numbers anyway.

## Recommendation

**Option B.** The launch content never says "0.14" anywhere — it says "pip install pyscriptc".
The milestone's meaning is worth more than the cherry-pick cost, which is mechanical: the island
arc is self-contained (tests prove each piece) and the merge-train order is known. If the train
finishes merging by 12-30, the cherry-pick is a same-day job; the release can cut 01-02 with
quickstart re-verified against the actual artifact 01-03, inside the 01-05 deadline.

Either way the clock: release cut by **01-02** or the cold quickstart re-verification (01-05)
has no final artifact to verify.


## Update — the cherry-pick cost evaporates (measured 2026-12-25)

`git log v0.13.1..master` is now 36 commits, ALL of them CI-green merged increments, and
NONE of them is the paused v0.14.0-milestone rearchitecture work — that lives in open issues
and unmerged PRs, not on master. The island arc is the top slice, the rest are
self-contained native-lane increments (bytearray, hash family, sys.getrefcount, sandboxing
layer 1, emit-lib lane, cached driver) that each shipped green and reversible.

So option B collapses to: **tag master as v0.13.2 at the post-train island-line commit**
(`92aab62c`, or a later master only after re-running the launch verification). Zero
cherry-picking, zero divergence — the master the launch validates is byte-identical to the
release. The only thing the owner is actually deciding is the version number, i.e. what the
v0.14.0 milestone means. Recommendation stands: v0.13.2.

## Re-measurement complete (2026-12-25)

The comparison table was re-measured against the exact post-merge release tree
(master `92aab62c`) after #2539 and #2551 merged. The release-candidate worktree
used for the builds is byte-identical to that master tree. The published table
now carries the new cells: warm starts 1.6x-3.2x for pyscriptc, PyInstaller
creates 37-84 files under `/tmp/_MEI...` per launch versus zero for pyscriptc,
and the size/RSS/first-cold losses ship honestly.

## Final candidate refresh (2026-12-26)

The comparison table and quickstart evidence were refreshed against exact master `1da7d40e9bce15cb68fd5bdb57dc06002eb13183`
after the launch-scope correctness train (#2580/#2582) merged. The measured headline is now
1.7x-2.9x warm-start advantage, 37-84 PyInstaller `/tmp` file creations versus zero,
with the size/RSS/first-cold losses still carried honestly in the table.

## Exact-commit rehearsal green (2026-12-26)

The release rehearsal for exact master `1da7d40e9bce15cb68fd5bdb57dc06002eb13183` completed successfully with no publish:
https://github.com/sigilco/pyscriptc/actions/runs/51890557955.
This covers the release build matrix, dist verification, runtime packs, browser bundle, and the
wheel verify path on that candidate. The owner-approved #2577/#2578 correctness merges then moved
master, so `1da7d40` is superseded as the v0.13.2 candidate; see the e7ca2d51 refresh below.

## Owner-approved candidate refresh (2026-12-26, master e7ca2d51)

The owner explicitly approved merging #2577 and #2578, moving the candidate to exact master
`e7ca2d51e85e742a5fbe91f8b5f9eeb7f8d2465f`. The comparison table and clean-container quickstart
were rebuilt and re-measured on that exact commit. The quiet final measurement still shows a
1.7x-2.9x warm-start advantage, zero pyscriptc `/tmp` file creation versus 37-84 for PyInstaller,
and honest PyInstaller wins on size, RSS and first-run cold cells. Both exact-commit release gates
are now green for this SHA; the earlier `1da7d40` rehearsal and rc dry-run are historical evidence
only, not sufficient release gates for `e7ca2d51`.

The release rehearsal for exact master `e7ca2d51e85e742a5fbe91f8b5f9eeb7f8d2465f` completed
successfully with no publish: https://github.com/sigilco/pyscriptc/actions/runs/51935783589.
The rc prepare dry-run also completed successfully against that exact base commit:
https://github.com/sigilco/pyscriptc/actions/runs/51945259253. It plans
`0.13.1 -> 0.13.2rc1`, tag `v0.13.2-rc.1`, base `e7ca2d51e85e742a5fbe91f8b5f9eeb7f8d2465f`,
with both rc gates green (`rc count` and the exact-commit rehearsal). No branch, PR or tag was
created. `RELEASE_TOKEN` is still absent from the workflow environment (`HAVE_RELEASE_TOKEN: false`),
so the real rc cut needs that secret configured or an owner-pushed tag.

## Current master rehearsal green (2026-12-26, master 0db088ef)

Current master moved from `e7ca2d51` to `0db088efa37a73a864e0420b18ac76bffbccb6d2` through #2613.
That commit touches only CI triage docs, agent instructions, and the compat input-drift test; it does not change compiler, runtime, packaging, or benchmarked application code, so the `e7ca2d51` comparison and quickstart evidence still describe the same product bits.

The exact-commit release rehearsal for `0db088efa37a73a864e0420b18ac76bffbccb6d2` completed successfully with no publish:
https://github.com/sigilco/pyscriptc/actions/runs/51973119812.
This is now the rehearsal gate for the v0.13.2 rc parent commit. The remaining rc action is still owner-only: rerun the rc prepare dry-run against `0db088ef` if desired, then cut the rc after configuring `RELEASE_TOKEN` or by pushing the tag manually.

## Release mechanics note (2026-12-26)

The repository release policy adds one step before the stable tag: because this train touched
packaging (`#2560` and `#2563`), v0.13.2 must first go through a `v0.13.2-rc.N` tag (`0.13.2rcN` in
`pyproject.toml`). The exact-commit rehearsal remains the gate for the final parent commit; after it is
green, the owner-facing sequence is run the rc prepare dry-run, cut the rc on owner signal, verify the
produced artifact shape, then cut stable v0.13.2. Agents still do not dispatch the real cut or push tags.

The historical rc prepare dry-run on superseded base `1da7d40` is
https://github.com/sigilco/pyscriptc/actions/runs/51899359986. It is retained only as process
evidence; the owner-ready dry-run is the exact `e7ca2d51` run recorded above.

## Open launch-scope adoption fix (2026-12-27)

pyscriptc PR #2652 is open and unmerged. It fixes two adoption-shape bugs found by the
showcase dogfood: hyphenated program checkout names such as `yt-dlp`, and same-named program
directories hiding their real dependency from locked-wheel staging (which made
`sqlite-utils --version` fail through missing `.dist-info` metadata). The pinned yt-dlp,
sqlite-utils and ssh-audit showcase targets compile and run with that PR applied. If the owner
includes it in v0.13.2, it is launch-scope but still requires the usual refresh: quickstart,
comparison measurement, exact-commit rehearsal and rc dry-run on the new master. Current green
release evidence remains for master `0db088ef` without it.

## Release-scope freeze decision (2026-12-25)

Non-launch implementation PRs other than owner-approved exceptions should stay unmerged until v0.13.2 is cut, even when green. #2577 and #2578 were merged at explicit owner request and required the e7ca2d51 revalidation above.

Update 2026-12-27: #2667 was also merged at explicit owner request because it unblocked browser-callable wasm libraries. Master is now `e6e484038782f9fca3483cea75514e99e220a19d`; the green `0db088ef` rehearsal and the `e7ca2d51` evidence are historical unless the owner cuts from that older parent.

Update 2026-12-28: the exact-commit rehearsal for `e6e484038782f9fca3483cea75514e99e220a19d` completed successfully with no publish after rerunning one cancelled zero-step macOS runtime-pack lane: https://github.com/sigilco/pyscriptc/actions/runs/52199470123. Together with the cold quickstart verification and refreshed comparison measurement on the same commit, `e6e48403` is the newest commit with the quickstart, comparison and rehearsal gates green. Any later merge still requires the quickstart/comparison/rehearsal refresh before it can be the rc parent.
In particular the ARC allocator-hardening PR (#2557) is fully green but is memory-hardening
scope, not island-launch scope; merging it before the cut would make the validated
benchmark/quickstart commit stale for no launch benefit. The same freeze applies to the
dynval stack (#2548/#2553): repair and keep it green, but merge it after the release unless
the owner explicitly chooses to re-verify and widen scope.

## Merge-scope decision matrix (2026-12-28)

The newest fully evidenced rc parent is still exact master `e6e48403`: quickstart, comparison and
rehearsal are green there. Every additional merge, even a workflow-only one, makes a later commit
the candidate and requires the same refresh before the real tag. The practical choices are:

| scope | contents | benefit | cost/risk | recommendation |
|---|---|---|---|---|
| freeze now | cut from `e6e48403` as-is | fastest and lowest-risk path to v0.13.2 | ships without the six consumer-priority patches and without the release-workflow repairs | acceptable only if launch date dominates |
| release hardening minimum | #2709, #2710 and #2717 before rc, plus #2719 if it finishes green | draft release starts correctly tagged, bench assets survive the same-tag race, checksum rows are unique, and the clean slim-container quickstart no longer requires a system compiler or zlib development files | mostly workflow/packaging scope, but still requires the exact-commit rehearsal refresh; #2709/#2710 need the validated mechanical test-helper resolution | include before rc |
| consumer correctness patch | #2681-#2686, optionally fully-green #2704-#2708 and the fully-green #2715 scalar write/append stack top | fixes the reported wasm memory retention and numeric/string performance gates plus adjacent correctness | compiler/runtime scope; requires quickstart, comparison and rehearsal refresh | include only if the owner wants v0.13.2 to answer the consumer report, not merely the PyInstaller launch story |
| full green train | the 35 non-stacked PRs plus registered stacks | clears the implementation backlog | largest revalidation and merge-intervention cost; mostly v0.14 scope | hold until after v0.13.2 unless the owner deliberately widens scope |
| CI capacity | #2711 | halves queued Apple jobs per future PR and reduces the manual retry loop | no product surface; still a commit that requires release-evidence refresh if merged before rc | merge either before the post-release implementation batch or before rc only if the retry loop blocks the required rehearsal lanes |

The narrow recommended pre-rc set is #2709, #2710 and #2717, with #2719 joining if its CI finishes green because it removes a demonstrated first-install failure. #2681-#2686 remain the one deliberate product-scope decision. #2711 can land independently whenever the owner wants to reduce CI starvation; it is not launch content. Fully-green #2663 is a separate small candidate if the owner wants the consumer-reported wasm CLI discoverability repair in the same release.

## Backlog-merge scope expansion (2026-12-29)

The owner explicitly approved merging the six consumer PRs and then instructed the session to review,
close and merge the large PR backlog. That instruction supersedes the earlier freeze-in-place operating
assumption for implementation order. It does not relax the release evidence gate: because master has
moved far beyond `e6e48403`, no commit is rc-ready until the quickstart, fair comparison and
exact-commit rehearsal are refreshed after the merge wave settles.

## Final merge-wave outcome (2026-12-30)

The owner deliberately widened scope and the backlog wave is now complete: every open implementation PR
was either merged or closed as superseded/stale, and final master is `d6a1a0aa767019f2e7c5cdea64d3c6df207a7b96`.
That makes the earlier "freeze now" and "hold the full train" rows historical operating options, not the
current state. The v0.13.2 candidate is therefore the final merge-wave master once its evidence refresh
finishes, not `e6e48403`.

The working recommendation remains `v0.13.2` rather than `v0.14.0` because the v0.14 native-surface and
memory-rearchitecture milestone is still incomplete. The owner should treat that as a numbering decision
rather than an automatic consequence of the merge wave: v0.13.2 is now a large feature-bearing patch-line
release, but cutting `v0.14.0` early would misstate the milestone's rearchitecture scope. The release gates
remain unchanged and blocking: final master CI, exact-commit quickstart, fair comparison measurement,
release rehearsal on the exact rc parent, rc artifact verification, then stable-tag verification.

## Post-freeze owner scope decision (2026-12-30)

The owner chose to treat the static-musl libm crash as launch-blocking and to rerun the exact rehearsal
rather than ship v0.13.2 with the known crash. PR #2762 therefore merged fully green. Because the exact
rehearsal had to be rerun anyway, the already-green non-product validation/CI lanes #2759, #2760 and
#2763 also merged. The new rc parent candidate is exact master
`1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa`; all prior quickstart, comparison and rehearsal evidence is
historical until refreshed or explicitly justified as unaffected. Replacement rehearsal run
https://github.com/sigilco/pyscriptc/actions/runs/52795957916 is in progress.

Product-scope v0.14 lanes #2750, #2753 and #2755 remain outside the release candidate unless the owner
makes another explicit scope decision. The recommended numbering remains v0.13.2 for the same milestone
reason above.

## Exact-head evidence refresh (2026-12-30 17:20 UTC)

The replacement exact head `1039d876aa0ee288d9bbbe55edb4b17f9fe13aaa` now has its clean-container quickstart receipt and comparison evidence refreshed. The quickstart chain passes in a clean `python:3.13` build container and then in Python-less `debian:bookworm-slim`, including `env -i`; the produced onefile is 14,051,021 bytes. The refreshed comparison remains directionally unchanged and is now 1.9x-3.7x warm-start faster than PyInstaller across hello-cli, sqlite-utils and yt-dlp, with zero per-launch temp writes. The launch-copy evidence gate passes for all 11 public drafts. Release-bundle/rehearsal evidence on that head was green: rehearsal run 52795957916 and master CI run 52795175378 both passed, the downloaded 9-file release bundle passed every `sha256sum -c` row, and the Linux compiler plus exact runtime pack passed an offline clean-container force-island smoke. Dry-run-only `cut-release` run 52805491739 also passed that head's rc bar for `0.13.2rc1` / `v0.13.2-rc.1`.

## Final exact-head refresh (2026-12-30 20:05 UTC)

The three remaining non-product lanes (#2764 oracle fuzz widening, #2767 backend-tier documentation and #2768 musl-libm documentation) merged after the `1039d876a` evidence refresh. The final rc parent candidate is therefore `0d83649e27c77cf381fd4295b2f050798d5dfa82`. Its delta from `1039d876a` is exactly `ARCHITECTURE.md`, `docs/reference/cli.md`, `scripts/differential_fuzz.py` and `tests/test_differential_fuzz.py`, so the quickstart, comparison and demo evidence measured on `1039d876a` remains evidence for the same product surface rather than merely historical evidence.

Exact-head replacement rehearsal `52822462022` is fully green on `0d83649e`, including both Apple builds, both runtime packs, the browser compiler bundle and checksum/draft-release assembly. The downloaded release bundle passes every `sha256sum -c` row. In an offline clean container, the Linux compiler plus the exact runtime pack compiled a force-island program and the resulting relocatable binary printed `release island ok` with exit 0 and empty stderr under `env -i` in `debian:bookworm-slim`. Dry-run-only `cut-release` run `52828482401` passed the exact-head rc bar for `0.13.2rc1` / `v0.13.2-rc.1` and confirmed `HAVE_RELEASE_TOKEN=false`.

Final master CI `52822319250` is now green on `0d83649e` after the successful macOS retry. The only rc blocker was owner-controlled `RELEASE_TOKEN` or a manual tag push. PR #2772 then merged because the prerelease `cut-release` automation itself was broken, and PR #2773 merged after a fully green matrix because the Apple concurrency group cancelled older queued lanes. The fresh rc parent candidate is `3adfea00aeb1f0fbf35469f7e53a978b4a46d0b9`; exact rehearsal `52844323225` is running on that head. The product surface remains unchanged from the measured evidence.

## Final rc-parent evidence (2026-12-30 22:20 UTC)

Exact-head replacement rehearsal `52844323225` is fully green on `3adfea00aeb1f0fbf35469f7e53a978b4a46d0b9`, including both Apple builds, both runtime packs, the browser compiler bundle and checksum/draft-release assembly. Final master CI `52844252507` is green on the same commit. The downloaded release bundle passes all 8 `sha256sum -c` rows.

The offline clean-container smoke is stronger than the previous native-only shape: in a networkless `ubuntu:24.04` container, the bundle's Linux compiler plus the exact unpacked runtime pack compiled a `fractions` program explicitly routed to the island lane. The compile report records `requiresLibpython: true` and `islandImports: ["fractions"]`; the relocatable output printed `release island 11/12` with exit 0 and empty stderr under `env -i`.

Dry-run-only `cut-release` run `52851450239` passed the exact-head rc bar for `0.13.2rc1` / `v0.13.2-rc.1` (`BAR_PASSED=true`, including the release perf smoke), created no branch, PR or tag, and confirmed `HAVE_RELEASE_TOKEN=false`. The only remaining rc blocker is owner-controlled `RELEASE_TOKEN` configuration or a manual rc tag push. The measured quickstart/comparison/demo evidence remains valid for the same product surface because no post-`1039d876a` delta through `3adfea00a` touches `src/`, `packaging/` or runtime product files.

## Known-issue input for the rc call (2027-01-01)

Two correctness findings characterized after the evidence freeze, both pre-existing on the exact rc commit `3adfea00` (not regressions), both documented on their issues with precise minimizations. The owner should weigh them explicitly when cutting the rc:

- **#2901 — silent wrong answer in default compiles**: multiplication-shaped module-global mutations (`x = x * k`, int and float, straight-line included) always print the stale initial value in non-strict compiles because the demote heuristic islands the mutation and the island writeback never reaches native slots. Strict compiles correct; addition/subtraction unaffected. The demote heuristic's documented wide-lean calculus is wrong in practice.
- **#2908 — compiler crash in default compiles**: any Callable-annotated decorator applied at module scope crashes the non-strict compile with an internal `KeyError` in `emit_closure` (no functools needed — the typed decorator is the trigger). Strict compiles correct; unannotated decorators correct in both modes. Typed decorators at module scope are common in real Python, so first-run users in the default mode can hit a raw internal error.

Both are v0.14-depth design work (writeback-vs-fence for #2901, cascade-vs-trampoline for #2908); neither is a stopgap candidate. Neither affects the strict lane or the measured evidence. The launch copy makes no decorator claims, so nothing public is contradicted; the question is whether default-mode crash/wrong-answer severity warrants holding the rc for the fixes or shipping with both documented as known issues in the release notes. The rc content itself is unchanged by this note — the evidence above stands.
