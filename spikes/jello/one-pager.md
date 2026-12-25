# jello spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (eval-driven query execution)

## what it is

jq-like JSON processor where queries are python expressions evaluated at runtime. jc author's sibling tool. Closure: jello + pygments, single dependency.

## measurements

| metric | binary | oracle | ratio |
|---|---|---|---|
| size | 5.2MB single file | 23MB venv | 4.4x smaller |
| cold start | 49.0ms | 45.1ms | parity (slight island overhead, light closure) |

## behavioral validation

byte-exact vs oracle across query shapes:
- `_.users[0].name` -> amy; `_.users[1].age` -> 25
- `[u.name for u in _.users]` - list comprehension inside the eval'd user expression correct
- `len(_.users)` -> 2
- non-raw json output formatting byte-exact

## significance

jello's core mechanism is compiling and evaluating ARBITRARY user python expressions at runtime - the dynamic-code-execution shape. pyp (the similar pipe-tool) was runtime-fenced on codegen-namespace handling; jello's eval path works correctly through the island lane. The difference is mechanistically informative: jello evals expressions (single values), pyp execs statement suites with namespace bookkeeping. The island's eval-of-expression path is solid; the exec-of-statements-with-shared-namespace path is where the fidelity hole sits. This sharpens the exec/exec-semantics row of the capability matrix: expression eval correct, statement-suite exec with namespace merging fenced (pyp evidence).
