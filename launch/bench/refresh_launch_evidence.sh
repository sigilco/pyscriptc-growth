#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Rebuild and remeasure the exact final compiler commit, then refresh public copy.
set -euo pipefail

usage() {
  echo "usage: $0 <full compiler sha> [compiler checkout]" >&2
  exit 2
}

sha="${1:-}"
compiler="$(cd "${2:-/home/ubuntu/repos/pyscriptc}" && pwd)"
[ -n "$sha" ] || usage
case "$sha" in
  ????????????????????????????????????????) ;;
  *) usage ;;
esac

repo="$(cd "$(dirname "$0")/../.." && pwd)"
actual="$(git -C "$compiler" rev-parse HEAD)"
if [ "$actual" != "$sha" ]; then
  echo "compiler checkout is $actual, not requested exact sha $sha" >&2
  exit 1
fi
if [ -n "$(git -C "$compiler" status --porcelain)" ]; then
  echo "compiler checkout is dirty; refusing exact-commit evidence refresh" >&2
  exit 1
fi

spec="/tmp/bench-release/spec-$sha.json"
quickout="/tmp/quickstart-$sha"

bash "$repo/launch/bench/verify_quickstart.sh" "$sha" "$quickout"
python3 "$repo/launch/bench/rebuild_pyscriptc.py" \
  --compiler "$compiler" \
  --root /tmp/bench-release \
  --label "$sha" \
  --spec-out "$spec"
python3 "$repo/launch/bench/measure.py" "$spec" "$repo/launch/comparison-raw.json"
python3 "$repo/launch/bench/refresh_comparison_copy.py" \
  --sha "$sha" \
  --date "$(date +%F)"
python3 "$repo/launch/check_launch_copy.py"

echo "exact-commit launch evidence refreshed for $sha"
echo "quickstart receipt: $quickout/result.json"
echo "next: gh workflow run release.yml --repo sigilco/pyscriptc -f ref=$sha"
