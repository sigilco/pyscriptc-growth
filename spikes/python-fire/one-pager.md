# python-fire spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (the introspection stress test)

## what it is

Google's library for generating CLIs from python objects via pure runtime introspection. Spike shape: a user application built on the framework (Calculator class with add/multiply) - the first spike of the library-consumption shape rather than a packaged application. Closure: fire + termcolor only.

## measurements

| metric | binary | oracle (venv python) | ratio |
|---|---|---|---|
| size | 3.3MB single file | 14MB venv | 4.2x smaller |
| cold start | 82.9ms | 84.7ms | parity (light closure) |

## behavioral validation

- `fire-bin multiply 4 5` -> 20 correct; `fire-bin add 10 20` -> 30 correct
- fire's dispatch is PURE dynamic machinery: inspect-based signature discovery, runtime method resolution, dynamic argument binding. All of it executes correctly through the island lane.
- `--help` renders correctly except the program name shows `vtree` - the #2512 island argv[0] artifact in the wild, consistent with the precise scoping.

## why it matters

fire is the extreme case of dynamic python: nothing is statically resolvable, everything goes through inspect and getattr chains at runtime. If the island handles fire's dispatch byte-correctly, the residual concern about dynamic-machinery fidelity in the island lane is essentially closed - the remaining fences are payload artifacts, never execution semantics. This spike is the strongest single evidence point for the load-bearing-island thesis after the capability matrix probes.

## the adoption-shape significance

This is also the first validation of the shape pyscriptc adoption actually takes in practice: user code + a framework, compiled together. The user code (myapp.py) compiled without a single annotation or modification - fire's own machinery island-routes, the user's class rides along, and the dynamic dispatch resolves at runtime exactly as CPython does.
