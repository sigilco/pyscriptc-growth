"""Small factual-consistency gate for public launch copy.

This is not a prose review. It catches the failure modes already found during
launch preparation: rounded-up corpus counts, missing reproducible artifacts,
and GitHub evidence links whose target files do not exist in this repository.
"""

from __future__ import annotations

import re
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

    demo_generator = (ROOT / "bench" / "make_demo_clip_draft.py").read_text(encoding="utf-8")
    for required in ("compile vtree", "--force-island", "--skip-check", "--bundle-exclude wcwidth", "--bundle-exclude requests"):
        if required not in demo_generator:
            problems.append(f"demo generator drifted from the measured yt-dlp command: missing {required}")

    if problems:
        for problem in problems:
            print(f"ERROR {problem}", file=sys.stderr)
        return 1
    print(f"launch copy gate passed ({len(PUBLIC_COPY)} public drafts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
