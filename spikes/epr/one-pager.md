# epr spike one-pager

- project: wustho/epr
- closure: epr-reader 2.4.15 single module - zero dependencies
- outcome: shallow behavioral pass (help surface) + version-skew artifact census

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | ~10MB venv | 3.17MB single file | ~3x smaller |
| cold start (--help, median) | 42.9ms | 44.1ms | parity |

## what happened

`epr --help` content matches the oracle exactly, but the binary prepends two
SyntaxWarnings the oracle does not emit: invalid escape sequences in epr's source
fire as SyntaxWarning under the island's embedded python 3.14, while the pip
oracle's python 3.12 treats them silently. `<string>:873` in the warning shows
the island executes modules from string sources.

methodological census note: the island lane carries its own interpreter version
(3.14), so byte-exactness against a pip oracle on a DIFFERENT minor version
breaks wherever warning semantics, deprecation timing, or stdlib behavior drifted
between versions. this is correct behavior for a self-contained binary - but
oracle selection for behavioral validation should version-match the island's
embedded python where possible, or diffing must tolerate version-skew noise.
full curses reading flow not validated (interactive).

## fences

no new fences. artifact class: island interpreter version skew.
