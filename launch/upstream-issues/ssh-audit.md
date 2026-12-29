# Draft issue for `jtesta/ssh-audit` - owner review required before sending

**Title**: Single-file binary builds of ssh-audit: interest in upstreaming the packaging?

Hi. I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and
ssh-audit was one of the cleanest conversions in the corpus.

ssh-audit already publishes a manually built `ssh-audit.exe` for Windows releases, so binary
distribution appears to be something you already care about. I wanted to ask before preparing a
larger PR.

pyscriptc embeds a stock CPython runtime plus the package sources into one file. The packaged
program still runs on CPython with normal Python semantics. The benefit is that a user can copy
one file to a machine without installing Python or creating a virtual environment.

Measured on ssh-audit, Linux x86-64:

- self-contained single-file binary: 13.8 MB
- pip virtual environment used as the oracle: 15 MB
- `--help` output: byte-exact, including the correct `ssh-audit` usage line
- live `ssh-audit github.com` output: byte-exact against the pip-installed oracle across the
  full report, including the banner, compatibility matrix, algorithm tables, host-key
  fingerprints and warnings

Binary:
<https://github.com/sigilco/pyscriptc-growth/releases/download/showcase-v0.1/ssh-audit-linux-x86_64>

Validation writeup and packaging notes:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/ssh-audit/one-pager.md>

Would you be interested in a PR that builds and attaches single-file binaries for the platforms
validated by pyscriptc's release lane? If not, feel free to close this. ssh-audit was useful to
test because it is self-contained and exercises real network input/output.

## Internal review notes

- Rebuild with the final v0.13.2 compiler and re-measure size, cold start, RSS and behavior
  before sending; the quoted spike-time binary measurements are shape-dependent. Confirm the
  supported platform matrix before naming platforms.
- Lead candidate because ssh-audit already pays manual binary-release cost for Windows.
- Do not send before v0.13.2 artifacts exist; replace the temporary Linux-only artifact with the
  final release workflow evidence when available.
- The 13.8 MB vs 15 MB comparison is intentionally not framed as a size win; the honest user win
  is zero-install distribution.
