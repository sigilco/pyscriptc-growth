# yq spike one-pager

- project: kislyuk/yq
- closure: yq 4.4.5 + argcomplete, PyYAML, tomlkit, xmltodict (all pure python; PyYAML's C accelerator optional)
- outcome: behavioral validation - byte-exact

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 18MB venv | 3.46MB single file | 5.2x smaller |
| cold start (--version, median) | 32.2ms | 50.5ms | 1.57x SLOWER |
| peak RSS | 15.3MB | 24.5MB | 1.6x worse |

## behavioral validation

byte-exact vs the pip oracle on: full yaml document echo, `.items[].id` iteration,
deep nesting traversal, array indexing, json input passthrough. `--version` correct
(yq 4.4.5 / jq-1.6).

## the negative-ROI boundary - first regression data point

yq is the first spike where the island lane is a net cold-start/RSS regression.
Read: pip-yq's cold start is already near the bare-interpreter floor (32ms - small
closure, few imports), so the embedded-CPython boot inside the island lane costs
more than the import work it saves. The size win (5.2x) holds regardless.

Implication for the ROI model: the island lane's cold-start win scales with the
closure's import-time work. tox (heavy pluggy registration) won 115ms absolute;
yq (trivial imports) loses 18ms. Crossover sits somewhere around 60-80ms of pip
cold start. RSS is consistently ~1.3-1.6x worse across all spikes - the embedded
interpreter is never free.

This strengthens the case for the native lane rather than weakening the island
lane: native compilation is what removes the embedded-interpreter constant. The
island lane is the distribution-format win today; the native lane is the latency
win tomorrow.

## fences

no new fences. the closure compiled clean with zero vendor patching - no
platformdirs in the tree (no #2511), no certifi (no resource fence).
