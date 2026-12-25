# shyaml (0k/shyaml)

**verdict: behavioral pass** (all query shapes byte-matching)

## surface
yaml querying for shell scripts. single module plus pyyaml; the closure carries _yaml (libyaml C extension) but shyaml uses the pure loader - the extension is payload-inert, another presence-not-centrality data point.

## validation
fixture yaml with scalars, nested maps, lists. byte-matching oracle across: get-value scalar, nested keys, integer coercion, list output, keys listing. 6/6 query shapes.

## numbers
- 3.2MB binary vs 17MB venv (5.3x smaller)
- compile ~90s, zero vendor patching, zero staging gaps (no package data)

## fences hit
none. cleanest compile since ssh-audit.
