**Title**: Single-file linux/macOS binaries of jc — measurements inside, interest in a packaging PR?

Hi — I've been validating a Python application packager,
[pyscriptc](https://github.com/sigilco/pyscriptc), against real-world CLIs, and jc was one of
the clean conversions in the corpus.

**What this is, honestly**: the tool embeds a stock CPython runtime plus jc's own sources and
its pure-python closure (pygments, ruamel.yaml, xmltodict) into a single-file binary. It is
same-interpreter packaging — the parsing logic executes on CPython semantics exactly as written,
nothing is native-compiled. The pitch is distribution, not speed: no python install or venv
needed on the target machine. Relevant here because jc is exactly the kind of tool admins want
on machines where python isn't installed — you already ship rpm and darwin tarballs per release,
and one binary per platform could simplify that packaging labor.

**Measured** (linux x86-64, jc 1.27.0, pip venv oracle):

- binary size: 19.7MB single file, zero-install, vs a 32MB pip venv that also requires python
  on the target. (The honest shape of the size win for pure-python closures: moderate, driven
  by what the venv carries — the real win is no-python-needed.)
- cold start: parity with the pip-installed invocation (~40ms — jc starts fast already,
  there is nothing to win back).
- behavioral validation: `/etc/passwd` through `--passwd` **byte-exact** structured JSON vs the
  oracle; `--ls` output correct; `--version` correct under `env -i` (no HOME, no environment —
  the systemd-unit shape).
- no per-launch tempdir extraction: after first run the payload reads in place, unlike
  PyInstaller onefile which re-unpacks every launch (measured in our head-to-head: 37-84 files
  created under `/tmp` per launch for PyInstaller, zero here).

Binary + validation writeup: https://github.com/sigilco/pyscriptc-growth/releases/tag/showcase-v0.1
— the exact vendor steps are in the writeup; the only touch needed was a conventional
`__main__.py` entry shim, no source changes.

If a linux/macOS binary distribution is interesting for jc, I'm happy to open a packaging PR
that wires the build into your release workflow (a one-line GitHub Action compiles it in CI).
If not, no worries — the validation data point was valuable to us either way, and thank you
for maintaining a tool that made an excellent test subject.

---

*draft for owner review — wave 1, second send after ssh-audit lands. Receptivity evidence:
jc ships rpm + darwin tarballs manually per release, so binary distribution is already the
maintainer's accepted shape; the pitch is labor reduction, not a new distribution concept.*
