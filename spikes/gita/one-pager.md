# gita spike one-pager

- project: nosarthur/gita
- closure: gita 0.16.8.2 + argcomplete, packaging - pure python
- outcome: behavioral validation - byte-exact

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 15MB venv | 3.47MB single file | 4.3x smaller |
| cold start (--version, median) | 102.5ms | 134.7ms | 1.31x SLOWER |
| peak RSS | not measured | not measured | - |

## behavioral validation

- `gita ll` byte-exact against two real git repos - the binary correctly drives
  git subprocesses and formats repo state
- argparse error surface correct (invalid subcommand messaging intact)
- `--version` correct

## the crossover-model violation - second negative-ROI data point

pip cold 102.5ms is above the ~60-80ms crossover estimated from yq/tox/doit, yet
the binary is 1.31x SLOWER cold. the model needs refinement: pip-gita's cold time
is interpreter boot plus light import work - argparse-heavy but import-light
closures may sit in a band where pip cold is dominated by boot rather than imports,
leaving nothing for the island lane to save. better predictor candidate: import-time
work specifically (module count x init cost), not wall-clock cold start. tox/doit's
wins come from deep import chains; gita imports little beyond argparse+pyyaml-less
core. collecting more points before restating the model.

## fences

no new fences. console-script idiom vendored around #2509 (gita.__main__ copied
to main_mod.py).
