# pipenv — behavioral pass, the fourth env-management conversion

**Verdict**: behavioral pass — `pipenv install six` end-to-end in a pipenv-created virtualenv
(rc=0, zero errors, package installed), `pipenv graph` prints the real dependency tree,
`--version` byte-exact. install + lock + graph all correct.

**What this spike forced** — the deepest probe-shape coverage yet:

1. pipenv re-execs the venv python against **extensionless and directory** payload paths
   (`pipenv/utils/dependency_tree` — a package directory run for its `__main__.py`). The frozen
   interpreter emulation only intercepted `.py` paths; widened in the same PR (#2521) with a
   regression test. Directory paths degrade through the vendored `_main_impl` route-around.
2. When the target venv seeds from a REAL python (`pipenv --python 3.12`), the probes run under
   that python, not the island — so payload modules must exist as real files: the **.py-as-data
   gap** in its sharpest form yet. Closed at vendor time with `scripts/mirror-py.sh` (mirrors all
   vtree .py files into the staged tree post-compile, no recompile). The payload-fidelity epic's
   .py-staging item is what retires the step.

**Vendor inventory**: the `_main_impl` copy for dependency_tree, the py-mirror, dist-info,
namespace scan. Nothing project-specific beyond that.

**ROI note**: honest bundle ~31MB (host-mode measurement; proper embed-bundle shape pending
recompile) vs ~50MB venv. pipenv carries a full pip inside, so both sides are heavy; the win is
the single-artifact distribution shape, not size.
