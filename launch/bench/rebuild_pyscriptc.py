#!/usr/bin/env python3
"""Rebuild the pyscriptc comparison onefiles and write a measurement spec.

The vtrees are pinned inputs, not mutable checkouts. The compiler checkout is
the variable under test, so the emitted spec names its binaries by the caller's
label (normally the exact compiler SHA). PyInstaller paths keep the same bench
root layout used by the published comparison; rebuild those separately only
when the PyInstaller input changes.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HELLO = '''import argparse


def main():
    parser = argparse.ArgumentParser(prog="hello-cli")
    parser.add_argument("--name", default="world")
    parser.add_argument("--version", action="version", version="hello-cli 1.0")
    args = parser.parse_args()
    print(f"hello {args.name}")


if __name__ == "__main__":
    main()
'''

SQLITE_WRAPPER = "from sqlite_utils.cli import cli\n\ncli()\n"
YT_WRAPPER = "from yt_dlp import main\n\nmain()\n"

# The dependency set measured in launch/comparison-raw.json. Only sqlite-utils
# is a requirement, so pip's REQUESTED metadata matches the original vtree; the
# rest are constraints that pin the transitive closure without marking it direct.
SQLITE_PACKAGE = "sqlite-utils==4.4"
SQLITE_CONSTRAINTS = [
    "click==8.5.1",
    "click-default-group==1.2.4",
    "pluggy==1.7.0",
    "python-dateutil==4.0.0",
    "sqlite-fts4==1.0.3",
    "tabulate==0.10.0",
    "tzdata==2026.6",
]
YT_PACKAGE = "yt-dlp==2026.12.12"

COMMON_ARGS = [
    "--force-island",
    "--skip-check",
    "--emit",
    "bin",
    "--embed-python",
    "bundle",
    "--onefile",
    "--strip-runtime",
    "--no-host-deps",
    "--bundle-exclude",
    "hypothesis",
    "--bundle-exclude",
    "mypy",
    "--bundle-exclude",
    "ziglang",
    "--bundle-exclude",
    "pyrefly",
]

APP_ARGS = {
    "hello-cli": {
        "args": ["--name", "benchmark"],
    },
    "sqlite-utils": {
        "args": [":memory:", "select 1"],
        "extra_excludes": ["wcwidth"],
    },
    "yt-dlp": {
        "args": ["--enable-file-urls", "--simulate", "--dump-json", "file:///tmp/bench-release/test.mp4"],
        "extra_excludes": ["wcwidth", "requests"],
    },
}

PI_BINARIES = {
    "hello-cli": "pi-hello/dist/hello_cli",
    "sqlite-utils": "pi-sqlite/dist/sq_entry",
    "yt-dlp": "pi-ytdlp/dist/yt_entry",
}

PSC_DIRS = {
    "hello-cli": "psc-hello",
    "sqlite-utils": "psc-sqlite",
    "yt-dlp": "psc-ytdlp",
}


def run(command: list[str], cwd: Path | None = None) -> None:
    print("+ " + " ".join(command), file=sys.stderr, flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def pip_install(target: Path, packages: list[str], no_deps: bool = False, constraints: list[str] | None = None) -> None:
    command = [sys.executable, "-m", "pip", "install", "--quiet", "--target", str(target)]
    if no_deps:
        command.append("--no-deps")
    if constraints:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", prefix="pyscriptc-bench-constraints-", delete=False) as fh:
            fh.write("\n".join(constraints) + "\n")
            constraint_path = fh.name
        try:
            run(command + ["--constraint", constraint_path] + packages)
        finally:
            Path(constraint_path).unlink(missing_ok=True)
        return
    run(command + packages)


def prune_install_tree(target: Path) -> None:
    """Remove pip's host-side scaffolding from a `--target` closure.

    The measured vtrees are site-package trees, not installed command trees:
    console scripts, pip itself, shell completions, bytecode caches and other
    host-version artifacts are outside the benchmark closure.
    """
    for name in ("bin", "share", "pip"):
        path = target / name
        if path.is_dir():
            shutil.rmtree(path)
    for path in target.glob("pip-*.dist-info"):
        shutil.rmtree(path)
    for path in list(target.rglob("__pycache__")):
        shutil.rmtree(path)
    for path in list(target.rglob("*.pyc")):
        path.unlink()


def prepare_vtrees(root: Path, refresh: bool) -> dict[str, Path]:
    vtrees = {
        "hello-cli": root / "vt-hello",
        "sqlite-utils": root / "vt-sqlite",
        "yt-dlp": root / "vt-ytdlp",
    }
    for app, target in vtrees.items():
        if refresh and target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True, exist_ok=True)
    hello = vtrees["hello-cli"] / "__main__.py"
    if refresh or not hello.exists():
        hello.write_text(HELLO, encoding="utf-8")
    sqlite_main = vtrees["sqlite-utils"] / "__main__.py"
    if refresh or not (vtrees["sqlite-utils"] / "sqlite_utils").exists():
        pip_install(vtrees["sqlite-utils"], [SQLITE_PACKAGE], constraints=SQLITE_CONSTRAINTS)
        prune_install_tree(vtrees["sqlite-utils"])
        sqlite_main.write_text(SQLITE_WRAPPER, encoding="utf-8")
    yt_main = vtrees["yt-dlp"] / "__main__.py"
    if refresh or not (vtrees["yt-dlp"] / "yt_dlp").exists():
        pip_install(vtrees["yt-dlp"], [YT_PACKAGE], no_deps=True)
        prune_install_tree(vtrees["yt-dlp"])
        yt_main.write_text(YT_WRAPPER, encoding="utf-8")
    return vtrees


def compile_one(compiler: Path, vtree: Path, outbase: Path, extra_excludes: list[str]) -> Path:
    # The compiler leaves its non-onefile output directory at `outbase`; make
    # exact-commit rebuilds idempotent instead of failing on the second run.
    if outbase.is_dir():
        shutil.rmtree(outbase)
    elif outbase.exists():
        outbase.unlink()
    stale_onefile = outbase.with_suffix(".onefile")
    if stale_onefile.exists():
        stale_onefile.unlink()
    outbase.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "uv",
        "run",
        "python",
        "-m",
        "pyscriptc",
        "compile",
        str(vtree),
        *COMMON_ARGS,
    ]
    for name in extra_excludes:
        command.extend(["--bundle-exclude", name])
    command.extend(["-o", str(outbase)])
    run(command, cwd=compiler)
    onefile = outbase.with_suffix(".onefile")
    if not onefile.exists():
        raise RuntimeError(f"compile did not produce {onefile}")
    return onefile


def spec_for(root: Path, label: str, binaries: dict[str, Path], apps: list[str]) -> dict:
    spec: dict[str, object] = {"apps": {}}
    appmap = spec["apps"]
    assert isinstance(appmap, dict)
    for app in apps:
        args = APP_ARGS[app]["args"]
        appmap[app] = {
            "pyinstaller": {
                "binary": str(root / PI_BINARIES[app]),
                "args": args,
                "time_args": ["--help"],
                "help_args": ["--help"],
            },
            "pyscriptc": {
                "binary": str(binaries[app]),
                "args": args,
                "time_args": ["--help"],
                "help_args": ["--help"],
            },
        }
    return spec


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, required=True, help="pyscriptc compiler checkout to test")
    parser.add_argument("--root", type=Path, default=Path("/tmp/bench-release"))
    parser.add_argument("--label", required=True, help="output label, normally the exact compiler SHA")
    parser.add_argument("--spec-out", type=Path, required=True)
    parser.add_argument("--refresh-vtrees", action="store_true")
    parser.add_argument("--apps", default="hello-cli,sqlite-utils,yt-dlp")
    args = parser.parse_args()

    compiler = args.compiler.resolve()
    root = args.root.resolve()
    apps = args.apps.split(",")
    unknown = sorted(set(apps) - set(APP_ARGS))
    if unknown:
        parser.error(f"unknown apps: {', '.join(unknown)}")
    vtrees = prepare_vtrees(root, args.refresh_vtrees)
    binaries: dict[str, Path] = {}
    for app in apps:
        extra = list(APP_ARGS[app].get("extra_excludes", []))
        binaries[app] = compile_one(compiler, vtrees[app], root / PSC_DIRS[app] / args.label, extra)
    spec = spec_for(root, args.label, binaries, apps)
    args.spec_out.parent.mkdir(parents=True, exist_ok=True)
    args.spec_out.write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.spec_out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
