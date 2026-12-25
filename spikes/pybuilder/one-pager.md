# pybuilder (pybuilder/pybuilder)

**verdict: runtime-fenced** - new shape in the frozen-sys.executable family (#2515)

## surface
pure-python build framework, zero runtime dependencies, self-contained. compiles clean (7.6MB).

## validation
- --help **byte-exact** with oracle (modulo the known argv[0] artifact)
- --help passes; core build execution **fails at startup** in the binary

## the fence - a new #2515 shape
pybuilder computes the packaging marker environment by shelling out to a python subprocess:

```
sys.executable -c 'import platform, sys, os, sysconfig
sys.path.insert(0, sys.argv[1])
from packaging.markers import default_environment ...'
```

the binary's failure: `ModuleNotFoundError: No module named 'packaging.markers'` in the subprocess. two mechanisms compound: (1) the subprocess python is resolved from the frozen binary context and cannot see the payload's module layout the way the embedded interpreter does; (2) even if the right interpreter ran, the vendored packaging tree inside the payload is not a filesystem importable path for an external interpreter. distinct from the multiprocessing re-exec shape (#2515): this is explicit subprocess-to-python environment probing, and it is startup-central for pyb (fires before any task).

## roi evidence lost
a working pybuilder binary would have been a strong distribution story (7.6MB vs 44MB venv). unrealized.

## implications
any tool that shells out to `python -c` for environment introspection is fenced the same way. census candidate: virtualenv/pipx/poetry use similar probing - the env-management class shares this shape on top of the resource fences already documented.
