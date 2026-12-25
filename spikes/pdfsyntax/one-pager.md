# pdfsyntax — behavioral pass (byte-exact overview/hexdump)

**Verdict**: behavioral pass — `overview` byte-exact on a valid PDF (structure, pages, revisions,
encryption), `hexdump` byte-exact. Zero-dependency single-package closure; simplest compile in the corpus.

**Artifact noted**: on malformed input the binary prints the bare error line while the oracle prints
a full traceback — the island lane truncates crash tracebacks. Behavioral output identical;
the divergence is crash-reporting fidelity only.
