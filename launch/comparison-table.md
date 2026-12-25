# PyInstaller vs pyscriptc — measured head-to-head

measured 2026-12-25, same linux x86_64 machine, same hour, no warmup tricks.
methodology: launch/comparison-methodology.md. raw data: comparison-raw.json. every cell below is what it is - the honest losses ship.

| app | metric | PyInstaller --onefile | pyscriptc onefile |
|---|---|---|---|
| hello-cli | size MB | 12.68 | 13.46 |
| hello-cli | first-run cold ms | 216.1 | 187.8 |
| hello-cli | warm cold ms (median of 20) | 228.8 | 62.3 |
| hello-cli | peak RSS help KB | 21248 | 23552 |
| hello-cli | tempdir writes per launch (strace) | 3 | 0 |
| sqlite-utils | size MB | 14.66 | 15.14 |
| sqlite-utils | first-run cold ms | 336.9 | 423.7 |
| sqlite-utils | warm cold ms (median of 20) | 345.2 | 210.6 |
| sqlite-utils | peak RSS help KB | 37080 | 39436 |
| sqlite-utils | tempdir writes per launch (strace) | 44 | 0 |
| yt-dlp | size MB | 18.98 | 21.32 |
| yt-dlp | first-run cold ms | 326.7 | 373.1 |
| yt-dlp | warm cold ms (median of 20) | 329.3 | 180.3 |
| yt-dlp | peak RSS help KB | 38424 | 40252 |
| yt-dlp | tempdir writes per launch (strace) | 3 | 0 |

## what the numbers say

- **warm cold start: pyscriptc wins every cell, 1.6x-3.7x.** PyInstaller's onefile pays its
  bootstrap tax on every launch (230-345ms flat across apps); pyscriptc drops to 62-210ms
  warm because the payload reads in place from the extraction cache.
- **tempdir writes: pyscriptc zero, always.** PyInstaller writes into a fresh tempdir on every
  launch (3-44 write syscalls depending on closure size). This is the unpacking tax, measured.
- **size: PyInstaller wins every cell honestly, by 3-9%.** It strips harder. Ships as-is.
- **first-run cold: mixed.** pyscriptc extracts its embedded runtime once into
  ~/.cache/pyscriptc/onefile; that first extraction costs more than PyInstaller's first
  extraction on bigger closures (sqlite-utils, yt-dlp), less on the control. Ships as-is.
- **RSS: PyInstaller marginally lower everywhere (~2-3MB).** Ships as-is.

## honesty notes

- the pyscriptc binaries embed the full CPython runtime (same-interpreter packaging),
  PyInstaller embeds its own copy of the same. neither is native compilation; the comparison
  is packaging mechanics, not language implementation.
- the pyscriptc extraction cache is persistent across launches; PyInstaller's tempdir is
  per-launch. warm numbers reflect exactly that design difference - it IS the comparison.
- sqlite-utils needed `--collect-all sqlite_utils` under PyInstaller before the binary
  worked at all (missing dist-info metadata kills --version). documented friction, see below.

## exact commands

```bash
# pyinstaller side (pyinstaller 6.x, python 3.14)
python -m PyInstaller --onefile --clean --log-level ERROR hello_cli.py
python -m PyInstaller --onefile --clean --log-level ERROR --collect-all sqlite_utils sq_entry.py
python -m PyInstaller --onefile --clean --log-level ERROR yt_entry.py

# pyscriptc side (0.14.0-line compiler, force-island onefile shape)
python -m pyscriptc compile VTREE --force-island --skip-check --emit bin \
  --embed-python bundle --onefile --strip-runtime \
  --bundle-exclude hypothesis --bundle-exclude mypy --bundle-exclude ziglang \
  --bundle-exclude pyrefly -o OUT
```

measurement harness: python, stdlib-only, /usr/bin/time -v for RSS, strace -f counting
openat/creat/mkdir writes under /tmp for the tempdir column, time.perf_counter for wall.
the harness source and per-run raw numbers live in comparison-raw.json alongside this file.

## the friction cell that does not fit in a table

the stock PyInstaller sqlite-utils build **did not run**: `--version` dies because the
dist-info metadata is not collected by default. every PyInstaller user learns the
--collect-* flag family per-project. the pyscriptc builds carried metadata byte-exactly
with no per-project flags (the excludes above prune host-scan junk - a known artifact
of the current compile host scan, tracked as pyscriptc#2527, not per-project knowledge).
