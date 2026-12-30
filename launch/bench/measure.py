"""Head-to-head measurement harness: pyscriptc onefile vs PyInstaller --onefile.

Per launch/comparison-methodology.md: same machine, same hour, no warmup
tricks. Measures size, first-run cold, warm-start median-of-20, peak RSS,
and strace tempdir-write counts for one binary per builder per app.

Usage: measure.py spec.json out.json

spec.json: {"apps": {"<name>": {"pyinstaller": {"binary": path, "args": [...]},
                                 "pyscriptc":  {"binary": path, "args": [...]}}}}
args is the real-workload invocation for RSS and write counts; optional
"time_args" is the warm/cold timing invocation (default: args), and optional
"help_args" measures the help cell (default: same).
"""

from __future__ import annotations

import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

WARM_RUNS = 20


def run_timed(binary: str, args: list[str], env: dict[str, str]) -> float:
    start = time.perf_counter()
    proc = subprocess.run([binary, *args], capture_output=True, timeout=120, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"{binary} exited {proc.returncode}: {proc.stderr.decode(errors='replace')[:500]}")
    return (time.perf_counter() - start) * 1000


def peak_rss_kb(binary: str, args: list[str], env: dict[str, str]) -> int:
    # /usr/bin/time waits on the child and reads its full rusage, which the
    # /proc poll cannot do for sub-100ms runs.
    if Path("/usr/bin/time").exists():
        proc = subprocess.run(
            ["/usr/bin/time", "-v", binary, *args],
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"{binary} exited {proc.returncode} during RSS measurement")
        for line in proc.stderr.splitlines():
            if "Maximum resident set size" in line:
                return int(line.rsplit(None, 1)[-1])
    pid = subprocess.Popen([binary, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    peak = 0
    while pid.poll() is None:
        try:
            with open(f"/proc/{pid.pid}/status") as fh:
                for line in fh:
                    if line.startswith("VmHWM"):
                        peak = max(peak, int(line.split()[1]))
        except FileNotFoundError:
            break
        time.sleep(0.005)
    rc = pid.wait()
    if rc != 0:
        raise RuntimeError(f"{binary} exited {rc} during RSS measurement")
    return peak


def tmp_writes(binary: str, args: list[str], env: dict[str, str]) -> int:
    with tempfile.NamedTemporaryFile(suffix=".trace", delete=False) as fh:
        trace = fh.name
    try:
        proc = subprocess.run(
            ["strace", "-f", "-o", trace, "-e", "trace=write,openat", binary, *args],
            capture_output=True,
            timeout=120,
            env=env,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"{binary} exited {proc.returncode} during strace measurement")
        count = 0
        with open(trace, errors="replace") as fh:
            for line in fh:
                if ("/tmp" in line or "TEMP" in line) and ("write(" in line or "O_CREAT" in line):
                    count += 1
        return count
    finally:
        Path(trace).unlink(missing_ok=True)


def measure_cell(binary: str, args: list[str], time_args: list[str], help_args: list[str]) -> dict:
    size_mb = round(Path(binary).stat().st_size / 1e6, 2)
    cache_parent = Path.home() / ".cache" / "pyscriptc-bench"
    cache_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache_parent) as cache_root:
        env = os.environ.copy()
        # A fresh supported cache root makes the first pyscriptc run pay the
        # real extraction cost while keeping the warm runs on the persistent
        # cache, exactly as the shipped onefile behaves in a user profile.
        env["PYSC_ONEFILE_CACHE"] = cache_root
        first = run_timed(binary, time_args, env)
        warms = sorted(run_timed(binary, time_args, env) for _ in range(WARM_RUNS))
        return {
            "binary": binary,
            "size_mb": size_mb,
            "first_run_cold_ms": round(first, 1),
            "warm_median_ms": round(statistics.median(warms), 1),
            "warm_min_ms": round(warms[0], 1),
            "rss_help_kb": peak_rss_kb(binary, help_args, env),
            "rss_work_kb": peak_rss_kb(binary, args, env),
            "tmp_writes_help": tmp_writes(binary, help_args, env),
            "tmp_writes_work": tmp_writes(binary, args, env),
        }


def main() -> int:
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = {}
    for app, builders in spec["apps"].items():
        out[app] = {}
        for builder, cell in builders.items():
            args = cell.get("args", [])
            help_args = cell.get("help_args", args)
            print(f"measuring {app}/{builder}...", file=sys.stderr, flush=True)
            time_args = cell.get("time_args", args)
            out[app][builder] = measure_cell(cell["binary"], args, time_args, help_args)
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
    print(f"wrote {sys.argv[2]}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
