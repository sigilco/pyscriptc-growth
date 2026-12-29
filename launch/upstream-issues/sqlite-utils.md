# Draft issue for `simonw/sqlite-utils` - owner review required before sending

**Title**: Single-file binary builds of sqlite-utils: interest in upstreaming the packaging?

Hi. I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and
sqlite-utils was one of the behavioral passes in the corpus.

pyscriptc embeds a stock CPython runtime plus the package sources and locked dependency wheels
into one file. The packaged program still runs on CPython with normal Python semantics. The user
can copy one file to a machine without installing Python or creating a virtual environment.

Measured on Linux x86-64 against a PyInstaller onefile build of the same sqlite-utils entry,
with both binaries using `--help` for the startup cell:

| metric | PyInstaller onefile | pyscriptc onefile |
|---|---:|---:|
| size | 15.34 MB | 15.50 MB |
| first-run cold start | 328.6 ms | 340.9 ms |
| warm start, median of 20 | 342.7 ms | 209.5 ms |
| peak RSS | 36.7 MB | 39.5 MB |
| files created in `/tmp` per launch | 84 | 0 |

The first-run, size and RSS cells are honest losses. The useful difference is that pyscriptc
reuses its extraction cache instead of unpacking into a fresh temporary directory on every
launch.

Behavioral validation:

- insert, query and schema output byte-exact against the pip-installed oracle
- `sqlite-utils --version` works because the locked wheel `.dist-info` metadata is carried
- the validation closure included click, click-default-group, pluggy, python-dateutil,
  sqlite-fts4, tabulate and tzdata

Validation writeup:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/sqlite-utils/one-pager.md>

Measurement table and raw data:
<https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md>

Would you be interested in a PR that builds and attaches single-file binaries during release?
If not, feel free to close this. sqlite-utils was useful to test because it exercises real
sqlite behavior through click, pluggy, dateutil and tabulate.

## Internal review notes

- Rebuild with the final v0.13.2 compiler and re-measure size, cold start, RSS and behavior
  before sending; the quoted spike-time binary measurements are shape-dependent. Confirm the
  supported platform matrix before naming platforms.
- Do not send before v0.13.2 artifacts exist. Replace the evidence links with the final release
  workflow artifacts when available.
- This is a reach: sqlite-utils has a pip/Homebrew distribution philosophy rather than a binary
  release history. The tone must stay opt-in and measurement-first.
- The PyInstaller comparison is packaging evidence, not a criticism of PyInstaller or of
  sqlite-utils' current distribution choices.
