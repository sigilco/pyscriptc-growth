# ngxtop (lebinh/ngxtop)

nginx access-log analyzer: ad-hoc SQL queries over log streams through an in-memory sqlite. closure: docopt, pyparsing, tabulate - all pure.

## verdict: behavioral pass (structured data pipeline)

- log analysis byte-exact vs oracle: 5-record fixture parsed with correct status-class aggregation (3x 2xx, 2x 4xx matching the fixture), sqlite-backed grouping, tabulate rendering.
- usage-error paths byte-exact as well.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 15MB venv | 3.4MB single file | 4.4x smaller |
| cold start | 114.6ms | 89.0ms | 1.29x faster |

## incidents

- vendoring note: the console entry is `ngxtop.ngxtop` (module shadowing the package) not the package `__main__` - read the actual console script, do not guess.
- otherwise clean.
