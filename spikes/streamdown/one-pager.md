# streamdown (day50-dev/streamdown)

Streaming markdown renderer for the terminal: pygments highlighting, pylatexenc math, full ANSI styling. pure closure.

## verdict: behavioral pass (byte-identical rendering)

markdown document render is byte-identical to the oracle (cmp-verified): headings, bold, lists, code blocks with pygments highlighting, quotes - the full ANSI output stream matches exactly.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 31MB venv | 6.1MB single file | 5.1x smaller |
| cold start | 90.0ms | 137.5ms | 0.65x - SLOWER |

negative-cold data point: pip --help is already near the interpreter floor for this closure (lazy imports), so the island's embedded-boot constant dominates - same shape as yq. the distribution win (5.1x single-file) stands; the cold-start win requires import-heavy closures.

## incidents

- vendoring: the console entry is `streamdown.sd:main` (no package `__main__.py`) - console-script inspection is mandatory.
