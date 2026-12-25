# island lane capability matrix

systematic probes of execution dimensions in the island lane, compiled with the
same recipe as the spike closures. each probe byte-compared against a cpython
oracle. status as of 2026-12-25.

| dimension | verdict | evidence |
| --- | --- | --- |
| threading (spawn, join, lock-synced counter) | works byte-exact | probe: 4-thread counter reaches exactly 4000, queue fanout correct |
| sqlite3 (in-memory, ddl, parameterized writes, reads) | works | probe: rows correct; note embedded sqlite version differs from oracle (3.54.1 vs 3.37.2) - version-skew artifact class, functionality correct |
| async runtime (task groups, semaphores, cancellation) | works byte-exact | anyio spike - the full core runtime |
| subprocess driving (git, curl, shell) | works byte-exact | git-machete, httpstat, pypyr, ssh-audit validations |
| exec with injected namespaces and module globals | works byte-exact | probe in the pyp spike |
| argparse/click-family cli surfaces | works byte-exact | ssh-audit, gita, watson and others |
| stateful file formats (json frames, yaml, journals) | works byte-exact | watson, jrnl, doit validations |
| multiprocessing | FENCED - hang | #2515: sys.executable re-exec not intercepted |
| package data resources | FENCED - startup-critical | certifi, dotdrop banner, orphan paths |
| dist-info metadata | FENCED - relocation | #2508: version queries resolve against compile-time tree |
| package __main__ entry idiom | FENCED - compile-side | #2509: vendored around by module rename |
| argv[0] fidelity | FENCED in island plane only | #2512 precisely scoped: island-routed execution seeds argv[0] from the program directory path; native execution correct; argv[1:] intact in both |
| interpreter version identity | divergent by design | embedded 3.14 vs oracle 3.12: warning semantics, sqlite versions, version strings - correct for a self-contained binary, breaks naive byte-oracles |
| binary relocation | FENCED for metadata-reading apps | watson relocated dies with 'No package metadata was found for td-watson' (#2508 systematic confirmation); apps with source-baked versions (doit) survive relocation |

read: the island lane's execution semantics are essentially complete for
single-process python. every hole in the matrix is a payload-fidelity or
process-modeling artifact, not an execution-semantics gap. this is the
strongest evidence for the load-bearing-island thesis in ANALYSIS.md.

refinement 2026-12-25: eval-of-expression confirmed in real-world use (jello byte-exact incl user comprehensions); the exec-of-statement-suites-with-namespace-merging hole is specifically the pyp codegen shape, not dynamic execution generally.
