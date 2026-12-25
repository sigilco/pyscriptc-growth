# pipx spike

date: 2026-12-25
verdict: island-lane success - behavioral validation, after the entry-plane breakthrough

## the breakthrough this spike produced

pipx was the program's first blocked-on-compiler entry: the compile deterministically produced outcome=fences with no binary and no error, filed as #2513. The deep-dive on 2026-12-25 uncovered the actual mechanism, confirmed in compiler source and then exploited:

1. the compile's fork-in-the-road is the ENTRY module's plane assignment, not the closure's content
2. when the entry island-routes (topLevel=island), the entire closure rides along with no deep cross-module analysis - notes=0, binary emitted
3. when the entry is native-eligible (topLevel=native), the compiler deep-analyzes the dependency cascade, and any hard fence in any pulled module refuses the whole compile - no matter that every single noted fence was island-routable (awscli: all 3404 notes plane=island, still refused)

the workaround, purely vendor-time, no compiler change: force the entry to island-route by using a construct outside the lowered subset. Proven shim:

```python
import io
import tokenize

from pipx.main import cli

_tokens = len(list(tokenize.generate_tokens(io.StringIO("x=1").readline)))
if _tokens < 0:
    raise SystemExit(1)

cli()
```

result: pipx-bin5, 4.9MB binary emitted where four prior compiles refused. topLevel=island, notes=0.

## behavioral validation

- `--version` prints 1.22.0, byte-matching oracle
- `list` / `list --json` byte-matching oracle output structure
- `install --help` correct modulo the known vtree argv[0] artifact (#2512)
- real `pipx install` workflows remain resource-fenced at the virtualenv seed-wheel wall (the tox finding) - expected, not re-tested

## why this is the biggest growth-loop finding yet

the bracket - the program's central blocker model - is not a hard wall. awscli (48 PS1001s), mnamer (dateutil PS1001s), bandit (span-synthesis crash) and plausibly the typevar-crash closures (rich-cli, doitlive) may all compile with this shim, because the crash/refusal analyses never run when the entry island-routes. every blocked-on-compiler spike in the corpus is now a re-spike candidate. the shim is trivial, mechanical, and belongs in the spike playbook as a standard stage.

it also answers the program-defining plane-boundary question empirically in the affirmative: island-routed modules CAN be kept out of native analysis entirely - they already are, whenever the entry island-routes. the compiler simply never offers the user control over that fork today. a first-class `--island-entry` compile flag (or closure-level routing control) is the minimal compiler surface that captures this value without vendor shims.

## measurements

| metric | binary | oracle | ratio |
|---|---|---|---|
| size | 4.9MB single file | ~35MB venv | ~7x smaller |

cold-start not yet measured; the win shape matches the other island binaries.
