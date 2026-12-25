# pypyr spike one-pager

- project: pypyr/pypyr
- closure: pypyr 5.9.1 + ruamel.yaml, dateutil, tzdata - pure python
- outcome: behavioral validation - byte-exact

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | ~20MB venv | 3.80MB single file | ~5x smaller |
| cold start (--version, median) | 81.1ms | 75.9ms | 1.07x faster |

## behavioral validation

yaml pipeline execution byte-exact: step resolution, context interpolation,
shell command steps all correct. the version string visibly reports the embedded
interpreter - 'pypyr 5.9.1 python 3.14.10' in the binary vs 3.12.16 in the pip
oracle - the version-skew artifact in its most user-visible form (correct
behavior for a self-contained binary, divergent from a version-mismatched oracle).

dateutil in the closure did NOT gate the compile: the usage cascade never pulled
its unannotated machinery toward native analysis, so the PS1001 refusal class
did not fire. contrast mnamer where it did - the bracket gates are usage-dependent,
not presence-dependent, same rule as extensions.

## fences

no new fences.
