# httpie spike

Project: httpie/cli (35k stars) - the user-friendly HTTP CLI.
Entry: console script `http = httpie.__main__:main`. Closure: pure-python
with optional-C acceleration (charset-normalizer, multidict ship pure
fallbacks): requests, urllib3, rich, pygments, markdown-it, certifi, idna,
defusedxml, PySocks, requests-toolbelt. 42 MB venv, 216.0 ms cold pip baseline.

## Result (2026-12-24): compiles, runtime-fenced by resource resolution

The vendored closure compiles end-to-end into a 6.8 MB binary, but two
independent runtime fences block execution:

1. **Entry idiom fence** (pyscriptc#2509): discovery refuses
   `__main__.py` as importable, so `httpie.__main__:main` - THE standard
   console-script entry idiom - silently drops out of the payload and the
   binary dies `ModuleNotFoundError`. Worked around by entering through
   `httpie.core` directly; a user compiling a closure they do not control
   has no reason to know.

2. **Packaged-resource fence** (same family as pyscriptc#2508): even with
   the entry rerouted, the binary fails at startup with
   `FileNotFoundError: Can't open orphan path` - the embedded payload
   carries byte-compiled modules but no package DATA files, and httpie's
   closure is data-dependent at its core (certifi IS a certificate data
   file; pygments/rich ship style and unicode data). No HTTPS client can
   ever work without certifi's data. The oracle run on the same tree
   prints 3.2.4 correctly.

Binary measurements for the record (they fail fast, so they measure the
startup path only): cold 126.7 ms vs pip 216.0 ms, RSS 32.3 MB.

## Fence reading

Data-file resolution is now the top recurring runtime fence across the
program: metadata (#2508, pre-commit), entry idiom (#2509, httpie),
package data resources (httpie). All three are the same shape: the
island payload embeds CODE but not the packaging/runtime artifacts real
closures read from the filesystem. This is the clearest ROI signal the
program has produced so far: one payload-fidelity epic closes three
fences across every CLI application in the queue.

Outcome: compile-success-runtime-fenced.


## conversion round (2026-12-25 night): THE REQUESTS ECOSYSTEM IS UNBLOCKED

recompiled with the passthrough shim entry against the post-#2520 compiler. LIVE HTTPS REQUEST WORKS: `http get https://httpbin.org/headers` rc=0 with correct JSON, byte-comparable to the oracle - the only diff is `zstd` in Accept-Encoding, which is oracle version skew (the embedded 3.14 runtime has compression.zstd, the 3.12 oracle doesn't; the binary is strictly more capable). the certifi startup wall is dead. verdict upgraded: runtime-fenced -> BEHAVIORAL PASS. the #2509 entry-idiom fence never even bit because the shim entry bypasses discovery of the package __main__ entirely.
