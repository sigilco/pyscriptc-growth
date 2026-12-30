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
python3 "$repo/launch/bench/record_quickstart.py" "$quickout/result.json"
python3 "$repo/launch/bench/rebuild_pyscriptc.py" \
  --compiler "$compiler" \
  --root /tmp/bench-release \
  --label "$sha" \
  --spec-out "$spec"

echo "settling the measurement host before timing cells"
settled=0
for attempt in $(seq 1 18); do
  load1="$(cut -d' ' -f1 /proc/loadavg)"
  offenders="$(ps -eo pcpu=,args= | awk '$1 > 20 && ($0 ~ /pytest|repin_census|zig build-obj/)')"
  if awk -v load1="$load1" 'BEGIN { exit !(load1 < 0.8) }' && [ -z "$offenders" ]; then
    settled=1
    break
  fi
  sleep 10
done
if [ "$settled" != 1 ]; then
  echo "measurement host did not settle; refusing noisy launch evidence" >&2
  echo "load1=$load1" >&2
  if [ -n "$offenders" ]; then
    echo "$offenders" >&2
  fi
  exit 1
fi

python3 "$repo/launch/bench/measure.py" "$spec" "$repo/launch/comparison-raw.json"
python3 "$repo/launch/bench/refresh_comparison_copy.py" \
  --sha "$sha" \
  --date "$(date +%F)"
yt_bin="$(python3 - "$spec" <<'PY'
import json
import sys
spec = json.load(open(sys.argv[1], encoding="utf-8"))
print(spec["apps"]["yt-dlp"]["pyscriptc"]["binary"])
PY
)"
yt_version="$("$yt_bin" --version 2>/dev/null | head -n 1)"
python3 "$repo/launch/bench/make_demo_clip_draft.py" \
  --comparison-json "$repo/launch/comparison-raw.json" \
  --artifact-label OUT.onefile \
  --version-output "$yt_version" \
  --output-prefix yt-dlp-demo-v0.13.2 \
  --final
python3 "$repo/launch/check_launch_copy.py"

echo "exact-commit launch evidence refreshed for $sha"
echo "quickstart receipt: $quickout/result.json"
echo "next: gh workflow run release.yml --repo sigilco/pyscriptc -f ref=$sha"
