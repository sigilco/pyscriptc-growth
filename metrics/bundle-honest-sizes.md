# Honest bundle sizes — the distribution-unit correction applied

Post-correction accounting: the distribution unit is binary + pyscriptc-data tree. Binary-only
numbers in spike one-pagers understate the bundle by the data sizes below. Headline conversions
re-stated:

| project | binary | data tree | honest bundle | pip venv | honest ratio |
|---|---|---|---|---|---|
| yt-dlp | 8.8MB | 0.3MB | 9.2MB | 17MB | 1.8x smaller |
| bilix | 9.4MB | 1.5MB | 11.0MB | 53MB | 4.8x |
| pgcli | 7.8MB | 0.5MB | 8.3MB | 39MB | 4.7x |
| buku | 4.2MB | 1.0MB | 5.1MB | 37MB | 7.3x |
| litecli | 7.2MB | 2.3MB | 9.5MB | ~20MB | ~2x |
| pipenv | 11.2MB | 20.1MB | 31.2MB | ~50MB | ~1.6x |

The wins survive the correction for the clean closures. Two structural observations:

1. **Data staging is undiscriminating** — it copies every non-.py file in the closure: test
   fixtures, documentation, license bundles, tzdata, unused translation catalogs. apio's tree is
   95MB, ggshield's 135MB, hatch's 49MB. A closure-aware data analysis (what does the program
   actually open?) is the payload-fidelity epic's sizing lever, and it matters as much as the
   embed question: for data-heavy closures the tree dominates the bundle.
2. Closures with near-zero data (yt-dlp 0.3MB, radon 0.1MB, qr 0.1MB) are the clean pitch shape —
   the tree is a rounding error and the bundle is effectively the binary.
