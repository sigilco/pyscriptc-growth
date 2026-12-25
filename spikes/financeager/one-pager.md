# financeager (pylipp/financeager)

**verdict: behavioral pass** (write-path CRUD byte-exact)

## surface
personal finance tracking cli - pocket-based entry database, rich table rendering. closure: marshmallow/rich/pygments/platformdirs - pure.

## validation
mirrored commands against isolated HOMEs:
- `add -p 2026 groceries -45.50` -> "Added element 1." both sides
- `list -p 2026` -> **byte-exact** rich tables including box-drawing borders, category rollup (Unspecified/Groceries), value formatting

the first spike vendored WITH dist-info directories from the start (the new standard) - zero metadata issues.

## numbers
compile ~4min. roi measurements in jsonl.

## fences hit
none.
