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
  #2534 #2535 #2539 #2544 #2545 #2547 once merged). These are precisely the launch-relevant fixes.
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
