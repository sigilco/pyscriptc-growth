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
- cold start ms, FIRST run after binary lands in a fresh dir (the unpack tax lives here)
- cold start ms, warm (median of 20)
- peak RSS during --help and during one real workload
- strace verification: tempdir writes per launch (the differentiator — expect PyInstaller >0, pyscriptc 0)

## Output
launch/comparison-table.md — the markdown table + raw JSON + exact commands, committed here.
Rules: same machine, same hour, no warmup tricks, PyInstaller given its best case (defaults).
If pyscriptc loses a cell honestly, the cell ships as-is.
