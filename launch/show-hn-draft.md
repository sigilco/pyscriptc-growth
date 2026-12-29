# Show HN draft: owner edits into own voice before posting

Title (pick one):
- Show HN: pyscriptc, single-file Python binaries without per-launch unpacking
- Show HN: We byte-compared real Python projects against the CPython oracle

Body draft:

---

PyInstaller onefile binaries unpack themselves into a fresh temporary directory on every launch. That extraction cost is part of every startup, and the temporary files are visible to anything scanning the machine.

pyscriptc packages the same CPython interpreter and the program closure into one file, extracts it once into a persistent cache, and reuses that cache on later launches. Python semantics stay CPython semantics because the interpreter is CPython.

We measured pyscriptc onefile builds against PyInstaller 6.22.3 onefile builds on the same Linux x86-64 machine, in the same hour, with no warmup tricks. The full methodology and raw data are linked below.

Warm starts, median of 20 `--help` runs:

| program | PyInstaller | pyscriptc |
|---|---:|---:|
| hello-cli | 187.3 ms | 58.7 ms |
| sqlite-utils | 342.7 ms | 209.5 ms |
| yt-dlp | 354.0 ms | 212.9 ms |

That is 1.6x to 3.2x faster warm starts. PyInstaller created 37 to 84 files under `/tmp` per launch in these builds. pyscriptc created zero, verified with strace.

The losses are real and ship in the table: PyInstaller was smaller in every measured cell, faster on two of the three first cold launches, and lower on peak RSS. pyscriptc loses size by 0.16-2.84 MB, first cold launch by 12-70 ms where it loses, and RSS by about 2.8-3.6 MB. The win is repeat-launch packaging cost, not universal startup superiority.

Behavior mattered more than startup numbers in the validation program. yt-dlp live extraction matched the pip-installed oracle byte for byte, including warning paths, and a real media download produced bit-identical files. sqlite-utils and ssh-audit also passed stateful and network-facing checks. Across the public corpus, 97 distinct projects were assessed and 77 reached a behavioral-validation verdict, where that verdict means stdout, stderr and exit semantics were compared against CPython on the tested surface. The corpus and per-program evidence are public: https://github.com/sigilco/pyscriptc-growth

There are two lanes inside pyscriptc. The island lane does the CPython-embedded packaging described above and is what covers real applications today. The native lane compiles a typed subset of Python to machine code; it is smaller and faster where it applies, and it is still roadmap rather than the reason to use the project for an arbitrary application.

Install:

```bash
pip install pyscriptc
```

Apache-2.0. The comparison table, methodology and honest-loss cells are here: https://github.com/sigilco/pyscriptc-growth/blob/main/launch/comparison-table.md. Limitations and numbered divergences are here: https://github.com/sigilco/pyscriptc/blob/master/docs/reference/divergences.md. I am happy to answer questions, especially about the cases where it breaks.

---

Notes for owner: HN rewards specifics and humility. The comment section will test: (1) how this differs from PyInstaller, Nuitka and PyOxidizer, so the comparison table must be linked in the first reply; (2) licensing of embedded CPython, which is the PSF license and compatible; (3) why the typed subset exists at all, where the memory-management architecture story is the credible answer. Do not oversell the native lane in replies.

Before posting: regenerate `metrics/project-counts.json` with `python3 metrics/project_counts.py`, refresh the comparison links if the final v0.13.2 measurements move, and confirm the numbers still match the final artifacts.
