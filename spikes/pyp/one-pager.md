# pyp spike one-pager

- project: hauntsaninja/pyp
- closure: pyp 1.3.0 single module - zero dependencies
- outcome: runtime-fenced (dynamic-codegen namespace) - partial

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | ~10MB venv | 3.16MB single file | ~3x smaller |
| cold start (--version, median) | 37.7ms | 39.6ms | parity |

## what happens

the binary compiles clean and starts, but any actual pipeline expression fails
with `NameError: name 'PypError' is not defined`. pyp generates python source at
runtime from the user's pipeline expression and execs it in a crafted namespace
that includes internal names like PypError; in the island lane that namespace
construction does not carry the names.

control probe: baseline exec works fine in the island lane - both injected
namespaces (`exec(code, {"MyError": E})`) and module-globals resolution produce
byte-identical results vs the oracle. so this is not an island exec deficiency;
it is something specific about how pyp assembles its exec context (module-type
or frame-introspection trickery, unconfirmed). a minimal repro would need
isolation of pyp's exact namespace-construction shape.

## fences

new candidate shape: dynamic-codegen namespace resolution - applications that
generate and exec python source with crafted namespaces may diverge in the
island lane even though baseline exec is correct. not filed upstream: no minimal
repro yet.
