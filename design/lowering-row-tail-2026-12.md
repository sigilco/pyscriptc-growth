# Lowering-row migration tail, 2026-12-28

Evidence point: after the `re.compile` slice in pyscriptc PR #2703, the unrowed stdlib call-table
inventory is 17 members. The easy fixed, fill, optional-hit, container, scalar-pair and constructor
shapes have been migrated. The remainder is not a mechanical continuation of the same wave.

## Remaining inventory

```text
datetime.datetime.fromtimestamp
datetime.datetime.now
json.dump
json.dumps
json.load
json.loads
logging.basicConfig
math.dist
math.sumprod
os.getenv
re.findall
re.subn
struct.pack
struct.unpack
sys.stderr.reconfigure
sys.stdout.reconfigure
time.strftime
```

## Shape assessment

| group | members | assessment |
|---|---|---|
| type-directed or format-sensitive | `json.dump`, `json.dumps`, `json.load`, `json.loads`, `struct.pack`, `struct.unpack` | not ordinary call rows; the lowering depends on static type models, annotations or parsed format strings |
| regex result-shape special cases | `re.findall`, `re.subn` | `findall` depends on static group count and `subn` carries substitution-plus-count shape; neither is a plain fill or scalar-pair row |
| two-member repeated pairs | `datetime.datetime.now` plus `datetime.datetime.fromtimestamp`; `math.dist` plus `math.sumprod`; `sys.stdout.reconfigure` plus `sys.stderr.reconfigure` | real repetition, but only two instances each, below the migration rule's demonstrated-three threshold |
| unique shapes | `logging.basicConfig`, `os.getenv`, `time.strftime` | keyword policy, dual arity or call-valued default behavior is specific to the member |

## Recommendation

Do not invent one-off row templates for this tail. That would recreate the handwritten lowering in
TOML syntax without reducing semantic surface.

The practical decision for the owner is narrow:

1. accept these 17 as the handwritten irreducible tail and declare the mechanical migration wave
   complete once the current row stack lands; or
2. explicitly relax the demonstrated-three rule for the three clean pairs. If relaxed, the safest
   next slices are the two `reconfigure` rows and the two optional-timezone datetime rows. The
   numeric list-pair rows need more care because integer and floating element kinds select both the
   return type and the runtime symbol.

The json and struct families should not be forced into the row schema. They need a separate design
about how much type/format interpretation belongs in data rows versus compiler code.
