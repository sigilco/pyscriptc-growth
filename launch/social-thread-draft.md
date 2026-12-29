# X / Bluesky / Mastodon launch thread draft

Owner note: write in first person singular if posting from the founder account. Attach the 15-second compile-and-run clip to the first post. Do not post the thread without the release and comparison links.

1/
Python onefile binaries often unpack themselves into a fresh temp dir on every launch.

pyscriptc packages the same CPython runtime and your program into one file, extracts once into a persistent cache, and reuses it on later launches.

Measured warm starts vs PyInstaller onefile: 1.6x-3.2x faster across hello-cli, sqlite-utils and yt-dlp.

[clip]

2/
The measurement shape was deliberately boring:

same Linux x86-64 machine
same hour
PyInstaller 6.22.3 defaults
median of 20 warm `--help` runs
strace counting files created under `/tmp`

PyInstaller created 37-84 temp files per launch in these builds. pyscriptc created zero.

3/
The losses are in the table too:

PyInstaller was smaller in all three cells, faster on two of the three first cold launches, and lower on peak RSS.

pyscriptc's claim is narrower: repeat-launch packaging cost is lower because there is no fresh `/tmp/_MEI...` extraction every time.

Full table + raw JSON: https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md

4/
Behavior mattered more than startup numbers.

The public corpus currently has 97 distinct projects assessed and 77 behavioral-validation verdicts, where the tested surface is compared against CPython.

yt-dlp, sqlite-utils, ssh-audit, fastapi and the SDK closures are in the evidence set, with failures catalogued beside the passes.

https://github.com/sigilco/pyscriptc-growth

5/
Two lanes, kept separate:

island: embedded CPython for real application coverage today
native: typed-subset compilation, roadmap upside

`pip install pyscriptc`

Limitations and numbered divergences: https://github.com/sigilco/pyscriptc/blob/master/docs/reference/divergences.md
