# Draft issue for `dbcli/litecli` - owner review required before sending

**Title**: Single-file binary builds of litecli: interest in upstreaming the packaging?

Hi. I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and litecli
was one of the behavioral passes in the corpus.

litecli is usually installed through pip or pipx today, so a user needs Python before installing
the tool. pyscriptc embeds a stock CPython runtime plus the package sources into one file. The
packaged program still runs on CPython with normal Python semantics; the user-visible difference
is that the file can be copied to a machine without installing Python first.

Measured on Linux x86-64:

- single-file binary: 4.3 MB
- reference virtual environment: 15 MB
- `--version`: byte-exact against the pip-installed oracle
- real sqlite query execution: byte-exact tabular output and exit code for a `SELECT` against a
  real database file

Validation writeup:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/litecli/one-pager.md>

Would you be interested in a PR that builds and attaches single-file binaries for the platforms
validated by pyscriptc's release lane? If not, feel free to close this. litecli was useful to test
because it exercises real terminal formatting, sqlite behavior and application state.

## Internal review notes

- Rebuild with the final v0.13.2 compiler and re-measure size, cold start, RSS and behavior
  before sending; the quoted spike-time binary measurements are shape-dependent. Confirm the
  supported platform matrix before naming platforms.
- Do not send before v0.13.2 artifacts exist. Replace the evidence links with final release
  workflow artifacts when available.
- The original spike needed a one-line vendor rewrite for the dbcli-family
  `from .__init__ import __version__` idiom. Before sending, revalidate against v0.13.2 and say
  plainly whether the final build is patched or unpatched.
- dbcli is pipx-oriented, so frame this as an additional zero-Python install path, not a
  replacement for pipx.
