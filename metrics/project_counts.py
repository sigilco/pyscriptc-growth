#!/usr/bin/env python3
"""Reproducible distinct-project counts for the public spike corpus.

The JSONL schema evolved during the spike waves: early rows use `outcome` and
`date`, later rows use `verdict` and `ts`. Count both under one `result` key,
skip synthetic probes, and normalize `owner/name` to `name` because several
projects appear once in each form during the two waves.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTCOMES = ROOT / "spike-outcomes.jsonl"
DESTINATION = ROOT / "project-counts.json"

BEHAVIORAL_RESULTS = {
    "behavioral-pass",
    "island-lane-success-behavioral",
    "island-lane-byte-correct",
}


def rows() -> list[dict]:
    found = []
    for line in OUTCOMES.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        project = row.get("project")
        if not project or project.startswith("(probe)"):
            continue
        row["result"] = row.get("outcome") or row.get("verdict") or "?"
        row["normalized_project"] = project.rsplit("/", 1)[-1].lower()
        found.append(row)
    return found


def main() -> None:
    found = rows()
    projects: dict[str, set[str]] = defaultdict(set)
    events = Counter()
    for row in found:
        result = row["result"]
        events[result] += 1
        projects[row["normalized_project"]].add(result)
    behavioral = sorted(name for name, results in projects.items() if results & BEHAVIORAL_RESULTS)
    strict = sorted(name for name, results in projects.items() if "behavioral-pass" in results)
    payload = {
        "source": "metrics/spike-outcomes.jsonl",
        "normalization": "owner/name rows are counted as their bare project name; synthetic probe rows are excluded",
        "behavioral_results": sorted(BEHAVIORAL_RESULTS),
        "events": len(found),
        "event_counts": dict(sorted(events.items())),
        "distinct_projects": len(projects),
        "behavioral_validation_projects": len(behavioral),
        "behavioral_validation_project_names": behavioral,
        "strict_behavioral_pass_projects": len(strict),
    }
    DESTINATION.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
