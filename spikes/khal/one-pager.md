# khal (pimutils/khal)

Standards-based terminal calendar: vdir storage, icalendar parsing, timezone handling, configobj config files. Closure: click, configobj, dateutil, icalendar, pytz, tzdata, tzlocal, urwid, xdg - all pure python.

## verdict: behavioral pass (byte-exact, stateful)

- `--help` byte-exact modulo argv[0] (#2512 artifact).
- `list` against a real vdir calendar with a hand-written .ics: byte-exact, exit codes matching.
- write path: `new` command behavior identical between binary and oracle (same prompts, same rc); post-write `list` output byte-exact.
- icalendar timezone resolution (Europe/Madrid), config-file parsing, vdir filesystem walking all correct in the island lane.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 44MB venv | 7.4MB single file | 5.9x smaller |
| cold start | 349.1ms | 231.2ms | 1.51x faster |
| RSS | not measured | - | - |

the cold win is large and exactly on-model: tzdata + dateutil + icalendar are heavy import-time work (349ms oracle), the island's frozen-imports machinery eliminates it.

## fences and incidents

- compile: clean with the island-entry shim, minutes.
- staging: #2519 instance five - compile reported success with 1474/2751 files staged. five instances in ~13 shim compiles: the stall is the most frequent correctness hazard in the loop.
- argv[0]: usage lines print the vtree program-directory name (#2512, cosmetic here since khal is not multicall).
- interactive mode (urwid ikhal) untested - curses full-screen shape outside the harness.
