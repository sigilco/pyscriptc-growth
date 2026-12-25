# repren (jlevy/repren)

**verdict: behavioral pass** (byte-exact write-path transformation)

## surface
multi-pattern regex/literal renaming across file trees. zero dependencies, single module plus package data.

## validation
fixture: python source with `parse_data` in def/class-method positions. `repren --literal --from parse_data --to process_data .`:

- rewritten file content **byte-exact** with pip oracle (both positions renamed correctly)
- stdout report **byte-exact**
- rc 0 both

## numbers
- 3.0MB binary vs 14MB venv (4.6x smaller)
- cold: 73ms vs 108ms pip (1.48x faster) - a zero-dependency tool beating the pip start meaningfully; repren's import closure is small but the interpreter boot + pip wrapper overhead dominate
- compile time ~100s

## fences hit
none. clean compile with the standard shim, no vendor patching, no staging gaps. the zero-dependency shape remains the smoothest lane.

## notes
repren ships package data (agent skills, markdown renderer) that reads via importlib.resources-style access in some paths; the tested rename path does not touch it.
