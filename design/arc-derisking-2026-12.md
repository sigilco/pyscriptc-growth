# ARC derisking comparison - december 2026

status: analysis for owner review, not a design change. written after checking
the sidechain allocator work that became pyscriptc PR #2557. the question was
how to consolidate the existing ARC implementation, make debugging and
observability easier, harden the attack surface, and learn from other runtimes.

sources read: pyscriptc `docs/superpowers/plans/arc-port-design.md`, PR #2557,
Nim memory-management and destructor docs 2.4.4, PEP 703, the CPython
free-threading HOWTO, Swift's ARC documentation, LLVM Scudo documentation, and
the glibc safe-linking writeups. links are at the bottom.

## where pyscriptc is now

the accepted ARC design already chose the right center of gravity: reference
counting with an owner-thread fast path, deterministic destruction, immortality
for constants, and a custom small-object allocator whose free-list reuse is why
ARC can beat leak-tolerant allocation on allocation-heavy programs. the design
measured atomic reference counting everywhere as dead: about 28x the non-atomic
RC traffic on the dense-copy shape.

the implementation is still staged. strings and object shells have rc-first
backing; generalized object ownership, biased reference counting, destructor
ordering and cycle collection are not done. threading currently escalates
conservatively: after the first thread starts, later retain/release pairs use
atomic read-modify-write operations. that is a correctness bridge, not the final
performance design.

PR #2557 is the sidechain hardening slice. it safe-links the small-object free
lists, pins saturated counts into dynamic immortality instead of letting a carry
reach layout bits, adds positive corruption controls to the Valgrind lane, and
adds `PS_HEAP_CENSUS=1` as an exit-time live-object census by layout. it merged
in the first owner-approved backlog wave on 2026-12-29.

## what comparable runtimes do

| runtime | ownership center | cycles | thread-cost answer | observability lesson |
| --- | --- | --- | --- | --- |
| Nim ARC/ORC | non-atomic RC plus destructors and move semantics | ORC collects cycles by trial deletion; ARC leaks them | ordinary ARC/ORC avoids atomics by moving isolated subgraphs; atomicArc/YRC are explicit thread-safe modes | `--expandArc` shows the RC operations the compiler emitted for a function or module |
| Swift ARC | strong ownership plus explicit weak/unowned references | no cycle collector; cycles are the programmer's contract | runtime RC, with language-level ownership rules doing most of the work | weak-reference lifetime bugs are easier to prevent by API shape than by retrospective debugging |
| free-threaded CPython | biased reference counting, plus immortalization and limited deferred RC | cyclic GC still exists | owner-thread non-atomic local count, other-thread atomic shared count; queued destruction can defer death | immutable/hot objects should avoid RC traffic entirely where semantics permit |
| pyscriptc target | biased RC by design, deterministic CPython-order destruction | stage 4, not implemented | same owner/shared split as CPython; current global escalation is temporary | the compiler needs the equivalent of Nim's `--expandArc`, plus the runtime census from #2557 |

the strongest agreement across Nim and CPython is that atomic-everywhere RC is
not a serious baseline for a performance-sensitive compiled runtime. Nim avoids
atomics in ordinary ARC/ORC and makes the atomic modes explicit. CPython pays
for three fields and extra machinery specifically to keep the owner fast path
non-atomic. pyscriptc's own measurement points the same way. the conservative
thread escalation in `ps_rc.h` is acceptable as a stage bridge only because it
is simple and correct; it should not survive the generalized stage as the final
threading design.

## cycle honesty

Nim gives the cleanest warning: `--mm:arc` leaks cycles, while `--mm:orc` pays
for a collector because real programs produce cycles, especially async-shaped
ones. Swift chooses the opposite contract: no collector, explicit weak/unowned
edges. neither answer is available to pyscriptc as a Python compiler. Python
programs can create reference cycles without opting into a special annotation,
and CPython collects them. pyscriptc therefore cannot treat "ARC" as complete
until stage 4 exists. before then, cycle behavior must stay a numbered
divergence or an honest leak, never a silent claim of parity.

the useful Nim lesson is separation, not the specific trial-deletion algorithm.
acyclic ownership should stay cheap and deterministic; the cycle mechanism
should be an additive collector over traced layouts, not a reason to make every
reference count operation heavier. Nim also exposes an `acyclic` annotation so
types known acyclic do not pay collector registration overhead. pyscriptc's
layout-id machinery should carry the same fact statically where the type system
proves it, while class-shaped recursion stays in the traced inventory.

## allocator hardening: what is table stakes now

glibc's safe-linking and LLVM Scudo establish the modern floor for a custom
allocator:

- free-list pointers must not be raw exploitable pointers. #2557 implements
  the glibc-style pointer-mangling version of this.
- double-free and corrupted-link detection should abort deterministically.
  #2557 implements the owning-push head check and alignment refusal, with
  positive controls.
- use-after-free detection needs either allocator metadata, quarantine,
  guard pages, or sanitizer cooperation. safe-linking alone does not provide
  it. #2557's Valgrind annotations are the right first move because they make
  the pool visible to memcheck without paying quarantine cost in production.
