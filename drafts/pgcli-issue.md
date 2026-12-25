# DRAFT — issue for dbcli/pgcli — NOT YET POSTED, second in queue after bilix

**Title**: Single-file binary builds of pgcli — interest for the install-docs problem?

---

Hi — I've been validating a python application packager
([pyscriptc](https://github.com/sigilco/pyscriptc)) against real-world CLIs, and pgcli converted
cleanly. Opening this because your tracker already carries the cost of the current distribution
shape: open issues about per-distro install instructions (openSUSE, Debian) and pip-version
conflicts are exactly what a zero-install single file makes irrelevant.

**What this is, honestly**: the binary embeds a stock CPython runtime plus pgcli's own sources —
same-interpreter packaging, nothing native-compiled. pgcli's python executes exactly as written.
The win is distribution only.

**Measured** (linux x86-64, pip venv oracle):
- single file 18.8MB; `--version` and full `--help` byte-exact vs `pip install pgcli`
- download-validated binary: [showcase release](https://github.com/sigilco/pyscriptc-growth/releases/tag/showcase-v0.1)

One honest caveat specific to pgcli: it uses psycopg in pure-python mode, which ctypes-loads the
host's libpq at runtime — same as a pip install does. The single file removes the python/pip/venv
requirement, NOT the libpq requirement; users still need the postgres client library present.
For most postgres users that's already true, but the pitch should not overclaim.

Validation writeup + exact vendor steps: https://github.com/sigilco/pyscriptc-growth/tree/main/spikes/pgcli —
the only touch your tree needed was a one-line import-idiom rewrite (`from .__init__ import` →
`from . import`, behaviorally identical under CPython; the same line exists in litecli).

**The question**: interested in this as a PR — a release workflow attaching single-file binaries?
Fine if not; no follow-ups beyond this issue either way.

---

## Notes for posting

- dbcli is an org with multiple maintainers and a documented release process — the issue should
  acknowledge their existing release automation rather than implying they lack one.
- consider whether litecli should be a separate issue or a mention; separate, per one-issue-one-
  project discipline, and only after pgcli lands.
- [ ] owner go
