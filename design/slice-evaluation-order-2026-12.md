# Slice evaluation order finding, 2026-12-28

Status: owner-review note, not a filed pyscriptc issue.

While validating the slice-comparison fast path, a side-effecting probe exposed an existing slice-lowering divergence that predates PR #2707.
The same output order appears on master without #2707, so the fast path did not introduce it.

## Repro

```python
def mark(n: int) -> int:
    print("mark", n)
    return n


def slice_text() -> str:
    print("text")
    return "abcdef"


def slice_needle() -> str:
    print("needle")
    return "bcd"


if slice_text()[mark(1):mark(4)] == slice_needle():
    print("hit")
```

CPython 3.14 prints `text`, `mark 1`, `mark 4`, `needle`, then `hit`.
pyscriptc master prints `mark 1`, `mark 4`, `text`, `needle`, then `hit`.

## Root cause

`lower/_expr.py::_slice` lowers the object expression first, but non-trivial bounds are pinned into prelude assignments before the resulting slice call.
The object call remains inside the slice-call argument list, so the pinned bound assignments execute before the object call even though their source order is later.

A correct fix likely pins the object value into a temporary before the first pinned bound whenever any bound or step needs a prelude assignment.
That must preserve ownership exactly once, cover str, bytes, list and bytearray slices, and keep constant/name-only slices byte-identical so ordinary typed-IR corpus entries do not move.

## Scope decision

PR #2707 intentionally does not fix this pre-existing divergence.
It preserves the compiler's current slice-call argument order rather than claiming CPython evaluation-order repair.
This note exists so the correctness bug is not lost or silently attributed to the performance PR.
