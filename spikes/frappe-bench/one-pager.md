# frappe-bench (frappe/bench)

Deployment orchestrator for the frappe framework ecosystem: environment creation, app management, service wiring. pure-python closure (scan-verified clean).

## verdict: behavioral pass (CLI surface; core workflow environment-gated)

- `--help` byte-exact including the WARN line ordering.
- `--version` 5.32.0 matching.
- the core workflow (`bench init` and friends) orchestrates system services, node, and network-bootstrapped frappe clones - environment-gated beyond the CLI surface in this harness.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 74MB venv | 6.5MB single file | 11.4x smaller |
| cold start | 139.6ms | 111.0ms | 1.26x faster |

one of the strongest size ratios in the corpus - the deployment-tooling class carries fat closures (jinja scaffolding, gitpython, cron descriptors) that compress well into the payload.

## incidents

- compile clean with the shim, minutes. non-py staging 981/982.
