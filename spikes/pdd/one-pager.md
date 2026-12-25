# pdd (jarun/pdd)

**verdict: behavioral pass** (real date/time math byte-exact)

## surface
tiny date/time difference calculator. single module + dateutil + tzdata.

## validation
- `-d 2024 jan 15 2024 mar 20` -> `0y 2m 5d / 65d` byte-exact
- `-t 10:30:00 14:45:30` -> `04:15:30 / 15330s` byte-exact
- usage/error paths byte-exact
- dateutil fuzzy parsing correct in the island lane - the same dateutil that brackets mnamer's native compile rides the island without issue

## numbers
- 3.3MB binary vs small venv
- compile ~90s clean

## fences hit
none (shim standard). dateutil+tzdata data files load via the fixed resource layer.
