# Draft issue for `jarun/buku` - owner review required before sending

**Title**: Single-file binary build of buku: interest in upstreaming the packaging?

Hi. I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and buku
was one of the behavioral passes in the corpus.

buku is pip-distributed today, so users need a Python installation or a pipx-style setup before
they can use it. pyscriptc embeds a stock CPython runtime plus the package sources into one file.
The packaged program still runs on CPython with normal Python semantics; the practical difference
is that a user can copy one file to a machine without installing Python first.

Measured on Linux x86-64:

- single-file binary: 4.2 MB
- reference virtual environment: 37 MB
- bookmark add and list behavior: byte-exact against the pip-installed oracle, including sqlite
  database creation, record insertion and formatted output
- `--version`: byte-exact, including buku's waiting-for-input line

The conversion used buku's core bookmark paths. Encryption-adjacent dependencies were not needed
for those paths in the validated closure, so this should be read as a packaging measurement rather
than a claim that every optional feature has been revalidated.

Validation writeup:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/buku/one-pager.md>

Would you be interested in a PR that builds and attaches single-file binaries for the platforms
validated by pyscriptc's release lane? If not, feel free to close this. buku was useful to test
because it is a real sqlite-backed CLI with stateful behavior instead of only startup behavior.

## Internal review notes

- Rebuild with the final v0.13.2 compiler and re-measure size, cold start, RSS and behavior
  before sending; the quoted spike-time binary measurements are shape-dependent. Confirm the
  supported platform matrix before naming platforms.
- Do not send before v0.13.2 artifacts exist. Replace the evidence links with final release
  workflow artifacts when available.
- Verify current upstream release practices again before sending; the receptivity note says buku
  is pip-only with a responsive maintainer, but that evidence is from 2026-12-25.
- Keep the optional-feature limitation prominent. Do not let the binary-size number turn into a
  claim of full feature coverage.
