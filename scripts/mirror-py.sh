#!/bin/bash
# mirror-py.sh VTREE STAGED — copy all .py files from the compile vtree into the
# staged data tree, preserving structure. Closes the .py-as-data gap for workflows
# where a REAL python (not the island binary) reads payload modules as files:
# pipenv/pip-style dependency probes re-exec the target venv's python against
# script paths inside the payload tree, and that python can only import what
# exists as real files. Run AFTER compiling; no recompile needed.
# Both paths are resolved absolute up front - relative STAGED would otherwise
# land inside the vtree itself.
set -e
VTREE="$(cd "$1" && pwd)"; STAGED="$(cd "$2" && pwd)"
count=0
cd "$VTREE"
while IFS= read -r f; do
  rel="${f#./}"
  dest="$STAGED/$rel"
  mkdir -p "$(dirname "$dest")"
  cp "$f" "$dest"
  count=$((count+1))
done < <(find . -name "*.py" -not -path "*/__pycache__/*")
echo "mirrored $count .py files"
