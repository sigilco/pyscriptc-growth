# rich-cli spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (the typed-modern bracket OPENS via the shim)

## what it is

textualize's rich-powered CLI viewer. Was blocked-on-compiler: the compile hard-aborted on PS0001 typevar leaks reaching IR validation (#2514) - the typed-modern half of the bracket.

## the shim result

the island-entry shim bypassed the typevar crash entirely: the analysis that leaks typevars never runs when the entry island-routes. 7.7MB binary emitted; `rich --version` prints 1.8.0 byte-matching the oracle.

## significance

this closes the loop on the bracket thesis. both halves were routing artifacts of the entry-plane fork:
- untyped-legacy (PS1001): bypassed - pipx, bandit evidence
- typed-modern (PS0001 typevar): bypassed - this spike

the compile-plane gates documented earlier today are not walls. with the shim, the funnel inverts: every pure-python closure in the queue is a compile candidate, and the binding constraints become the runtime payload fences (resources, metadata, argv) - exactly the payload-fidelity epic. the epic's priority position is now even stronger: it is the ONLY thing standing between the current compiler and a working-island binary for most of the pure-python CLI world.


## deep validation (same day)

beyond --version: `rich file.py -o out.html` produces BYTE-EXACT html export vs oracle - pygments' full regex-driven syntax highlighting machinery rendering correctly through the island lane. pygments is incidentally one of the three historical span-synthesis crash sites (#2516) - the shim conversion plus byte-exact rendering closes the loop on that closure completely.
