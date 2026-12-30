# Draft issue for `yt-dlp/yt-dlp` - owner review required before sending

**Title**: Measurements for a zero-extraction single-file yt-dlp build

Hi. I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and yt-dlp
was the largest pure-Python conversion in the corpus.

yt-dlp already publishes standalone binaries, so this is not a suggestion that binary distribution
is missing. I wanted to ask whether the startup/distribution trade-off below is useful upstream
before preparing anything larger.

pyscriptc embeds a stock CPython runtime plus the package sources into one file. The packaged
program still runs on CPython with normal Python semantics. Its extraction cache is reused across
launches instead of unpacking into a fresh temporary directory every time.

Measured on Linux x86-64 against a PyInstaller onefile build of the same yt-dlp entry, with both
binaries using `--help` for the startup cell:

| metric | PyInstaller onefile | pyscriptc onefile |
|---|---:|---:|
| size | 19.89 MB | 22.25 MB |
| first-run cold start | 375.1 ms | 479.9 ms |
| warm start, median of 20 | 436.1 ms | 226.4 ms |
| peak RSS | 38.5 MB | 40.1 MB |
| files created in `/tmp` per launch | 52 | 0 |

The size and RSS cells are honest losses; the first-run cold cells are single samples
reported exactly as measured. The measurable difference is warm-start cost and per-launch
temporary-directory writes.

Behavioral validation:

- live YouTube extraction output byte-exact against the pip-installed oracle for the tested URL,
  including warning and rate-limit paths
- a real media download produced bit-identical files through the binary and the oracle
- `--version` output byte-exact
- the validated closure used yt-dlp 2026.12.12 from its locked PyPI wheel

Validation writeup:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/yt-dlp/one-pager.md>

Measurement table and raw data:
<https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md>

Would measurements like these be useful in the packaging discussion, or is the current build
pipeline deliberately settled? If not, feel free to close this. yt-dlp was useful to test because
it is a large dependency-free Python application with real network, extractor and file-output
behavior.

## Internal review notes

- Verify the quoted measurements still match the final release table before sending; the
  first-run cold cells are shape-dependent single samples. Confirm the supported platform matrix
  before naming platforms.
- Do not send before v0.13.2 artifacts exist. Replace the evidence links with the final release
  workflow artifacts when available.
- yt-dlp already has a binary pipeline, so the ask must stay measurement-first and must not imply
  that PyInstaller is broken or that upstream asked for a replacement.
- Check upstream issue/PR etiquette carefully before sending. yt-dlp receives heavy support noise;
  if this looks like a packaging advertisement rather than a maintainer-useful measurement, do not
  send it.
