#!/usr/bin/env python3
"""dependency-manifest scan over queue entries: classify HARD (compiled-extension deps), CLEAN, or NOMANIFEST.

usage: GITHUB_PAT_PUBLIC=... python3 scan-deps.py <start_idx> <end_idx> > scan.log
reads ../project-queue.json entries with state=queued.
"""
import json, os, sys, base64, urllib.request, time

TOKEN = os.environ.get("GITHUB_PAT_PUBLIC", "")
HARD = {"cryptography", "numpy", "pandas", "scipy", "lxml", "pillow", "psycopg", "psycopg2", "uvloop", "orjson", "bcrypt", "pyqt", "pyside", "torch", "tensorflow", "opencv", "greenlet", "playwright", "pywin32", "duckdb", "pyarrow", "pydantic-core", "cffi", "regex", "watchfiles", "polars", "rpds-py", "markupsafe", "pyyaml-c", "sqlalchemy-c", "cryptography-", "grpcio", "protobuf-c", "aerospike", "python-ldap", "mysqlclient", "pyzmq", "netifaces", "scikit-learn", "numba", "cython", "fastavro", "msgpack", "pyaudio", "sqlite-vec", "tree-sitter", "yara", "python-magic", "shiboken"}

def gh(url):
    req = urllib.request.Request(url, headers={"Authorization": f"token {TOKEN}", "User-Agent": "scan"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())
    except Exception:
        return None

def fetch_text(repo, path):
    d = gh(f"https://api.github.com/repos/{repo}/contents/{path}")
    if not d or "content" not in d:
        return ""
    return base64.b64decode(d["content"]).decode("utf-8", "replace")

def scan_repo(repo):
    deps = set()
    found = False
    for path in ("requirements.txt", "pyproject.toml", "setup.py", "Pipfile"):
        txt = fetch_text(repo, path)
        if txt:
            found = True
            low = txt.lower()
            for h in HARD:
                base = h.rstrip("-c").rstrip("-")
                if base in low or h in low:
                    deps.add(base)
    return deps if deps else ("HARDLESS" if found else "NOMANIFEST")

def main():
    start, end = int(sys.argv[1]), int(sys.argv[2])
    here = os.path.dirname(os.path.abspath(__file__))
    q = json.load(open(os.path.join(here, "..", "project-queue.json")))
    items = q.get("projects", q.get("queue")) if isinstance(q, dict) else q
    queued = [p["repo"] for p in items if p.get("state") == "queued"]
    for repo in queued[start:end]:
        deps = scan_repo(repo)
        if deps == "NOMANIFEST":
            print(f"{repo:45s} NOMANIFEST", flush=True)
        elif deps == "HARDLESS":
            print(f"{repo:45s} CLEAN", flush=True)
        else:
            print(f"{repo:45s} HARD:{','.join(sorted(deps))[:60]}", flush=True)
        time.sleep(0.3)

main()
