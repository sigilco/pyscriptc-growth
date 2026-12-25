# git-machete spike one-pager

- project: VirtusLab/git-machete
- closure: git-machete 3.46.1 alone - zero dependencies
- outcome: behavioral validation - byte-exact

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 15MB venv | 3.45MB single file | 4.3x smaller |
| cold start (--version, median) | 90.2ms | 66.7ms | 1.35x faster |

## behavioral validation

- `git machete discover --yes` byte-exact against a real multi-branch repository
- `git machete status` byte-exact - the binary correctly walks reflogs, rev-parses,
  and renders the branch dependency tree
- `--version` correct

this is the heaviest subprocess-driving validation in the program: machete shells
out to git dozens of times per invocation and parses the output into its branch
model. all of it works in the island lane.

## fences

no new fences. entry is `git_machete.bin:main` - a real module path, no #2509
workaround needed. zero-dep closure compiled clean.
