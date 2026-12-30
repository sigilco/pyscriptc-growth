#!/usr/bin/env bash
# Verify the launch quickstart on an exact pyscriptc commit in clean containers.
# Usage: verify_quickstart.sh <full-commit-sha> [output-dir]
set -euo pipefail

sha="${1:?full commit sha required}"
out="${2:-/tmp/quickstart-$sha}"
mkdir -p "$out"

cat > "$out/verify.sh" <<INNER
set -euo pipefail
pip install -q 'git+https://github.com/sigilco/pyscriptc.git@$sha'
cat > /tmp/app.py <<'PY'
def main() -> None:
    print('hello from quickstart')

if __name__ == '__main__':
    main()
PY
python -m pyscriptc build /tmp/app.py --skip-check --emit bin -o /tmp/hello --embed-python bundle --onefile --strip-runtime
cp /tmp/hello.onefile /out/hello.onefile
ls -l /out/hello.onefile
INNER

docker run --rm -v "$out:/out" python:3.13 bash /out/verify.sh >"$out/build.log" 2>&1
size=$(stat -c%s "$out/hello.onefile")

set +e
normal_out=$(docker run --rm -v "$out:/out" debian:bookworm-slim /out/hello.onefile 2>"$out/normal.err")
normal_rc=$?
env_out=$(docker run --rm -v "$out:/out" --entrypoint env debian:bookworm-slim -i /out/hello.onefile 2>"$out/env.err")
env_rc=$?
set -e

python3 - "$out/result.json" "$sha" "$size" "$normal_rc" "$env_rc" "$normal_out" "$env_out" <<'PY'
import json
import sys

out, sha, size, normal_rc, env_rc, normal_out, env_out = sys.argv[1:]
payload = {
    "sha": sha,
    "size_bytes": int(size),
    "normal": {"rc": int(normal_rc), "stdout": normal_out},
    "env_i": {"rc": int(env_rc), "stdout": env_out},
}
with open(out, "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=2)
    fh.write("\n")
print(json.dumps(payload))
PY

test "$size" -gt 0
test "$normal_rc" -eq 0
test "$env_rc" -eq 0
test "$normal_out" = "hello from quickstart"
test "$env_out" = "hello from quickstart"
