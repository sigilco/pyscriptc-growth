# git-delete-merged-branches (hartwork/git-delete-merged-branches)

git hygiene CLI: interactive multiselect (prompt_toolkit checkbox) over merged-branch detection. tiny pure closure (colorama, prompt_toolkit, wcwidth).

## verdict: behavioral pass (consistency level)

- interactive startup byte-exact: the prompt_toolkit checkbox-list surface renders identical output including control sequences, rc matching.
- argument-validation error paths byte-exact ("need for configuration and argument --dry-run are not compatible").
- actual deletion untested: the selection mechanism is keyboard-interactive beyond the harness's piping capability.

## #2509 encounter and route-around

the console entry is `git_delete_merged_branches.__main__:main` - the universal idiom. the compiler discovery EXCLUDES package `__main__.py` files, so the first compile produced a binary dying on ModuleNotFoundError. route-around: import the identical re-exported `._cli:main` directly. this is the mechanical vendor-time answer to #2509 until it lands: read the package __main__.py, import whatever it imports.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 17MB venv (est) | 4.7MB single file | ~3.6x smaller |
| cold start | 148.9ms | 142.1ms | 1.05x faster |
