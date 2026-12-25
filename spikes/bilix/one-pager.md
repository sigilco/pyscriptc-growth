# bilix — behavioral pass

**Verdict**: behavioral pass — `--help` byte-exact vs oracle (the full rich-rendered bilingual help
surface, boxes and padding identical).

**ROI**: 9.4MB binary vs 53MB venv (**5.6x smaller**), cold parity (117ms vs 117ms — rich-click import
work is below the amortization threshold; distribution format is the win).

## Vendor path

Two known patterns, both catalogued:
- PEP 420 namespace subpackages (`bilix/cli`, `bilix/progress`) — closed by fix-namespaces.sh
- rich's dash-named unicode-data modules (`unicode17-0-0`) — the #2522 shape; renamed to underscores
  and the one constructing `.replace(".", "-")` line sedded to match. Lazily-imported extension-ish
  pieces (Crypto, danmakuC, pydantic_core) never load at startup, so the pure-only vendor suffices.
