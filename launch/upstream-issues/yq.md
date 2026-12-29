# Draft outreach for `kislyuk/yq` - owner review required before sending

**Recommended shape**: comment on the existing upstream issue
[kislyuk/yq#14](https://github.com/kislyuk/yq/issues/14), not a new issue. That issue already asks
for a self-contained binary, so a new issue would duplicate the maintainer's open thread.

**Draft comment**:

I have been checking a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real command-line programs, and yq was
one of the behavioral passes in the corpus. This looked relevant to the self-contained binary
question in this thread.

pyscriptc embeds a stock CPython runtime plus the package sources into one file. The packaged
program still runs on CPython with normal Python semantics; the practical difference is that a
user can copy one file to a machine without installing Python or creating a virtual environment.

Measured on Linux x86-64 against the pip-installed oracle:

- single-file binary: 3.46 MB
- reference virtual environment: 18 MB
- cold start for `--version`: 50.5 ms against 32.2 ms for the pip installation, so the binary is
  honestly slower here
- peak RSS: 24.5 MB against 15.3 MB, also worse
- YAML document echo, `.items[].id` iteration, deep nesting traversal, array indexing, JSON input
  passthrough and `--version` were byte-exact against the pip oracle
- no vendor patching was needed for the validated closure

The size and zero-install cells are the useful ones. The latency and memory cells are losses for
yq because the pip installation already starts close to bare-interpreter cost.

Validation writeup:
<https://github.com/sigilco/pyscriptc-growth/blob/main/spikes/yq/one-pager.md>

If upstream wants this as a release lane, I am happy to prepare a PR that builds single-file
binaries for the platforms validated by pyscriptc's release lane. If not, no problem; yq was
still a useful real-world validation case because it exercises PyYAML, tomlkit, xmltodict and
argcomplete in a small closure.

## Internal review notes

- Rebuild with the final v0.13.2 compiler and re-measure size, cold start, RSS and behavior
  before sending; the quoted spike-time binary measurements are shape-dependent. Confirm the
  supported platform matrix before naming platforms.
- Do not send before v0.13.2 artifacts exist. Replace the evidence link with final release
  workflow artifacts when available.
- Post as a comment on `kislyuk/yq#14`, not as a new issue. A fresh issue would be noisy because
  the exact self-contained-binary request already exists.
- The cold-start and RSS regressions must stay prominent. This is a zero-install distribution
  option, not a performance improvement for yq.
- Revalidate the upstream tracker immediately before sending; the issue scan was refreshed on
  2026-12-28, when #14 was still open and recent releases carried wheels rather than binaries.
