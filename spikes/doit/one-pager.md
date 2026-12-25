# doit spike one-pager

- project: pydoit/doit
- closure: doit 0.37.0 alone - zero dependencies
- outcome: behavioral validation - byte-exact, best cold-start ratio yet

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 14MB venv | 3.28MB single file | 4.3x smaller |
| cold start (--version, median) | 147.7ms | 78.0ms | 1.9x faster |
| peak RSS | 23.9MB | 30.3MB | 1.27x worse |

## behavioral validation

- `doit list` byte-exact vs the pip oracle against a real dodo.py project
- `doit build` executes the task graph and writes targets correctly
- `--version` correct apart from the known pyscriptc-data path leak artifact

## why this one matters

doit is the strongest confirmation of the ROI-crossover model: pip cold 147.7ms
(deep import chain - cmdloaders, plugins) sits well above the ~60-80ms crossover,
and the binary is 1.9x faster cold, the best ratio in the program. RSS penalty
holds at the usual 1.27x. the entry is the `doit.__main__:main` console-script
idiom - vendored around #2509 by importing doit.doit_cmd:DoitMain directly.

## fences

no new fences. zero-dep closure compiled clean with no vendor patching.
