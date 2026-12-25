# ddgr (jarun/ddgr)

DuckDuckGo search CLI - single-file module, zero dependencies, HTTPS+html parsing in stdlib.

## verdict: behavioral pass (live network workflow)

- `--help` byte-exact modulo argparse line-wrap harness artifacts and argv[0].
- LIVE SEARCH: `--np -x python` returned correct ranked results with URLs and abstracts over verified HTTPS - output matches the oracle modulo result-ranking dynamics. the full pipeline (HTTPS request, html entity parsing, result extraction, text formatting) executes in the island lane.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 14MB venv | 3.2MB single file | 4.4x smaller |
| cold start | 77.8ms | 71.0ms | 1.10x faster |

## incidents

- clean compile with the shim, minutes. zero incidents - the smoothest spike in the corpus (single-file zero-dep shape).
