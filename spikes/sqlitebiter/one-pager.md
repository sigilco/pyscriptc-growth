# sqlitebiter (thombashi/sqlitebiter)

**verdict: behavioral pass** (write-path conversion, rows and schema byte-matching) - and the spike that proved two major vendor patterns

## surface
converts csv/json/excel/markdown/sqlite-dumps into sqlite databases. heavy pure closure (41 vendored packages: click/jsonschema/nbformat/pytablereader/simplesqlite stack).

## validation
csv fixture (typed columns: int id, text name, float score) -> sqlite:
- row data **byte-matching** oracle including float coercion (95.5, 87.25)
- schema **byte-matching** including the `_source_info_` provenance table
- type inference correct through dataproperty/typepy

## the two vendor patterns this spike proved
1. **dependency-pin downgrade past a hard extension**: upstream jsonschema >= 4.18 pulls rpds-py (rust, no pure fallback) transitively through nbformat. pinning jsonschema == 4.17.3 (pyrsistent-based, pure) converts the closure clean. playbook entry written.
2. **dist-info vendoring closes #2508 at vendor time**: the failure `No package metadata was found for nbformat` is the documented metadata fence - but copying the site-packages `*.dist-info` directories into the vtree makes importlib.metadata resolve them, because the staged tree carries non-.py files and the payload root sits on sys.path. metadata fences that looked compiler-gated are vendorable TODAY. the version-fallback degradations observed in earlier spikes (linecast 'dev', aws-cli version lookups) should be retested with dist-info vendored.

## fences hit and closed at vendor time
- PEP 420 namespace subpackage discovery gap (`path/compat` - playbook entry)
- jsonschema/rpds extension (pin pattern)
- #2508 metadata absence (dist-info vendoring)
- iterative closure-omission misses (typing_extensions, jupyter_core/traitlets, pyrsistent) - vendoring completeness remains the main time cost

## numbers
compile ~7min per round for the 41-package closure. roi measurements below.
