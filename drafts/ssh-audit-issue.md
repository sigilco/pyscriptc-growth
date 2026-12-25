**Title**: Single-file Linux/macOS binaries of ssh-audit — measurements inside, interest in a packaging PR?

Hi — I've been validating a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real-world CLIs, and ssh-audit was one
of the cleanest conversions in the corpus (zero-dependency closures are the ideal case).

**What this is, honestly**: the tool embeds a stock CPython runtime plus ssh-audit's own sources
into a single-file binary. It is same-interpreter packaging — the audit logic executes on CPython
semantics exactly as written, nothing is native-compiled. The pitch is distribution, not speed:
no python install or venv needed on the target machine. Relevant here because security tooling
often lands on machines where python isn't installed or shouldn't be touched — and because
[#114](https://github.com/jtesta/ssh-audit/issues/114) asked for exactly this shape
(pre-compiled Linux binaries with SHA256 checksums) back when only the Windows exe existed.

**Measured** (linux x86-64, ssh-audit 3.9.0, pip venv oracle):

- binary size: 14.5MB single file, zero-install, vs a 15MB pip venv that also requires a python
  install on the target machine. the honest size story for a zero-dependency closure is
  near-parity, not a win - the win is no-python-needed distribution
- cold start: parity with the pip-installed invocation (both ~60ms)
- behavioral validation: a **live network audit against github.com byte-exact** vs the oracle —
  real TCP sockets, full SSH handshake analysis, 70/70 output lines identical, warnings and all.
  `--help` output line-for-line identical.
- no per-launch tempdir extraction: the payload reads in place after first run, unlike
  PyInstaller onefile which re-unpacks every launch (measured in our head-to-head: 37-84 files
  created under `/tmp` per launch for PyInstaller, zero here).

Binary + validation writeup: https://github.com/sigilco/pyscriptc-growth/releases/tag/showcase-v0.1 — the exact vendor steps are in the writeup;
the only touch needed was a conventional `__main__.py` entry shim, no source changes.

**The question**: would you want this as a PR — e.g. a release workflow lane that attaches
single-file Linux/macOS binaries next to the Windows exe? Happy to prepare it (the GitHub Action
is a one-line `uses:`), and equally happy to close this if it's not a fit — either way, thanks for
ssh-audit; the zero-dependency discipline made it a pleasure to validate against.
