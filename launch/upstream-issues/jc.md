# Draft issue for `kellyjonbrazil/jc` - owner review required before sending

**Title**: Single-file binary builds of jc: interest in upstreaming the packaging?

Hi. I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and jc was
one of the behavioral passes in the corpus.

jc already publishes platform packages, so binary distribution is not new upstream. I wanted to
ask whether a one-file-per-platform build would be useful before preparing a larger PR.

pyscriptc embeds a stock CPython runtime plus the package sources and locked dependency wheels
into one file. The packaged program still runs on CPython with normal Python semantics. The user
can copy one file to a machine without installing Python or creating a virtual environment.

Measured on Linux x86-64:

- single-file binary: 7.0 MB
- reference virtual environment: 32 MB
- `/etc/passwd`-shape input through `jc --passwd`: correct structured JSON
- `jc --ls` output matched the oracle modulo directory-state noise
- `jc --version`: correct
- cold start: 42.4 ms against 39.8 ms for the pip installation, roughly the same

The honest benefit here is packaging, not latency: pip-installed jc already starts close to bare
interpreter speed.

Validation writeup:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/jc/one-pager.md>

Would you be interested in a PR that builds and attaches single-file binaries for the platforms
validated by pyscriptc's release lane? If not, feel free to close this. jc was useful to test
because it is a real parser-heavy CLI with pygments, ruamel.yaml and xmltodict in its dependency
closure.

## Internal review notes

- Rebuild with the final v0.13.2 compiler and re-measure size, cold start, RSS and behavior
  before sending; the quoted spike-time binary measurements are shape-dependent. Confirm the
  supported platform matrix before naming platforms.
- Do not send before v0.13.2 artifacts exist. Replace the evidence links with final release
  workflow artifacts when available.
- jc already ships rpm and Darwin tarballs manually, so frame this as reducing packaging labor,
  not as introducing binary distribution.
- Keep the cold-start parity sentence. Do not turn this into a performance pitch.
