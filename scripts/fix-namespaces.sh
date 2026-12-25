#!/bin/bash
# fix-namespaces.sh VTREE — touch __init__.py into every PEP 420 namespace
# subpackage inside a vendored tree (vendor pattern #2). Never touches the
# vtree root itself. Idempotent.
root="$1"
find "$root" -mindepth 1 -type d | while read -r d; do
  count=$(ls "$d"/*.py 2>/dev/null | wc -l)
  if [ "$count" -gt 0 ] && [ ! -f "$d/__init__.py" ]; then
    echo "namespace subpackage closed: $d"
    touch "$d/__init__.py"
  fi
done
