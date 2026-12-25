# apio (FPGAwars/apio)

FPGA toolchain manager: click CLI orchestrating scons, toolchain downloads, board programming. closure: SCons, requests, rich, prompt_toolkit, jsonschema+rpds (peripheral), certifi central.

## verdict: behavioral pass (CLI surface; hardware paths environment-gated)

- `--help` byte-exact.
- `drivers list` byte-exact including the rc=2 error path.
- `boards` hangs identically in binary and oracle (remote-config network fetch without cache) - consistent behavior, weak test value.
- rpds-py/jsonschema do NOT load on the tested paths (probe-verified) - the extension presence is peripheral, matching the import-centrality rule.
- the core FPGA workflows (scons builds, usb programming) require external toolchains and hardware - environment-gated beyond the CLI surface.

## ROI

| metric | pip | island binary | ratio |
| --- | --- | --- | --- |
| size | 105MB venv | 15.8MB single file | 6.6x smaller |
| cold start | 277.2ms | 286.6ms | 0.97x (parity) |

cold parity despite the heavy closure: the island's frozen-import savings are offset by the embedded-interpreter boot constant - consistent with the model's prediction for closures whose import work is concentrated in already-fast paths.

## incidents

- compile clean with the shim. non-py staging 1714/1718 (the 4-file gap is the usual unreadable/symlink residue).
