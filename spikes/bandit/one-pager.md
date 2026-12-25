# bandit spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (static-analysis workload; the span-synthesis crash bypassed by the island-entry shim)

## what it is

PyCQA's security linter - AST analysis of python source for security anti-patterns. Was blocked-on-compiler: the compile hard-crashed on the span-synthesis bug (#2516, pygments.lexer / cross-module spanless nodes).

## the shim result

the island-entry shim (tokenize forcing, see spike-playbook) flipped the compile: the crashing cross-module analysis never runs when the entry island-routes. 6.2MB binary emitted. This is the first confirmation that the shim bypasses not just refusal-class fences but the CRASH-class compiler bugs - because both live in the analysis the island lane skips.

## measurements

| metric | binary | oracle | ratio |
|---|---|---|---|
| size | 6.2MB single file | 32MB venv | 5.2x smaller |
| cold start | 104.2ms | 137.5ms | 1.32x faster |

## behavioral validation

scanning a vulnerability-carrying test file: byte-exact output vs oracle modulo the run timestamp - B404/B403 blacklist detections, B602 shell=True detection, severity and confidence values identical. bandit is a static-analysis workload: it parses python source into ASTs and runs detection plugins over them. Correct results here mean the island lane handles real analysis computation, not just CLI plumbing - the strongest computation-fidelity evidence after the anyio async core.

## significance

with pipx and bandit both converted by the shim, every crash/refusal-class blocked spike in the corpus is a re-spike candidate, and the census model itself updates: the compile-plane gates documented in ANALYSIS.md are not walls but routing artifacts of the entry-plane fork. the remaining true compile-plane walls are those that fire even in island mode - and none have been observed yet.
