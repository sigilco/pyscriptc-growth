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

Real-audit network behavior not validated (no sshd on the measurement
box); the socket/probing paths are the same embedded-CPython execution
the other spikes validate.

Outcome: island-lane-success (startup+help behavioral, argv[0] artifact noted).
