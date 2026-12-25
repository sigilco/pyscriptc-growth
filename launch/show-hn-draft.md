# Show HN draft — owner edits into own voice before posting

Title (pick one):
- Show HN: pyscriptc – single-file Python binaries that don't unpack themselves on every launch
- Show HN: We byte-compared 100 compiled Python CLIs against the CPython oracle

Body draft:

---

PyInstaller onefile binaries unpack themselves into a fresh temp directory on every launch —
that's most of their startup cost, and it's why antivirus scanners hate them. pyscriptc produces
a single file that runs in place: same CPython interpreter semantics, nothing extracted per launch,
typically several times smaller.

Numbers from real programs (full methodology + raw data linked below):

- yt-dlp: 8.8MB single file vs 17MB venv, 1.22x faster cold — and a real media download produces
  bit-identical files vs pip-installed yt-dlp
- pgcli: 7.8MB vs 39MB, byte-identical query output
- fastapi + pydantic v2: the rust validation core works inside the payload; requests and 422
  validation errors byte-match the oracle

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
