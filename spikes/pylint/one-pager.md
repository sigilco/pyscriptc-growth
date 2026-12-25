# pylint spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (astroid deep static analysis; surfaced the staging-stall bug #2519)

## what it is

the canonical python linter - astroid-based deep inference, the heaviest static-analysis machinery in the ecosystem (type inference, dataflow, plugin checkers).

## measurements

| metric | binary | oracle | ratio |
|---|---|---|---|
| size | 5.5MB single file | 30MB venv | 5.5x smaller |
| cold start | 102.2ms | 134.6ms | 1.32x faster |

## behavioral validation

byte-exact full output vs oracle on a lint sample: convention warnings, unused imports, and the scoring line (`Your code has been rated at 3.33/10 ...`) all identical. pylint's analysis is the deepest inference workload validated - astroid builds its own AST transforms and inference graph, all executing correctly in the island lane.

## the tooling bug it surfaced

the compile reported completion (binary emitted, final log line) while the pyscriptc-data staging copy was still in progress - and the copy then STALLED permanently (checkers/ created but empty, 2 of 19 pylint entries copied). the binary produced a silently-broken artifact until the staging was completed by hand. filed as #2519 - same hazard family as #2513: the compile's success signal does not mean the distribution unit is complete. spike-playbook implication: verify staging completeness (compare file counts vs vtree) before trusting any behavioral measurement.
