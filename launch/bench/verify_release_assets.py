"""Verify a pyscriptc GitHub release asset bundle.

The release-critical checks are deliberately small and mechanical: the five
compiler binaries exist, `sha256sums.txt` has no duplicate rows, every row
names an uploaded asset, and every downloaded binary digest matches. Runtime
and wasm archives are checksum-verified when present too.

Usage: verify_release_assets.py v0.13.2 [--repo sigilco/pyscriptc] [--manifest-only]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

EXPECTED_BINARIES = {
    "pyscriptc-linux-aarch64",
    "pyscriptc-linux-x86_64",
    "pyscriptc-macos-arm64",
    "pyscriptc-macos-x86_64",
    "pyscriptc-windows-x86_64.exe",
}

EXPECTED_RUNTIME_PACKS = {
    "pyscriptc-runtime-cp314-linux-x86_64.tar.zst",
    "pyscriptc-runtime-cp314-macos-arm64.tar.zst",
}


def release(tag: str, repo: str) -> dict:
    url = f"https://api.github.com/repos/{repo}/releases/tags/{tag}"
    request = Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        try:
            token = subprocess.run(
                ["gh", "auth", "token"], capture_output=True, text=True, check=False, timeout=5
            ).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            token = ""
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request) as response:
        return json.load(response)


def download(url: str, dest: Path) -> None:
    with urlopen(url) as response, dest.open("wb") as fh:
        shutil.copyfileobj(response, fh)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("tag")
    parser.add_argument("--repo", default="sigilco/pyscriptc")
    parser.add_argument("--manifest-only", action="store_true", help="validate rows without downloading every asset")
    args = parser.parse_args()

    data = release(args.tag, args.repo)
    assets = {asset["name"]: asset for asset in data.get("assets", [])}
    problems: list[str] = []
    expected = EXPECTED_BINARIES | EXPECTED_RUNTIME_PACKS | {f"pyscriptc-wasm-{args.tag.removeprefix('v')}.tar.zst"}
    missing = sorted(expected - assets.keys())
    if missing:
        problems.append("missing release assets: " + ", ".join(missing))
    if "sha256sums.txt" not in assets:
        problems.append("missing sha256sums.txt")
        rows = []
    else:
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "sha256sums.txt"
            download(assets["sha256sums.txt"]["browser_download_url"], manifest)
            rows = []
            for number, line in enumerate(manifest.read_text(encoding="utf-8").splitlines(), 1):
                parts = line.split()
                if len(parts) != 2 or len(parts[0]) != 64:
                    problems.append(f"sha256sums.txt line {number} is malformed")
                    continue
                rows.append((parts[1], parts[0]))

    names = [name for name, _ in rows]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        problems.append("duplicate checksum rows: " + ", ".join(duplicates))
    unknown = sorted(set(names) - assets.keys())
    if unknown:
        problems.append("checksum rows without uploaded assets: " + ", ".join(unknown))
    unhashed = sorted({name for name in assets if name.startswith("pyscriptc-")} - set(names))
    if unhashed:
        problems.append("uploaded pyscriptc assets without checksum rows: " + ", ".join(unhashed))

    row_map = dict(rows)
    checked = 0
    if not args.manifest_only:
        with tempfile.TemporaryDirectory() as tmp:
            for name in sorted(set(names) & set(assets)):
                if not name.startswith("pyscriptc-"):
                    continue
                dest = Path(tmp) / name
                download(assets[name]["browser_download_url"], dest)
                checked += 1
                actual = sha256(dest)
                if actual != row_map[name]:
                    problems.append(f"{name}: sha256 mismatch")
    if problems:
        for problem in problems:
            print(f"ERROR {problem}", file=sys.stderr)
        return 1
    mode = "manifest" if args.manifest_only else f"{checked} asset digests"
    print(f"{args.tag}: release asset shape valid ({mode})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
