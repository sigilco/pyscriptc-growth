# json_repair spike

date: 2026-12-25
verdict: island-lane success - behavioral validation (pure-logic library, stdin-pipe shape)

## what it is

Library that repairs broken JSON (LLM-output cleanup use case). Zero dependencies, pure string-processing logic. Spike shape: user app reading stdin, repairing, printing - the unix-filter consumption shape.

## measurements

| metric | binary | oracle | ratio |
|---|---|---|---|
| size | 3.2MB single file | 14MB venv | 4.4x smaller |
| cold start | 38.3ms | 48.1ms | 1.26x faster |

## behavioral validation

byte-exact stdout vs oracle across four broken-json shapes:
- `{broken: "json", trailing: [1,2,3,]}` -> correct repair both
- `{"a":1` (truncated) -> correct close both
- `[1,2` (truncated array) -> correct close both
- `key=value` (unrepairable) -> empty output both (edge-case agreement, not just happy path)

## significance

Second library-consumption-shape validation after python-fire. The string-parsing logic is pure-python computation with heavy branching - exactly the workload native compilation should eventually accelerate. Cold win 1.26x on a tiny closure is above the parity expectation, consistent with import-work savings. Nothing dynamic or unusual here; the interest is that this is precisely the LLM-tooling filter shape proliferating in 2025-2026 python.
