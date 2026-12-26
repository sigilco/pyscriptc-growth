# Show HN draft — owner edits into own voice before posting

Title (pick one):
- Show HN: pyscriptc – single-file Python binaries that don't unpack themselves on every launch
- Show HN: We byte-compared 100 compiled Python CLIs against the CPython oracle

Body draft:

---

PyInstaller onefile binaries unpack themselves into a fresh temp directory on every launch —
that's most of their startup cost, and it's why antivirus scanners hate them. pyscriptc produces
a single file that runs in place: same CPython interpreter semantics, no per-launch tempdir extraction,
comparable in size to PyInstaller's output (it honestly loses the size and RSS cells — the table ships them as-is).

Numbers measured head-to-head against PyInstaller on the same machine (full methodology +
raw data linked below — the honest losses ship in the table too):

- warm cold start 1.7x-2.9x faster across three reference apps (yt-dlp: 240ms vs 437ms;
  sqlite-utils: 261ms vs 447ms) — PyInstaller pays its bootstrap tax on every launch,
  pyscriptc reads in place from the extraction cache
- zero files created in /tmp per launch, strace-verified, vs 37-84 for PyInstaller onefile
- byte-exact behavior: yt-dlp live extraction + a real media download bit-identical vs
  pip-installed yt-dlp; fastapi + pydantic v2 validation (the rust core works inside the
  payload); openai/anthropic SDKs; the django stack; 100+ programs in the corpus

The part we're proudest of isn't the size — it's the validation. We ran 100+ real Python CLI
programs through the compiler and byte-compared stdout, stderr, and exit codes against the
CPython oracle for each, including error paths. The whole corpus with per-program evidence is
public: https://github.com/sigilco/pyscriptc-growth

How it works: two lanes. The island lane repackages your program with an embedded CPython —
semantics identical by construction, single-file, no unpack step. The native lane compiles a typed
subset of Python to machine code directly (smaller and faster, in active development — the
island lane is what covers real-world programs today).

pip install pyscriptc. Apache-2.0. Honest limitations page: [link]. Happy to answer anything —
especially the cases where it breaks, which we track publicly.

---

Notes for owner: HN rewards specifics and humility. The comment section will test: (1) how is
this different from PyInstaller/Nuitka/PyOxidizer — the comparison table must be linked in the
first reply; (2) licensing of embedded CPython (PSF license, compatible — have the answer ready);
(3) why the typed subset exists at all (the 0.13 memory-management architecture story is the
credible answer). Do not oversell the native lane in replies.
