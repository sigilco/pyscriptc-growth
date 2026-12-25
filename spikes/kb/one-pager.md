# kb — behavioral pass (byte-exact list/view/grep)

**Verdict**: behavioral pass — add+list+view+grep byte-exact vs oracle over a real knowledge-base
workflow. 3.9MB binary vs 4.4MB venv.

## Two vendor lessons, both now catalogued

1. **PEP 420 namespace subpackage discovery** (catalog pattern #2): kb.entities is a namespace
   subpackage inside a regular parent — `touch vtree/kb/entities/__init__.py` closes it.
2. **module-vs-package shadowing inversion**: site-packages carries BOTH `attr.py` (a compat
   shim re-exporting dry_attr) and the `attr/` package (real attrs). CPython's FileFinder gives
   the package precedence; the island finder picked the module, breaking `import attr` for
   kb/db.py. Vendor fix: delete the shim. The precedence inversion itself is an island-finder
   fidelity bug — CPython orders packages before same-named modules in the same directory.
