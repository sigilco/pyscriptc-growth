"""Small factual-consistency gate for public launch copy.

This is not a prose review. It catches the failure modes already found during
launch preparation: rounded-up corpus counts, missing reproducible artifacts,
and GitHub evidence links whose target files do not exist in this repository.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
PUBLIC_COPY = [
    ROOT / "show-hn-draft.md",
    ROOT / "devto-article-draft.md",
    ROOT / "reddit-python-draft.md",
    ROOT / "social-thread-draft.md",
    *sorted((ROOT / "upstream-issues").glob("*.md")),
]
REQUIRED_ARTIFACTS = [
    ROOT / "comparison-table.md",
    ROOT / "comparison-raw.json",
    ROOT / "media" / "yt-dlp-demo-draft.mp4",
    ROOT / "bench" / "verify_release_assets.py",
    REPO / "metrics" / "project_counts.py",
    REPO / "metrics" / "project-counts.json",
]


def main() -> int:
    problems: list[str] = []
    for path in REQUIRED_ARTIFACTS:
        if not path.exists():
            problems.append(f"missing required artifact: {path.relative_to(REPO)}")

    for path in PUBLIC_COPY:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(REPO)
        if re.search(r"\b100\+\b|\b100 projects\b", text):
            problems.append(f"{rel}: rounded-up corpus count remains")
        for placeholder in re.findall(r"\[[A-Za-z0-9 /_-]*(?:link|release|video|demo)[A-Za-z0-9 /_-]*\]", text):
            problems.append(f"{rel}: unresolved placeholder {placeholder}")
        for unsupported in ("openai SDK", "anthropic SDK", "Django", "fastapi"):
            if unsupported.lower() in text.lower():
                problems.append(f"{rel}: unsupported marquee example {unsupported}")
        for url in re.findall(r"https://github\.com/sigilco/pyscriptc-growth/blob/main/([^\s)]+)", text):
            target = REPO / url.rstrip("<>.,")
            if not target.exists():
                problems.append(f"{rel}: linked evidence file missing: {url}")

    for path in PUBLIC_COPY[:4]:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(REPO)
        if "97" not in text or "77" not in text:
            problems.append(f"{rel}: reproducible 97/77 corpus count missing")
        if "tested surface" not in text:
            problems.append(f"{rel}: behavioral validation is not scoped to the tested surface")

    internal_docs = sorted(ROOT.glob("*.md")) + sorted((REPO / "design").glob("*.md"))
    for path in internal_docs:
        if path.name == "marquee-evidence-2026-12.md":
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(REPO)
        if re.search(r"\b(fastapi|openai|anthropic|django)\b", text, flags=re.IGNORECASE):
            problems.append(f"{rel}: unsupported marquee framework/SDK name outside the boundary document")

    for path in sorted((ROOT / "upstream-issues").glob("*.md")):
        rel = path.relative_to(REPO)
        text = path.read_text(encoding="utf-8")
        if "shape-dependent" not in text:
            problems.append(f"{rel}: missing final-artifact remeasurement warning")
        if "Linux, macOS and Windows" in text:
            problems.append(f"{rel}: platform offer precedes release-matrix validation")

        public_part = text.split("## Internal review notes", 1)[0]
        evidence = []
        for linked in re.findall(r"https://github\.com/sigilco/pyscriptc-growth/blob/main/([^\s)<>]+)", public_part):
            evidence_path = REPO / linked
            if evidence_path.exists():
                evidence.append(evidence_path.read_text(encoding="utf-8"))
        comparison_evidence = []
        if "comparison-table.md" in public_part:
            comparison_raw = json.loads((ROOT / "comparison-raw.json").read_text(encoding="utf-8"))
            for app in comparison_raw.values():
                for side in app.values():
                    comparison_evidence.append(f"{side['size_mb']:g}MB")
                    comparison_evidence.append(f"{side['first_run_cold_ms']:g}ms")
                    comparison_evidence.append(f"{side['warm_median_ms']:g}ms")
                    comparison_evidence.append(f"{side['rss_help_kb'] / 1000:.1f}MB")
        evidence_text = "\n".join(evidence + comparison_evidence)

        def measurements(blob: str) -> set[str]:
            found = set()
            for number, unit in re.findall(r"(\d+(?:\.\d+)?)\s?(MB|ms|x)\b", blob, flags=re.IGNORECASE):
                canonical = f"{float(number):g}{unit.lower()}"
                found.add(canonical)
            return found

        if evidence_text:
            evidence_measurements = measurements(evidence_text)
            for measurement in measurements(public_part) - evidence_measurements:
                problems.append(f"{rel}: quoted measurement {measurement} not found in linked evidence")

    measured = json.loads((ROOT / "comparison-raw.json").read_text(encoding="utf-8"))
    measured_cells = []
    for app in ("hello-cli", "sqlite-utils", "yt-dlp"):
        pinst = measured[app]["pyinstaller"]
        psc = measured[app]["pyscriptc"]
        measured_cells.extend((f"{pinst['warm_median_ms']:.1f} ms", f"{psc['warm_median_ms']:.1f} ms"))
    for path in PUBLIC_COPY[:3]:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(REPO)
        for cell in measured_cells:
            if cell not in text:
                problems.append(f"{rel}: stale or missing measured warm-start cell {cell}")

    ratios = [measured[app]["pyinstaller"]["warm_median_ms"] / measured[app]["pyscriptc"]["warm_median_ms"] for app in measured]
    ratio_claim = f"{min(ratios):.1f}x"[:-1] + "x to " + f"{max(ratios):.1f}x"
    ratio_claim_compact = ratio_claim.replace(" to ", "-")
    public_text = "\n".join(path.read_text(encoding="utf-8") for path in PUBLIC_COPY[:4])
    if ratio_claim not in public_text and ratio_claim_compact not in public_text:
        problems.append(f"public copy: missing measured warm-start range {ratio_claim}")

    demo_generator = (ROOT / "bench" / "make_demo_clip_draft.py").read_text(encoding="utf-8")
    for required in ("compile vtree", "--force-island", "--skip-check", "--no-host-deps", "--bundle-exclude wcwidth", "--bundle-exclude requests"):
        if required not in demo_generator:
            problems.append(f"demo generator drifted from the measured yt-dlp command: missing {required}")

    comparison_table = (ROOT / "comparison-table.md").read_text(encoding="utf-8")
    if comparison_table.count("--no-host-deps") < 3:
        problems.append("comparison table exact commands omit --no-host-deps")

    demo_mp4 = ROOT / "media" / "yt-dlp-demo-draft.mp4"
    if demo_mp4.exists() and shutil.which("ffprobe"):
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(demo_mp4)],
            capture_output=True,
            text=True,
        )
        try:
            duration = float(probe.stdout.strip())
        except ValueError:
            duration = 0.0
        if not 14.5 <= duration <= 15.5:
            problems.append(f"demo clip duration is {duration:.2f}s, outside the 15s target")

    if problems:
        for problem in problems:
            print(f"ERROR {problem}", file=sys.stderr)
        return 1
    print(f"launch copy gate passed ({len(PUBLIC_COPY)} public drafts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
