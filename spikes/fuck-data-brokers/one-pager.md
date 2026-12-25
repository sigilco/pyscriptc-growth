# fuck-data-brokers (gary23w/f-ck_data_brokers)

Zero-dependency CLI automating data-broker opt-outs. Ships JSON registry data files inside the package, read `__file__`-relative. Big subcommand surface (30+ commands).

## verdict: behavioral pass (byte-exact, stateful network workflow)

- `brokers` with isolated HOME dirs: byte-exact, exit codes matching. exercises the full registry workflow: network download of the remote broker list, JSON parsing, home-state management (state.json/state.lock), packaged data reads.
- `letters` byte-exact rc=1 (error path identical).
- `--help` differs only in argparse line-wrap (terminal-width artifact of the harness, not behavioral).

test-design lesson recorded: the tool keeps state in ~/.fuck_data_brokers, so naive pip-vs-bin comparison without isolated HOMEs confounds run order - the first run populates state the second observes. isolated-home comparison is mandatory for stateful tools.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 16MB venv | 3.6MB single file | 4.4x smaller |
| cold start | 90.8ms | 81.9ms | 1.11x faster |

## fences and incidents

- compile: clean with the island-entry shim.
- staging: #2519 instance eight - 6/79 files staged on completion report. the stall rate is now clearly the dominant hazard of the loop.
- data reads are `__file__`-relative (works pre-fix); nothing in this project exercises the importlib.resources path the reader fix closed.
