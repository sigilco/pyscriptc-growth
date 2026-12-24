# metrics

Rolling spike statistics. Files:

- `fence-stats.json` - per-PS-code frequency across all spike attempts: which fences block the most projects. Feeds the compiler roadmap.
- `spike-outcomes.jsonl` - one line per spike: project, date, outcome (compiles|partial|fails), key metrics, artifacts.
- `roi-summary.md` - rolling aggregate: binary-size deltas, cold-start deltas, conversion rate (spikes to merged PRs).
