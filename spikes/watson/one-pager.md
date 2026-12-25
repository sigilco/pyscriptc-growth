# watson spike one-pager

- project: jmaupetit/Watson (td-watson)
- closure: watson 3.0.2 + click, arrow, requests family, certifi, dateutil - pure python
- outcome: behavioral validation - byte-exact stateful workflow

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 23MB venv | 4.26MB single file | 5.4x smaller |
| cold start (--version, median) | 96.5ms | 78.9ms | 1.22x faster |
| peak RSS | not measured | not measured | - |

## behavioral validation

the strongest stateful validation in the program so far:

- `watson start proj +tag` / `stop` / `log` full workflow - frames written with
  correct ids, durations, tags
- log output byte-exact vs the pip oracle on the same state directory
- `--version` correct

## certifi nuance confirmed

certifi rides in the closure yet the binary starts and runs clean - the resource
fence fires on the resolution path (sync/requests use), not at import. consistent
with the import-centrality rule: the fence is path-specific. watson core (local
time tracking) never touches it; `watson sync` would.

## fences

no new fences. console-script idiom vendored around #2509.
