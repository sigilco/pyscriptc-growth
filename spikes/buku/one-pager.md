# buku — behavioral pass

**Verdict**: behavioral pass — bookmark add + list byte-exact vs oracle (stateful sqlite database
creation, record insertion, formatted output all correct). `--version` output byte-identical
(including buku's own quirky waiting-for-input line, identical in both).

**Vendor notes**: buku declares cryptography+cffi but never imports them at startup or in core
bookmark paths (encryption features only) — vendored pure-only. The lazy-import verification
method (stripped-venv import test) now standard practice before writing off extension-adjacent
closures.

**ROI**: 4.2MB binary vs 37MB venv (**8.8x smaller**).
