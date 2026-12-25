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
