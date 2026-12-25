# httpstat spike one-pager

- project: reorx/httpstat
- closure: httpstat 2.0.0 single module - zero dependencies
- outcome: behavioral validation - byte-exact modulo inherent randomness

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 13MB venv | ~3.2MB single file | ~4x smaller |
| cold start (--help, median) | 38.3ms | 43.0ms | parity |

## behavioral validation

live HTTP timing visualization against a local server: byte-exact after
normalizing only timing values and the per-run random tempfile name (inherent
randomness, not divergence). the binary shells out to curl with the timing
template, parses the measurements, and renders the waterfall correctly - the
full subprocess-driving pipeline works in the island lane.

## fences

no new fences. single-module zero-dep closure compiles clean.
