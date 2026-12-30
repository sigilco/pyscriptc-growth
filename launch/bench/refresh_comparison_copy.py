"""Refresh measured comparison numbers in the table and public launch drafts.

The script deliberately refuses qualitative shape changes (for example a size or
RSS win flipping sides). Those are launch-copy rewrites, not mechanical refreshes.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPS = ("hello-cli", "sqlite-utils", "yt-dlp")


def one(value: float) -> str:
    return f"{value:.1f}"


def integer(value: float) -> str:
    return str(int(round(value)))


def mib(kb: float) -> float:
    return kb / 1024


def replace_once(text: str, pattern: str, replacement: str, label: str, path: Path) -> str:
    updated, count = re.subn(pattern, replacement, text, count=1, flags=re.MULTILINE)
    if count != 1:
        raise RuntimeError(f"{path.name}: could not refresh {label}")
    return updated


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, default=ROOT / "comparison-raw.json")
    parser.add_argument("--sha", required=True, help="exact compiler sha or short sha used for the pyscriptc binaries")
    parser.add_argument("--date", required=True, help="measurement date, YYYY-MM-DD")
    parser.add_argument("--check", action="store_true", help="verify files are already refreshed")
    args = parser.parse_args()

    data = json.loads(args.raw.read_text(encoding="utf-8"))
    rows = {app: (data[app]["pyinstaller"], data[app]["pyscriptc"]) for app in APPS}
    for app, (pinst, psc) in rows.items():
        if not psc["warm_median_ms"] < pinst["warm_median_ms"]:
            raise RuntimeError(f"{app}: pyscriptc no longer wins warm start; rewrite the copy manually")
        if not pinst["size_mb"] < psc["size_mb"]:
            raise RuntimeError(f"{app}: size winner changed; rewrite the copy manually")
        if not pinst["rss_help_kb"] < psc["rss_help_kb"]:
            raise RuntimeError(f"{app}: RSS winner changed; rewrite the copy manually")
        if pinst["tmp_writes_help"] <= 0 or psc["tmp_writes_help"] != 0:
            raise RuntimeError(f"{app}: temp-write shape changed; rewrite the copy manually")

    ratios = [pinst["warm_median_ms"] / psc["warm_median_ms"] for pinst, psc in rows.values()]
    ratio_text = f"{min(ratios):.1f}x to {max(ratios):.1f}x"
    ratio_compact = ratio_text.replace(" to ", "-")
    warm_pi_range = f"{integer(min(pinst['warm_median_ms'] for pinst, _ in rows.values()))}-{integer(max(pinst['warm_median_ms'] for pinst, _ in rows.values()))}ms"
    warm_psc_range = f"{integer(min(psc['warm_median_ms'] for _, psc in rows.values()))}-{integer(max(psc['warm_median_ms'] for _, psc in rows.values()))}ms"
    tmp_min = min(pinst["tmp_writes_help"] for pinst, _ in rows.values())
    tmp_max = max(pinst["tmp_writes_help"] for pinst, _ in rows.values())
    size_diffs = [psc["size_mb"] - pinst["size_mb"] for pinst, psc in rows.values()]
    size_range = f"{min(size_diffs):.2f}-{max(size_diffs):.2f}"
    rss_diffs = [mib(psc["rss_help_kb"] - pinst["rss_help_kb"]) for pinst, psc in rows.values()]
    rss_range = f"{min(rss_diffs):.1f}-{max(rss_diffs):.1f}"

    edits: dict[Path, str] = {}

    table_path = ROOT / "comparison-table.md"
    table = table_path.read_text(encoding="utf-8")
    table = re.sub(r"measured \d{4}-\d{2}-\d{2},", f"measured {args.date},", table, count=1)
    table = re.sub(r"master `[0-9a-f]{7,40}`", f"master `{args.sha}`", table, count=1)
    table = re.sub(r"\(master [0-9a-f]{7,40}, force-island", f"(master {args.sha}, force-island", table, count=1)
    for app, (pinst, psc) in rows.items():
        metrics = (
            ("size MB", f"{pinst['size_mb']:.2f}", f"{psc['size_mb']:.2f}"),
            ("first-run cold ms", one(pinst["first_run_cold_ms"]), one(psc["first_run_cold_ms"])),
            ("warm start ms (median of 20)", one(pinst["warm_median_ms"]), one(psc["warm_median_ms"])),
            ("peak RSS help KB", str(pinst["rss_help_kb"]), str(psc["rss_help_kb"])),
            ("files created in /tmp per launch", str(pinst["tmp_writes_help"]), str(psc["tmp_writes_help"])),
        )
        for metric, left, right in metrics:
            pattern = rf"^\| {re.escape(app)} \| {re.escape(metric)} \| [^|]+ \| [^|]+ \|$"
            replacement = f"| {app} | {metric} | {left} | {right} |"
            table = replace_once(table, pattern, replacement, f"{app} {metric}", table_path)
    table = re.sub(r"\d+\.\dx-\d+\.\dx\.", ratio_compact + ".", table, count=1)
    table = re.sub(r"\(\d+-\d+ms across these apps\)", f"({warm_pi_range} across these apps)", table, count=1)
    table = re.sub(r"drops to \d+-\d+ms warm", f"drops to {warm_psc_range} warm", table, count=1)
    table = re.sub(r"creates \d+-\d+ files", f"creates {tmp_min}-{tmp_max} files", table, count=1)
    table = re.sub(r"by \d+\.\d+-\d+\.\d+MB", f"by {size_range}MB", table, count=1)
    table = re.sub(r"\(~\d+\.\d+-\d+\.\d+MB\)", f"(~{rss_range}MB)", table, count=1)
    edits[table_path] = table

    for name in ("show-hn-draft.md", "devto-article-draft.md", "reddit-python-draft.md"):
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        for app, (pinst, psc) in rows.items():
            pattern = rf"^\| {re.escape(app)} \| [0-9.]+ ms \| [0-9.]+ ms \|$"
            replacement = f"| {app} | {one(pinst['warm_median_ms'])} ms | {one(psc['warm_median_ms'])} ms |"
            text = replace_once(text, pattern, replacement, f"{app} warm row", path)
        text = re.sub(r"\d+\.\dx to \d+\.\dx", ratio_text, text, count=1)
        text = re.sub(r"(?:created|creates?) \d+-\d+ (?:temp )?files", f"created {tmp_min}-{tmp_max} files", text, count=1)
        if name == "show-hn-draft.md":
            text = re.sub(r"size by \d+\.\d+-\d+\.\d+ MB", f"size by {size_range} MB", text, count=1)
            text = re.sub(r"RSS by about \d+\.\d+-\d+\.\d+ MB", f"RSS by about {rss_range} MB", text, count=1)
        elif name == "devto-article-draft.md":
            text = re.sub(r"by \d+\.\d+ MB to \d+\.\d+ MB", f"by {min(size_diffs):.2f} MB to {max(size_diffs):.2f} MB", text, count=1)
            text = re.sub(r"roughly \d+\.\d+ MB to \d+\.\d+ MB less", f"roughly {min(rss_diffs):.1f} MB to {max(rss_diffs):.1f} MB less", text, count=1)
        edits[path] = text

    for app in ("sqlite-utils", "yt-dlp"):
        path = ROOT / "upstream-issues" / f"{app}.md"
        text = path.read_text(encoding="utf-8")
        pinst, psc = rows[app]
        metrics = (
            ("size", f"{pinst['size_mb']:.2f} MB", f"{psc['size_mb']:.2f} MB"),
            ("first-run cold start", one(pinst["first_run_cold_ms"]) + " ms", one(psc["first_run_cold_ms"]) + " ms"),
            ("warm start, median of 20", one(pinst["warm_median_ms"]) + " ms", one(psc["warm_median_ms"]) + " ms"),
            ("peak RSS", f"{pinst['rss_help_kb'] / 1000:.1f} MB", f"{psc['rss_help_kb'] / 1000:.1f} MB"),
            ("files created in `/tmp` per launch", str(pinst["tmp_writes_help"]), str(psc["tmp_writes_help"])),
        )
        for metric, left, right in metrics:
            pattern = rf"^\| {re.escape(metric)} \| [^|]+ \| [^|]+ \|$"
            replacement = f"| {metric} | {left} | {right} |"
            text = replace_once(text, pattern, replacement, f"{app} upstream {metric}", path)
        edits[path] = text

    social_path = ROOT / "social-thread-draft.md"
    social = social_path.read_text(encoding="utf-8")
    social = re.sub(r"\d+\.\dx-\d+\.\dx faster", ratio_compact + " faster", social, count=1)
    social = re.sub(r"created \d+-\d+ temp files", f"created {tmp_min}-{tmp_max} temp files", social, count=1)
    edits[social_path] = social

    changed = []
    for path, text in edits.items():
        old = path.read_text(encoding="utf-8")
        if text != old:
            changed.append(path)
            if not args.check:
                path.write_text(text, encoding="utf-8")
    if args.check and changed:
        for path in changed:
            print(f"stale: {path}", file=sys.stderr)
        return 1
    print("refreshed" if changed and not args.check else "comparison copy already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
