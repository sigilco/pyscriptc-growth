# linecast (ashuttl/linecast)

Weather/sunlight/moon/tides/planetarium for the terminal. zero-dependency pure closure (stdlib-only astronomy math!).

## verdict: behavioral pass

- `moon` output byte-exact: lunar phase/position rendering - the astronomy calculation pipeline executes correctly in the island lane.
- `--help` byte-exact except the version line: the binary prints "linecast dev" vs oracle "linecast 2.15.2" - #2508 (dist-info metadata absence) manifesting exactly as documented, the version lookup degrades to the fallback.
- weather/network paths untested (live API dynamics), but the deterministic core passes.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 36MB venv | 6.7MB single file | 5.4x smaller |
| cold start | 92.8ms | 69.9ms | 1.33x faster |

## incidents

- #2509 logic-in-main shape: main() defined inside `linecast/__main__.py` - route-around applied (copied as `_main_impl.py` in the vtree, per the playbook pattern). worked first try.
- compile clean with shim.
