# litecli — behavioral pass

**Verdict**: behavioral pass — `--version` byte-exact, and real sqlite query execution byte-exact
(`SELECT` against a real database file: identical tabular output, identical exit codes).

**Vendor notes**: two catalogued patterns plus one new artifact — litecli's `from .__init__ import
__version__` idiom crashes the island finder (CPython aliases `<pkg>.__init__` onto the package
module; the island finder looks for a literal `__init__` submodule). Filed as
[#2524](https://github.com/sigilco/pyscriptc/issues/2524) with the one-line vendor rewrite.

**ROI**: 4.3MB binary vs 15MB venv — see spike-outcomes for measurements.