- observability is part of hardening. Scudo and mimalloc both treat allocator
  statistics as an operational surface, not a debugging afterthought. the heap
  census belongs in the same category.

the remaining gap is that Windows and WASI use fallback allocation paths, so
the hardening story is not uniform across targets. that is acceptable if it is
explicit; it is not acceptable if documentation implies one security posture
across every artifact.

a related consolidation fact from the wasm performance lane: `ps_own` and
`ps_disown` maintain a root-set hash table only so LeakSanitizer can see
intentionally live objects. the table does not retain, release or participate
in teardown. that makes it observability scaffolding rather than an ownership
mechanism, and it should stay out of the trusted ARC design. skipping it on
wasm, as PR #2705 does, does not weaken memory safety there; the security
boundary remains correct ownership plus allocator corruption checks.

## observability consolidation

Nim's `--expandArc` is the missing compiler-side lesson. pyscriptc already has
MIR ownership rows and verifier work in flight; the mature version should let a
user or agent answer three questions without reading generated LLVM:

1. which objects does this function own, borrow or transfer?
2. where did the compiler insert retain/release operations?
3. which operations were elided, and under which proof?

the runtime-side answer is #2557's census. it is useful now because it is small:
layout id, live count and bytes at process exit, behind an environment variable.
the next useful step is not allocation-site tracking by default. that cost and
privacy surface are too large. a better step is a debug-only mode that records
the emitting module or source span for the census layouts, still opt-in.

## recommended consolidation order

1. treat #2557 as landed baseline. the next hardening work should build on its
   safe-linking, saturation and census controls rather than reopening them.
2. replace conservative thread escalation with the measured biased-RC layout
   before generalized object ownership widens. this is the highest correctness
   and performance risk because the current bridge makes RC traffic globally
   atomic after the first thread starts.
3. finish one machine-checked ownership table before adding more special cases.
   the runtime-ABI row work in the existing stacks is the right direction:
   ownership facts should be data the verifier checks, not comments at call
   sites.
4. only then generalize destructor ordering. `__del__` retirement depends on
   exact teardown order and resurrection behavior, not merely on reaching zero.
5. implement cycle tracing as stage 4 with layout descriptors. do not borrow
   Nim's exact collector blindly; copy the separation and evaluate the
   algorithm against CPython behavior probes. The open #2387 spike is not a
   merge candidate after the zig runtime-core consolidation: its release hooks
   patch the retired C implementations, it still traces only list/dict shells
   rather than the now-counted class instances, and review found its
   scan-black restoration pushing children onto the outer scan worklist, so
   nested live structure would not restore correctly. Treat the branch as
   algorithmic reference material only.
6. add a debug quarantine or no-immediate-reuse mode only after correctness
   stabilizes. it is a useful UAF detector, but it changes reuse locality and
   can hide the performance behavior the allocator exists to create.

## attack-surface verdict

#2557 is aligned with the current state of the art, but the largest ARC risk is
not free-list exploitation. it is ownership miscounting across compiler-generated
operations, especially under exceptions, shared threads and container teardown.
a forged free-list link is a real exploit primitive and the patch correctly
closes it, yet most likely production failures will come from a missing retain,
a double release or a wrong transfer rule. the priority therefore stays
ownership verification and biased RC, not more allocator features.

the right security posture is narrow and loud: few custom memory-safety
mechanisms, deterministic aborts on invariant violation, positive corruption
controls in CI, sanitizer annotations, and explicit per-target limits. a silent
fallback or a partially true hardening claim is worse than no claim.

## open questions for the owner

- is dynamic immortality on count saturation acceptable as a leak-safe defense,
  or should saturation abort instead? #2557 chooses leak-safe pinning; the
  tradeoff is that a genuine count bug can become invisible memory growth.
- should the heap census be process-exit only, or should `pyscriptc logs` gain
  a snapshot command for long-running programs?
- do Windows and WASM artifacts need an explicit security-posture matrix in
  user docs before v0.14, or is the current target support documentation
  enough?
- which cycle-collection algorithm preserves CPython-observable behavior without
  making acyclic ownership heavier: a CPython-like collector, Nim-style trial
  deletion, or a hybrid keyed by layout acyclicity?

## references

- pyscriptc ARC design: `docs/superpowers/plans/arc-port-design.md`
- pyscriptc PR #2557: https://github.com/sigilco/pyscriptc/pull/2557
- Nim memory management: https://nim-lang.org/docs/mm.html
- Nim destructors and move semantics: https://nim-lang.org/docs/destructors.html
- PEP 703: https://peps.python.org/pep-0703/
- CPython free-threading HOWTO: https://docs.python.org/3/howto/free-threading-python.html
- Swift ARC: https://docs.swift.org/latest/documentation/the-swift-programming-language/automaticreferencecounting/
- LLVM Scudo: https://llvm.org/docs/ScudoHardenedAllocator.html
- safe-linking background: https://research.checkpoint.com/2020/safe-linking-eliminating-a-20-year-old-malloc-exploit-primitive/
