# sqlite-utils — behavioral pass (byte-exact)

**Verdict**: behavioral pass — rows and schema output byte-exact vs oracle over a real
insert+query+schema workflow. 3.9MB binary vs 14MB venv (3.6x smaller), cold parity 1.00x.

## Why it matters

The marquee pure-python CLI of the neighbor wave: sqlite-utils drives stdlib sqlite3 through
click + pluggy's plugin registration + tabulate rendering — the exact import-work shape the
island lane handles natively. Closure: click, click-default-group, dateutil, pluggy,
sqlite-fts4, tabulate, tzdata — 8 packages, zero hard extensions, no vendor patching needed
beyond the standard tokenize shim. Compile clean.
