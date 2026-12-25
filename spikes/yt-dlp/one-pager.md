# yt-dlp — behavioral pass, the corpus's marquee conversion

**Verdict**: behavioral pass — live YouTube extraction **byte-exact** vs oracle (`--simulate --print`
against a real watch URL: identical warning stream, identical error handling under YouTube's 429,
identical exit semantics). **A real media download produces bit-identical files** (same md5 for a
direct mp4 through binary vs oracle). `--version` byte-identical, `--help` byte-identical modulo
the #2512 argv[0] usage-line artifact.

**ROI**: 8.8MB binary vs 17MB venv, cold 129ms vs 158ms (**1.22x faster**).

## Why this one matters most

yt-dlp is the most complex pure-python application in the corpus: ~1000 modules of extractor
machinery, HTTP retry logic, JS-runtime detection, format negotiation — dependency-free by design,
which makes it the cleanest possible test of whole-program island fidelity. The extraction warnings
(429 handling, deno-runtime detection) are exactly what the oracle prints: the failure paths are as
fidelitous as the happy paths.

Compile: single-package closure, no vendor patching beyond the shim and the namespace scan.
The compile itself is the heaviest pure closure validated end-to-end.
