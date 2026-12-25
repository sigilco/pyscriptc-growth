# tqdm spike one-pager

- project: tqdm/tqdm
- closure: tqdm 4.70.2 alone - zero dependencies, the purest closure in the program
- outcome: runtime-fenced (multiprocessing re-exec) - filed pyscriptc#2515

## numbers

| metric | pip | pyscriptc binary | ratio |
| --- | --- | --- | --- |
| size | 14MB venv | 3.24MB single file | 4.3x smaller |
| cold start (--help, median) | 67.3ms | not measured (fence dominates) | - |

## what works

`--help` byte-exact vs the pip oracle. `--version` correct. compile clean, zero
vendor patching, no typevar abort (tqdm's typing is old-style).

## the fence - multiprocessing re-exec, pyscriptc#2515

any stdin-pipe workload hangs. ps shows the cause: the binary re-executes itself
as `tqdm-bin -c 'from multiprocessing.resource_tracker import main;main(3)'` -
multiprocessing re-execs sys.executable, which IS the compiled binary, and the
binary does not intercept `-c`, so the child runs the normal entry and waits on
stdin forever. tqdm/std.py imports multiprocessing in core paths, so every real
use hits it.

this is the frozen-binary freeze-support problem pyinstaller/cxfreeze solve by
intercepting the re-exec argv shape. blast radius is large: multiprocessing
underlies concurrent.futures.ProcessPoolExecutor and most parallel machinery -
any closure that spawns workers or imports a library that initializes resource
tracking is runtime-fenced in the island lane until this closes.

## fences

new: multiprocessing-reexec (#2515) - runtime, island-wide.
