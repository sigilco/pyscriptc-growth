# ggshield spike

date: 2026-12-25
verdict: compile-success post-shim; runtime-fenced on resources at startup; the compile-time contrast data point

## what it is

GitGuardian's secrets-scanning CLI. 123 vendored units - the largest typed-modern closure attempted (httpx/anyio/cryptography-cffi present but lazy, sigstore, click). offline-testable surface exists (local scanning) but the startup fence fires first.

## the compile-time contrast (the real finding)

- without shim: compile ran 2+ hours and never finished - pyrefly type inference dominated CPU throughout; killed as pathological
- with the island-entry shim: compile completes in minutes; 17.4MB binary emitted

this is the starkest measurement of what the deep closure-wide analysis costs on typed-modern code, and the strongest practical argument for the --island-entry surface beyond correctness: even when the deep analysis eventually succeeds, nobody can afford it. the shim is not just a correctness workaround - it is the difference between a viable and a non-viable compile for the typed-modern ecosystem.

## runtime fence

startup dies on the orphan-path resource read (certifi-family; ggshield is network-first). consistent with the refined fence model: importlib.resources anchoring is the epic's first artifact class.


## conversion attempt (2026-12-25 night): NOT convertible - extension-central

recompiled with the shim entry against the post-#2520 compiler. startup dies on `ModuleNotFoundError: No module named '_cffi_backend'` - cffi/cryptography are in the closure and import-central at startup. the resource fence this project was filed under was real but downstream: the binding constraint is the extension payload (#2510), which no resource fix can lift. verdict corrected: extension-fenced, not resource-fenced. note for the census: ggshield is the pygit2/cffi shape - scanning tools that shell to git plumbing avoid this, scanning tools binding crypto/git libraries hit it.
