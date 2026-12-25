# ping3 (kyan001/ping3)

**verdict: behavioral pass** (raw-socket ICMP correct)

## surface
pure-python ping using raw icmp sockets. zero dependencies, single package.

## validation
- `ping3 -c 2 127.0.0.1` output **byte-matching** oracle: real icmp echo requests through raw sockets in the island lane - the binary needed no special handling beyond the cap the oracle also needs
- help differs ONLY in argparse optional-metavar formatting (`-c COUNT, --count` vs `-c, --count`) - the 3.12-oracle vs 3.14-embedded version skew class, not a fidelity defect (documented in the methodology note)

## numbers
compile ~80s. measurements in jsonl.

## fences hit
none. raw socket use just works.
