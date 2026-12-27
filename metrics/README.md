# metrics

Rolling spike statistics. Files:

- `fence-stats.json` - per-PS-code frequency across all spike attempts: which fences block the most projects. Feeds the compiler roadmap.
- `spike-outcomes.jsonl` - one line per spike event: project, date or timestamp, outcome/verdict, available metrics and artifacts. The schema evolved across the two spike waves; read missing fields as unmeasured, not zero.
