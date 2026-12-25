# agent-reach (Panniantong/Agent-Reach)

CLI giving AI agents web access through installable channels. Pure-python closure: agent_reach + feedparser + sgmllib, 973 vendored files.

## verdict: behavioral pass (byte-exact x3)

`--help`, `list`, `doctor`, `skill` all byte-identical to the pip oracle including exit codes. Compiled with the island-entry shim against the devin/2518-resource-reader compiler.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 14MB venv | 5.8MB single file | 2.4x smaller |
| cold start | 56.9ms | 51.3ms | 1.11x faster |
| RSS | 20.0MB | 24.8MB | 1.24x cost |

pip-agent-reach is already light (small closure, thin import graph), so the cold win is modest - consistent with the import-work model: binaries win in proportion to the oracle's import-time work.

## fences and incidents

- compile: clean with the shim, a few minutes.
- staging: #2519 instance four - compile reported success with 50/973 files staged; manual top-up required before validation. this stall rate (4 instances across ~12 shim compiles) makes #2519 the most frequently hit correctness hazard in the loop.
- runtime: no resource fences hit in the tested commands. the `install` channel workflow downloads channel implementations at runtime (network), untested here.
