# PyInstaller head-to-head benchmark spec — MUST exist before launch

The comparison table is the launch's load-bearing artifact. Measured, reproducible, in this repo.

## Reference apps (3, escalating)
1. hello-cli: a trivial argparse CLI (control case)
2. sqlite-utils: mid-size real tool with a real dep closure
3. yt-dlp: the heavy pure-python marquee

## Matrix
Each app built two ways on the same linux x86_64 machine:
- PyInstaller --onefile (latest stable, default flags — how users actually run it)
- pyscriptc single-file (force-island onefile)

## Measurements per cell
- artifact size MB
- cold start ms, FIRST run with a fresh pyscriptc extraction-cache root (the first-launch unpack cost lives here); PyInstaller pays its own first-launch extraction by design
- warm start ms (median of 20), reusing that same cache root exactly as a real user profile does
- cold/warm timing uses `--help` uniformly so workload noise does not contaminate startup cost
- peak RSS during --help and during one real workload
- strace verification: files created in `/tmp` per launch (the differentiator — expect PyInstaller >0, pyscriptc 0)

## Output
launch/comparison-table.md — the markdown table + raw JSON + exact commands, committed here.
Rules: same machine, same hour, no warmup tricks, PyInstaller given its best case (defaults).
If pyscriptc loses a cell honestly, the cell ships as-is.

## Measurement host

The launch host is the linux x86_64 measurement VM: Ubuntu 22.04, kernel 6.8.0-1060-aws,
8 Intel Xeon vCPUs at 2.4 GHz and 32 GB RAM. Before the final measurement, stale temporary
build trees, orphaned validation processes and an autorefreshing CI browser tab were removed
because they measurably contaminated process-startup timings. The exact-commit harness then waits
for the host load to settle and refuses to time cells while known compile/test stragglers are active.
The measured sequence itself remains exactly one cold first run followed by 20 warm runs; no extra
warmup iterations are inserted inside a cell.
The cold cell is therefore a single sample and is noise-sensitive; copy must not turn it
into an ordering claim beyond the measured cell. The warm median is the packaging-cost
comparison used in launch prose.

## Rebuild path

The pyscriptc side is reproducible with `launch/bench/rebuild_pyscriptc.py`:

```bash
python3 launch/bench/rebuild_pyscriptc.py \
  --compiler /path/to/pyscriptc-checkout \
  --root /tmp/bench-release \
  --label <exact-compiler-sha> \
  --spec-out /tmp/bench-release/spec-<exact-compiler-sha>.json \
  --refresh-vtrees
python3 launch/bench/measure.py \
  /tmp/bench-release/spec-<exact-compiler-sha>.json \
  launch/comparison-raw.json
```

The rebuild script pins the three vendored input closures, prunes pip's host-side
scaffolding back to the measured site-package trees, compiles the three force-island
onefiles with the commands recorded in the comparison table, and writes the measurement
spec. It passes `--no-host-deps`: optional imports absent from the pinned input closure
must stay absent rather than being filled from the compiler host's site-packages.
PyInstaller cells are rebuilt separately only when the PyInstaller version or reference
inputs change. The host-isolated path was validated on master `69659edf`: all three
force-island onefiles compiled with `--no-host-deps`; hello printed `hello benchmark`,
sqlite-utils returned `[{"1": 1}]` with no stderr, and yt-dlp completed the measured
file-URL JSON workload with rc 0, 1,996 output bytes and no stderr. The produced sizes
were 14,139,948 bytes for hello-cli, 15,404,653 for sqlite-utils and 22,245,969 for
yt-dlp. This is an intermediate correctness receipt only; final launch measurements are
still rerun on the final merge-wave commit.
