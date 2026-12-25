# tox spike

Project: tox-dev/tox - the test-environment orchestrator. Entry `tox.run:run`.
Closure pure-python (cachetools, colorama, distlib, filelock, packaging,
platformdirs, pluggy, pyproject-api, python-discovery, tomli_w,
typing_extensions, virtualenv). The batch scan's psutil flag was a
dev-dependency false positive - method note: scans read declared deps,
not the resolved closure. 32 MB venv, 316.0 ms cold pip baseline
(tox startup is heavy: pluggy plugin registration dominates).

## Result (2026-12-24): behavioral validation - and #2511 confirmed as sole compile blocker

First compile attempt would hit pyscriptc#2511 (platformdirs 4.16 in the
closure). Spike methodology: vendor-time workaround patching ONLY the
win32 dead branch of the shim (documented, linux-targeted closure).
Everything else in the closure then compiles clean - confirming #2511
as the SOLE compile blocker for tox-class closures.

The binary (5.6 MB) validates behaviorally: `tox list` against a real
tox.ini is BYTE-EXACT with pip tox (env resolution, ini parsing,
description formatting). Fifth behavioral validation in the program.

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 32 MB | 5.6 MB | 5.7x smaller |
| cold start | 316.0 ms | 201.2 ms | 1.57x faster |

The cold-start win is the largest yet in absolute terms (115 ms) because
tox's pip startup does real pluggy registration work - exactly the shape
native compilation should eventually dominate.

Side observation visually confirming the anchorless-paths finding: the
binary's own version output reads
`4.71.1 from /tmp/spike-tox/pyscriptc-data/vtree/tox/__init__.py` -
the `pyscriptc-data/` prefix is the payload's synthetic path root, with
no filesystem reality. Applications that DISPLAY their own module paths
will leak this to users.

Outcome: island-lane-success-behavioral (with documented #2511 workaround).


## deep validation round 2: real environment creation (2026-12-25)

Follow-up beyond `tox list`: exercised the core workflow - creating a real virtualenv and running commands in it.

oracle (`pip install tox`): full success - virtualenv created offline in 0.45s (virtualenv seeds pip/setuptools from bundled wheels), command output correct, `congratulations :)`.

binary (`tox-bin2`, recompiled with correct passthrough entry): FAILS at environment creation:

    File ".../importlib/resources/_adapters.py", line 139, in open
        raise FileNotFoundError("Can't open orphan path")
      py: FAIL code 2

mechanism, fully traced: virtualenv bundles its seed wheels as package data files inside the package tree (`virtualenv/seed/wheels/embed/pip-26.3.1-py3-none-any.whl`, `setuptools-84.2.1`). Creating any virtualenv requires reading those wheels through importlib.resources. The island payload is anchorless, so resource reads die on the orphan path - even though the wheel files ARE physically present in the vtree and payload.

consequence for the roadmap: this is the resource fence in its most load-bearing shape yet. certifi was a network-client wall; this is the wall for the ENTIRE environment-management tool class - tox, pipx, hatch envs, pre-commit hook envs, poetry, pdm - every tool whose core job is materializing virtualenvs. virtualenv itself is the shared dependency of all of them, and it cannot function at all in the island lane until resource fidelity lands. `tox list` (byte-exact) shows the CLI machinery works; the workflow fails only at the resource read. This is now the single strongest argument for prioritizing the payload-fidelity epic: one fix unblocks the entire class.


## round 3 (2026-12-25 evening, with the resource-reader fix compiled in)

compiled against the devin/2518-resource-reader branch (PR #2520). result: THE VENV CREATION WORKS END-TO-END - seed wheels load through the fixed resource reader, virtualenv machinery completes, the py environment is created, tox runs the command inside it. the remaining failure is a different fence entirely: virtualenv seeds the venv's python from sys.executable, which in the frozen binary is the tox binary itself - so `python -c ...` inside the venv re-executes tox (visible as tox erroring `config file print('envworks') does not exist`, which is tox parsing the venv command's argv as its own). this is the frozen-sys.executable family (#2515 multiprocessing re-exec is the same shape). closing it wants interpreter emulation: the binary re-execing itself in python-interpreter mode, which the embedded CPython runtime makes physically possible. verdict upgrade: resources no longer fence tox at all; env-management tools need the interpreter-emulation feature as their final wall.


## round 4 (2026-12-25, post-#2521 emulation) - CONVERTED: full venv workflow works

`tox run -e py` end-to-end: the compiled binary creates the virtualenv (seeded from itself), the seeded venv python answers `-c` command payloads as an interpreter through the emulation, and the testenv completes: `py: OK / congratulations :)`, output identical to oracle modulo timing. wall-clock for the whole micro workflow: 0.28s binary vs 0.62s oracle. the env-management tool class wall - documented here as the decisive runtime fence - is closed at the runtime layer. caveats: venv python invoked with a script PATH (not -m/-c) still falls through to the application, and in-process exec is not fresh-process semantics. the class-wide conversion claim (pipx/poetry-envs/pdm/hatch) is now testable per-project.
