# doitlive spike

date: 2026-12-25
verdict: island-lane success post-shim - conversion table complete

## what it is

terminal-session playback tool. originally blocked-on-compiler: typevar hard-abort (#2514 second instance, the coro.aiter.typevar.fields shape).

## the shim result

compiles post-shim; `doitlive --version` byte-exact 5.2.1 vs oracle. interactive playback itself is tty-gated (shallow validation), but the conversion is the point: with this spike every validation-phase compile failure in the corpus has converted, and poetry's lowering-phase crash (#2517) stands as the sole compile-side gate class with queue evidence.
