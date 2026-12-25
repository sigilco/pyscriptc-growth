**Title**: Measurements: sqlite-utils as a single-file binary — 1.8x faster repeat-start than PyInstaller, zero per-launch /tmp file creation

Hi Simon — I've been validating a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real-world CLIs, and sqlite-utils
was one of the reference apps in our PyInstaller head-to-head. Given your documented
pip+Homebrew distribution philosophy this is strictly a measurements-first, opt-in data point —
no packaging change proposed unless you want one.

**What this is, honestly**: the tool embeds a stock CPython runtime plus sqlite-utils' own
sources into a single-file binary. Same-interpreter packaging — CPython semantics exactly as
written, nothing native-compiled. The pitch would be distribution shape only: no python install
or venv needed on the target machine.

**Measured** (linux x86-64, sqlite-utils latest, same machine same hour, methodology + raw JSON
public at https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md):

| | PyInstaller --onefile | pyscriptc onefile |
| --- | --- | --- |
| size | 15.34 MB | 15.50 MB |
| first-run cold start | 424 ms | 397 ms |
| warm cold start, median of 20 | 366 ms | 207 ms |
| files created in `/tmp` per launch (strace) | 84 | 0 |

- The PyInstaller comparison needed `--collect-all sqlite_utils` before the binary would run
  at all — the stock `--onefile` build dies on missing dist-info metadata. That per-project
  flag tax is exactly the friction this tool removes: the closure stages complete by construction.
- Behavioral validation: real database operations byte-exact vs the pip-installed oracle —
  insert/query/output formatting identical.
- The honest reading of the table: pyscriptc loses the size cell slightly (1%) and wins the
  repeat-start cell because there is no per-launch unpacking. For a tool often invoked in
  shell loops and pipelines, the per-launch cost is the one that compounds.

Binary + validation writeup: https://github.com/sigilco/pyscriptc-growth/releases/tag/showcase-v0.1

If single-file distribution is ever interesting for sqlite-utils, the build is a one-line
GitHub Action and I'm happy to open the PR. Either way, thank you — sqlite-utils made an
excellent benchmark subject precisely because its packaging story is already well-considered.

---

*draft for owner review — wave 1, third position. Receptivity evidence is the weakest of the
three (no binaries today, philosophy documented); pitch shaped accordingly: measurements-first,
explicitly opt-in, zero pressure. Cost of silence is low; the credibility upside of a simonw
response — even a thoughtful no — is high.*
