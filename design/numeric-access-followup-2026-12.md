# Numeric list-access follow-up measurements

Date: 2026-12-28
Status: exploratory evidence for #2677; not a design decision

## Receipt shape

Measured on the scalar read/write branch (`work/scalar-list-writes`, before the append lane), wasmtime
52.1 on this machine. Each case constructs its inputs, then performs 20 repetitions over a 200 by 200
float matrix-shaped workload. The steady-state medians discard the first cold process run:

| shape | median | multiply-adds/s | reading |
|---|---:|---:|---|
| flat `w[i * n + j] * x[j]` | 0.0094 s | about 85M/s | scalar fast lane plus index arithmetic |
| nested row `row = w[i]; row[j] * x[j]` | 0.0087 s | about 92M/s | row lookup amortized across a row |
| nested column `w[j][i] * x[j]` | 0.0154 s | about 52M/s | object-list lookup paid in the inner loop |

A simpler repeated two-list dot receipt measures about 130M multiply-adds/s under wasmtime and about
395M/s natively on the same branch. These are not directly comparable with the original g2p net-pack
numbers, because the original spike report does not publish the harness or model shapes.

## Consequence

The flat scalar per-access call named in #2677 is no longer the 27-43M/s WASM shape after #2682. The
next measured candidate is nested object-list access in column-major shapes, but it explains only a
roughly 1.7x penalty in this synthetic receipt, not the reported 50-120x net-pack gap. Further numeric
work should use the original net-pack repro before adding speculative lanes. The append lane is still
independently justified where programs reuse buffers: refill-style appends measure about 2.5x faster
native and 3x faster under wasmtime, while first-fill append loops improve less because geometric
growth copies remain runtime work by design.
