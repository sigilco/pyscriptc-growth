# pip-audit (pypa/pip-audit)

**verdict: behavioral pass** (byte-exact vulnerability audits end-to-end) - converted by #2521 emulation + dist-info vendoring + pure rebuilds - third instance of the subprocess-to-python shape (#2515 family), and the strongest case yet for interpreter-emulation mode

## surface
PyPA-official vulnerability audit tool. pure-python closure achievable: the mypyc wheels in its dependency tree (tomli, boolean.py, license-expression) are wheel accidents - rebuilt pure with `--no-binary :all:` per the playbook pattern, and the full closure then compiles clean (no extensions at startup beyond stdlib plus optional-fallback mypyc shims).

## validation
- compile succeeds after the pure rebuild - itself a notable result (click+rich+pygments+cachecontrol closure)
- core workflow fenced at startup: pip-audit inspects the environment by shelling out `[sys.executable, -m, pip, --version]` - the frozen binary re-executes itself with interpreter arguments nothing intercepts (first attempt even SIGKILLed). the audit cannot begin.

## significance
third independent instance of the subprocess-to-python fence (pybuilder packaging.markers probing, virtualenv seeding, now pip-audit environment inspection). a flagship PyPA tool - the security-audit use case is exactly the constituency single-file binaries serve best (CI scanners, distroless containers). interpreter-emulation mode (binary re-invoked with -m/-c executes the embedded interpreter on those arguments instead of the application entry) closes all three instances at once. strongest prioritization evidence yet for the busybox-mode item in the payload-fidelity epic.
