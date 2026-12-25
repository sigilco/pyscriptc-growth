# ssh-audit spike

Project: jtesta/ssh-audit - SSH server configuration auditing. ZERO
dependencies (self-contained single package) - the purest compile shape
in the program. 15 MB venv, 62.7 ms cold pip baseline.

## Result (2026-12-24): works, with the argv[0] artifact surfaced

Compiles end-to-end (3.3 MB binary). `--help` output is line-for-line
identical to the oracle for all 89 lines of content - EXCEPT the program
name: the binary prints `usage: vtree` where the oracle prints
`usage: ssh-audit`. argparse derives prog from sys.argv[0], and the
embedded island seeds argv[0] from the program-directory name rather
than the invoked binary's name. New minor artifact class: every
argparse CLI's help/usage output cosmetically diverges; worse, any
application that dispatches on argv[0] (multicall binaries - busybox,
git-style) would misbehave semantically.

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 15 MB | 3.3 MB | 4.5x smaller |
| cold start | 62.7 ms | 60.1 ms | parity |

## Round 2: live network audit BYTE-EXACT

`ssh-audit github.com` against the live server: the binary opens real
TCP sockets, performs the SSH handshake analysis, and produces output
byte-identical to the pip oracle across all 70 lines (banner,
compatibility matrix, kex/cipher/MAC algorithm tables, host-key
fingerprints, security warnings). Deepest behavioral validation in the
program: real network I/O through the island lane, not just local
computation. The socket layer of the embedded CPython is fully
functional for client-side probing shapes.

Outcome: island-lane-success-behavioral (live network audit byte-exact;
argv[0] artifact noted).

## Round 3 (2026-12-25 evening): proper distribution shape

the 3.3MB figure above is the legacy host-mode shape (requires host libpython).
the proper distribution shape - `--embed-python bundle --onefile --strip-runtime`,
zero host dependency - measures **13.8MB** for this zero-dependency closure:
near-parity with the 15MB pip venv, the win being zero-install distribution,
not size. `--help` byte-exact with the correct usage line (the vendor shim
assigns sys.argv[0] explicitly, closing the #2512 artifact at vendor level),
and the live github.com audit byte-exact again in this shape. showcase artifact
on release showcase-v0.1.
