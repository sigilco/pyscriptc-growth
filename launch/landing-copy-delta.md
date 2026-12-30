# pyscriptc.dev landing delta: what the launch story needs vs what the page said

Current page (fetched 2026-12-25) leads with the native lane: "compiles typed Python into a
native program", headline numbers 24x faster compute loops / 142KB binary / 5.8x leaner memory.
Per the runbook the launch story is island-first, "PyInstaller without the unpacking tax",
with the native lane as roadmap upside, never the headline. Concrete deltas:

## Hero

- KEEP: "Ship your Python as one small, fast file." It works for both lanes.
- CHANGE the subhead from native-first to coverage-first. Suggested:
  "pyscriptc packages real Python programs, including yt-dlp, sqlite-utils and ssh-audit, as
  single files that start in milliseconds and never unpack themselves to a temp dir. A growing
  typed subset also compiles straight to machine code."
- ADD the proof hook under the fold: "97 real projects assessed, 77 behaviorally validated against CPython:
  stdout, stderr and exit semantics on the tested surface, including error paths where tested.
  The corpus is public."

## Numbers section

- KEEP the native-lane micro-benchmarks but move them below the fold under "the native lane
  today". They are honest and impressive for what they measure.
- ADD the head-to-head table (link launch/comparison-table.md): warm starts 1.7x-3.2x faster
  than PyInstaller onefile, zero per-launch /tmp file creation strace-verified, and the honest
  size/RSS-loss cells shown as-is. The honest losses are the credibility engine.

## Install line

- `uv tool install pyscriptc` is verified working in a clean container. The #2546 version
  coupling is properly fixed in merged PR #2551 (bytecompile through the pack's own interpreter,
  validated on a 3.13 host): no python-version pin is needed on this line.
- ADD the second line every reader needs next: the exact canonical command validated on the
  release tree, `pyscriptc build app.py --skip-check --emit bin -o app --embed-python bundle
  --onefile --strip-runtime`. The artifact lands at `app.onefile`.

## What must not ship

- Any implication that the island lane is "not really compiling". The runbook framing: two
  lanes, one binary. The island lane IS the coverage story.
- The 24x/142KB numbers as the headline. They measure typed compute loops, and HN will
  correctly read a headline like that as the claim for real programs, which it is not.

## Status

Implemented in [pyscriptc PR #2633](https://github.com/sigilco/pyscriptc/pull/2633) and refreshed
to the final measurement in [pyscriptc PR #2748](https://github.com/sigilco/pyscriptc/pull/2748). The page
source is `apps/web` in `sigilco/pyscriptc`; the earlier unknown-repo note is obsolete. Owner
review of the final landing copy is still required before launch.
