# mnamer spike

date: 2026-12-25
verdict: compile-success post-shim; runtime-fenced on resources at startup

## what it is

media file renamer. Originally blocked-on-compiler twice over: PS1001 unannotated dateutil cascade, and silent non-emission (#2513 second instance).

## the shim result

compile SUCCEEDS with the island-entry shim - 5.4MB binary emitted where the full closure previously refused. the untyped-legacy bracket (dateutil's unannotated surface) never gets analyzed.

## runtime fence

startup dies on `FileNotFoundError: Can't open orphan path` - a package-resource read at import time, the now-familiar anchorless-payload artifact. same family as certifi (network clients), virtualenv seed wheels (env management), dotdrop banner. mnamer therefore lands as runtime-fenced rather than behaviorally validated, but the compile-side question is fully answered.

## significance

third independent conversion of a blocked-on-compiler spike by the shim (pipx refusal-class, bandit crash-class-span, mnamer refusal-class-untyped) plus rich-cli (crash-class-typevar). the shim's generality across both failure modes and both bracket halves is now established.


## conversion round (2026-12-25 evening): RUNTIME FENCE CLEARED

recompiled against the devin/2518-resource-reader compiler (PR #2520). the startup resource fence is gone: `--help` byte-exact, and the full rename pipeline works - `--batch --test` against a fixture directory produced byte-exact output vs the oracle including correct episode/movie renames ("Breaking Bad - S01E01 - Pilot.mp4", "The Matrix (1999).mkv"), ANSI colors, exit code 0. verdict upgraded: runtime-fenced -> BEHAVIORAL PASS. direct evidence of the resource-reader fix's conversion power.
