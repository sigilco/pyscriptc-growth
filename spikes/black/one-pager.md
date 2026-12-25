# black spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (the canonical formatter; dual-mode extension degradation confirmed)

## what it is

the python ecosystem's canonical code formatter. ships mypyc-compiled accelerator extensions in its wheels with pure-python sources alongside - the dual-mode shape. vendored pure .py only.

## measurements

| metric | binary | oracle (mypyc-accelerated!) | ratio |
|---|---|---|---|
| size | 4.2MB single file | 25MB venv | 6x smaller |
| cold start (--check) | 117.7ms | 125.2ms | 1.06x faster |

notable: the oracle runs mypyc-COMPILED black (its --version reports `compiled: yes`); the binary runs pure-python black in the island (`compiled: no`) and still wins cold - the accelerator's .so loading is itself startup cost. per-file throughput on large files would presumably favor mypyc; that is not what cold-start measures. the island's pure-python black formatting speed being competitive at all is itself the computation-fidelity story.

## behavioral validation

- formatting a deliberately messy file: byte-exact vs oracle output
- version correct modulo the compiled-flag difference and the vtree argv artifact

## significance

black is the heaviest pure computation validated so far: full python grammar parsing (blib2to3) plus reformatting logic, byte-identical output. alongside bandit (AST analysis) the evidence is now strong that compiler-adjacent static-analysis and transformation workloads - the heaviest pure-python computation class in the CLI world - execute correctly through the island lane. also the second dual-mode confirmation after isort: optional accelerators degrade gracefully, and here the degradation costs nothing measurable at the cold-start axis.
