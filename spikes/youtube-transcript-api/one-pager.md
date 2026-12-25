# youtube-transcript-api spike

Project: jdepoix/youtube-transcript-api - CLI+library for fetching video
transcripts. Closure: requests family, tiny and pure. 19 MB venv,
166.9 ms cold pip baseline.

## Result (2026-12-24): compile-success-runtime-fenced - and the resource fence is root-caused

Compiles end-to-end (3.7 MB binary, 117.4 ms cold). At startup the binary
fails `FileNotFoundError: Can't open orphan path` - the same error httpie
hit. This spike root-causes it: `importlib/resources/_adapters.py:139`
raises when resource traversal hits a path with no filesystem parent
anchor. certifi (in every requests-using closure) locates its cacert.pem
through importlib.resources in current versions; the embedded payload's
modules carry synthetic paths with no filesystem anchor, so the traversal
orphans AT IMPORT TIME - before any user code runs.

Consequence sharpening the roadmap: the data-fidelity fence is not a
runtime-only degradation for network clients - it is a STARTUP-IMPOSSIBLE
wall for the entire requests/httpx ecosystem, because certifi sits at the
bottom of all of them and resolves its data eagerly. Closing the resource
fence (anchored payload paths or an importlib.resources shim) unblocks
the largest single application class in the queue.

Outcome: compile-success-runtime-fenced.


## conversion round (2026-12-25 night): STARTUP FENCE CLEARED

recompiled with the shim entry against the post-#2520 compiler. REAL TRANSCRIPT FETCH over HTTPS byte-exact vs the oracle, rc=0 both. the certifi-at-import wall that made this startup-impossible is gone. verdict upgraded: runtime-fenced -> BEHAVIORAL PASS.
