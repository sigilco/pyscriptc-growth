# pgcli — behavioral pass (cli-surface depth)

**Verdict**: behavioral pass — `--version` and full `--help` byte-exact vs oracle. Deep connection
testing unavailable (no postgres server on the box); cli-surface precedent per s4cmd/socialscan.

**ROI**: 7.8MB binary vs 39MB venv (**5x smaller**).

**Why this spike matters** — two firsts:
- psycopg3 pure-python mode validated as a compile-compatible shape: pure python source, ctypes-loads
  host libpq at runtime (vendor pattern 8 — redistribution caveat documented, not a fence).
- second instance of the #2524 `from .__init__ import` artifact, same one-line vendor fix. The idiom
  is a dbcli-family convention — worth upstreaming the finder fix since the family shares it.

**Vendor touches**: setproctitle omitted (try/except-guarded in pgcli, degrades gracefully),
wcwidth C-accel dropped (pure fallback automatic), the #2524 sed. Nothing else.
