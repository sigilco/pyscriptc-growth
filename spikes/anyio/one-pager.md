# anyio spike (dependency-promotion entry)

Project: agronholm/anyio - entered the queue as the promoted dependency
gating hatch and the async ecosystem (pyscriptc#2505 crash, fixed in
pyscriptc#2507). Library-no-entry-point class: spiked as a behavioral
probe program exercising the core runtime rather than as an application.

## Probe

Program shapes: task groups with completion ordering, `anyio.sleep`,
`Semaphore`, `move_on_after` cancellation scopes. Vendored closure:
anyio + idna + typing_extensions (pure python, tiny).

## Result (2026-12-24): byte-correct execution

The compiled binary reproduces the CPython oracle byte-for-byte:

```
order: ['fast', 'slow']
sem: 2
move_on: completed
done
```

Task groups order correctly, semaphores construct, cancellation scopes
behave. The async ecosystem's core runtime works through the island
lane - the embedded CPython executes it, which is exactly what the
island is for. Before pyscriptc#2507 none of this was even measurable
(the compiler crashed on the import).

| metric | pip | pyscriptc | delta |
| --- | --- | --- | --- |
| install size | 16 MB venv | 3.6 MB binary | 4.4x smaller |
| cold start (incl. async work) | 228.8 ms | 202.0 ms | 1.13x faster |
| RSS peak | 22.3 MB | 30.6 MB | 1.37x worse |

## Fence reading

Execution correctness is NOT the binding constraint for anyio - the
island lane handles it. The constraint for the NATIVE lane is the fence
inventory measured in the hatch spike: PS2002 closed-table breadth
(anyio transits a dozen+ unmigrated stdlib modules) plus the PS0001
typevar hard error in async iterator signatures. Until those close,
every async application islands regardless of how correct the compile is.

ROI note: island-lane binaries for async applications are 4-11x smaller
and modestly faster cold than the pip shape, at some RSS cost. Whether
that trade is worth it depends on deployment shape (containers care
about size; cold-start-sensitive CLIs care about the 13-35% latency).
