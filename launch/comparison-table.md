# PyInstaller vs pyscriptc — measured head-to-head

measured 2026-12-28, same linux x86_64 machine, same hour, no warmup tricks.
methodology: launch/comparison-methodology.md. raw data: comparison-raw.json. every cell below is what it is - the honest losses ship.

The pyscriptc binaries were built from the exact post-merge release tree (`sigilco/pyscriptc` master `e6e48403`), using `--force-island` onefile packaging. PyInstaller was 6.22.3 on Python 3.14.11.

| app | metric | PyInstaller --onefile | pyscriptc onefile |
|---|---|---|---|
| hello-cli | size MB | 11.28 | 14.12 |
| hello-cli | first-run cold ms | 182.4 | 180.0 |
| hello-cli | warm start ms (median of 20) | 187.3 | 58.7 |
| hello-cli | peak RSS help KB | 19840 | 23552 |
| hello-cli | files created in /tmp per launch | 37 | 0 |
| sqlite-utils | size MB | 15.34 | 15.50 |
| sqlite-utils | first-run cold ms | 328.6 | 340.9 |
| sqlite-utils | warm start ms (median of 20) | 342.7 | 209.5 |
| sqlite-utils | peak RSS help KB | 36692 | 39524 |
| sqlite-utils | files created in /tmp per launch | 84 | 0 |
| yt-dlp | size MB | 19.89 | 22.71 |
| yt-dlp | first-run cold ms | 388.0 | 457.5 |
| yt-dlp | warm start ms (median of 20) | 354.0 | 212.9 |
| yt-dlp | peak RSS help KB | 38280 | 41912 |
| yt-dlp | files created in /tmp per launch | 52 | 0 |

## what the numbers say

- **warm start: pyscriptc wins every cell, 1.6x-3.2x.** PyInstaller's onefile pays its bootstrap tax on every launch (187-354ms across these apps); pyscriptc drops to 59-213ms warm because the payload reads in place from the persistent extraction cache.
- **per-launch tempdir file creation: pyscriptc zero, always.** PyInstaller creates 37-84 files under a fresh `/tmp/_MEI...` directory on every launch. This is the unpacking tax, measured.
- **size: PyInstaller wins every cell honestly, by 0.16-2.84MB.** It strips harder. Ships as-is.
- **first-run cold: PyInstaller wins sqlite-utils and yt-dlp honestly; hello-cli is a 2ms pyscriptc win, effectively a tie.** pyscriptc extracts its embedded runtime once into the persistent cache; the measured first launches lose by 12-70ms where they lose. Ships as-is.
- **RSS: PyInstaller lower everywhere in the help cell (~2.8-3.6MB).** Ships as-is.

## honesty notes

- the pyscriptc binaries embed the full CPython runtime (same-interpreter packaging), PyInstaller embeds its own copy of the same. neither is native compilation; the comparison is packaging mechanics, not language implementation.
- cold and warm timing use `--help` uniformly, so application workload noise does not contaminate startup cost. RSS and tempdir creation are measured for both `--help` and one real workload; the table carries the help cell, and the raw JSON carries both.
- the first pyscriptc run uses a fresh supported `PYSC_ONEFILE_CACHE` root and the warm runs reuse it, matching how the shipped onefile behaves in a real user profile. PyInstaller does not get a persistent cache because its onefile design creates a fresh tempdir per launch.
- the pyscriptc extraction cache is persistent across launches; PyInstaller's tempdir is per-launch. warm numbers reflect exactly that design difference - it IS the comparison.
- sqlite-utils needed `--collect-all sqlite_utils` under PyInstaller before the binary worked at all (missing dist-info metadata kills --version). documented friction, see below.

## exact commands

```bash
# pyinstaller side (pyinstaller 6.22.3, python 3.14.11)
python -m PyInstaller --onefile --clean --log-level ERROR hello_cli.py
python -m PyInstaller --onefile --clean --log-level ERROR --collect-all sqlite_utils sq_entry.py
python -m PyInstaller --onefile --clean --log-level ERROR yt_entry.py

# pyscriptc side (master e6e48403, force-island onefile shape)
# hello-cli
python -m pyscriptc compile vtree --force-island --skip-check --emit bin \
  --embed-python bundle --onefile --strip-runtime \
  --no-host-deps \
  --bundle-exclude hypothesis --bundle-exclude mypy --bundle-exclude ziglang \
  --bundle-exclude pyrefly -o OUT

# sqlite-utils: the compiler host's wcwidth distribution is scan junk here
python -m pyscriptc compile vtree --force-island --skip-check --emit bin \
  --embed-python bundle --onefile --strip-runtime \
  --no-host-deps \
  --bundle-exclude hypothesis --bundle-exclude mypy --bundle-exclude ziglang \
  --bundle-exclude pyrefly --bundle-exclude wcwidth -o OUT

# yt-dlp: requests is absent from the PyInstaller build venv and excluded for parity;
# excluding it also excludes its compiled-extension charset-normalizer dependency.
python -m pyscriptc compile vtree --force-island --skip-check --emit bin \
  --embed-python bundle --onefile --strip-runtime \
  --no-host-deps \
  --bundle-exclude hypothesis --bundle-exclude mypy --bundle-exclude ziglang \
  --bundle-exclude pyrefly --bundle-exclude wcwidth --bundle-exclude requests -o OUT
```

measurement harness: python, stdlib-only, /usr/bin/time -v for RSS, strace -f counting `O_CREAT` file creation under /tmp for the tempdir column, time.perf_counter for wall. the harness source lives in `bench/measure.py`, the invocation spec in `bench/spec.release.json`, and the per-cell raw numbers in `comparison-raw.json` alongside this file. regenerate the raw file with `python3 launch/bench/measure.py launch/bench/spec.release.json launch/comparison-raw.json` after rebuilding the binaries at the paths in the spec.

## the friction cell that does not fit in a table

the stock PyInstaller sqlite-utils build **did not run**: `--version` dies because the dist-info metadata is not collected by default. every PyInstaller user learns the --collect-* flag family per-project. the pyscriptc builds carried metadata byte-exactly with no per-project flags. the excludes above prune compiler-host scan junk or match the benchmark venv dependency set; they are not per-project runtime knowledge. the scan-junk artifact itself is largely fixed post-#2545, with residual host-scan coupling tracked separately.
