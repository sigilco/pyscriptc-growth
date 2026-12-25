# gtts spike

date: 2026-12-25
verdict: compile-success post-shim (span-synthesis bypassed); runtime-fenced on resources at startup

## what it is

Google Text-to-Speech CLI. Originally blocked-on-compiler: the compile hard-crashed on the cross-module span-synthesis bug (#2516) - the spike that yielded the minimal two-package repro posted on the issue.

## the shim result

compiles cleanly with the island-entry shim: the crashing cross-module analysis never runs. fifth conversion of a blocked-on-compiler spike, second crash-class conversion after bandit.

## runtime fence

startup dies with FileNotFoundError: Can't open orphan path - an import-time resource read, the importlib.resources family. gTTS is additionally a network client (the TTS API), so even post-resource-fidelity its deep validation needs network. the compile-side question is answered; behavioral validation is doubly gated.


## conversion round (2026-12-25 evening): RUNTIME FENCE CLEARED

recompiled against the devin/2518-resource-reader compiler (PR #2520). end-to-end speech generation: the binary's MP3 output is BYTE-IDENTICAL to the oracle (19008 bytes, network tokenization + Google TTS API + stream writing all correct). `--help` byte-exact modulo argv[0] (#2512). verdict upgraded: runtime-fenced -> BEHAVIORAL PASS.
