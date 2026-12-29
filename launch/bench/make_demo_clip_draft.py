"""Render the owner-review draft of the 15-second yt-dlp launch clip.

The transcript lines come from the measured e6e48403 comparison artifacts. This
is deliberately a draft: regenerate the command/output cells against the exact
v0.13.2 artifact before posting.
"""

from __future__ import annotations

import html
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "media"
W, H = 1280, 720
BG = "#101412"
PANEL = "#18201d"
TEXT = "#e7ebe8"
MUTED = "#91a19a"
GREEN = "#78d19a"
BLUE = "#82aaff"
YELLOW = "#e5c07b"


def svg_slide(title: str, lines: list[tuple[str, str]], footer: str) -> str:
    body = []
    y = 132
    for color, line in lines:
        escaped = html.escape(line)
        body.append(f'<text x="72" y="{y}" fill="{color}" class="mono" xml:space="preserve">{escaped}</text>')
        y += 43
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
.mono {{ font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 25px; }}
.title {{ font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 22px; font-weight: bold; }}
.foot {{ font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; font-size: 18px; }}
</style>
<rect width="{W}" height="{H}" fill="{BG}"/>
<rect x="36" y="34" width="1208" height="652" rx="20" fill="{PANEL}" stroke="#2b3933"/>
<circle cx="72" cy="66" r="7" fill="#ff5f57"/><circle cx="96" cy="66" r="7" fill="#febc2e"/><circle cx="120" cy="66" r="7" fill="#28c840"/>
<text x="150" y="73" fill="{MUTED}" class="title" xml:space="preserve">{html.escape(title)}</text>
{chr(10).join(body)}
<text x="72" y="654" fill="{MUTED}" class="foot" xml:space="preserve">{html.escape(footer)}</text>
</svg>'''


SLIDES = [
    (
        "compile yt-dlp into one file",
        [
            (GREEN, "$ python -m pyscriptc compile vtree --emit bin -o OUT \\"),
            (GREEN, "    --embed-python bundle --onefile --strip-runtime"),
            (TEXT, "OUT.onefile"),
        ],
        "actual compile stdout from the measured tree; final clip should use the v0.13.2 spelling",
    ),
    (
        "the artifact is one file",
        [
            (GREEN, "$ ls -lh OUT.onefile"),
            (TEXT, "-rwxr-xr-x 1 ubuntu ubuntu 22M OUT.onefile"),
            (MUTED, "no Python installation needed on the target"),
        ],
        "22M is the measured e6e48403 artifact size, rounded by ls",
    ),
    (
        "it runs the real program",
        [
            (GREEN, "$ ./OUT.onefile --version"),
            (TEXT, "2026.12.12"),
            (MUTED, "yt-dlp extraction and a direct mp4 download were byte-exact in validation"),
        ],
        "behavioral evidence: spikes/yt-dlp/one-pager.md",
    ),
    (
        "warm starts avoid the unpacking tax",
        [
            (TEXT, "warm start median, yt-dlp"),
            (BLUE, "pyscriptc    212.9 ms"),
            (YELLOW, "PyInstaller  354.0 ms"),
        ],
        "median of 20 warm runs on the same machine and hour",
    ),
    (
        "no fresh tempdir unpack per launch",
        [
            (TEXT, "files created in /tmp per launch"),
            (BLUE, "pyscriptc    0"),
            (YELLOW, "PyInstaller 52"),
            (MUTED, "size/RSS/first-cold losses are reported in the full table"),
        ],
        "draft for owner review; regenerate against v0.13.2 before posting",
    ),
]


def main() -> int:
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if chrome is None and Path("/home/ubuntu/.local/bin/google-chrome").exists():
        chrome = "/home/ubuntu/.local/bin/google-chrome"
    if not chrome or not shutil.which("ffmpeg"):
        print("error: need Chrome/Chromium and ffmpeg", file=sys.stderr)
        return 1
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for index, (title, lines, footer) in enumerate(SLIDES):
            svg = Path(tmp) / f"slide{index}.svg"
            png = Path(tmp) / f"slide{index}.png"
            svg.write_text(svg_slide(title, lines, footer), encoding="utf-8")
            subprocess.run(
                [
                    chrome,
                    "--headless",
                    "--disable-gpu",
                    "--no-sandbox",
                    f"--screenshot={png}",
                    "--window-size=1280,720",
                    svg.as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            paths.append(png)
        concat = Path(tmp) / "concat.txt"
        concat.write_text("".join(f"file '{path}'\nduration 3\n" for path in paths) + f"file '{paths[-1]}'\n", encoding="utf-8")
        mp4 = OUT / "yt-dlp-demo-draft.mp4"
        webp = OUT / "yt-dlp-demo-draft.webp"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-vf", "fps=15,format=yuv420p", "-c:v", "libx264", "-movflags", "+faststart", str(mp4)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-vf", "fps=15,scale=960:-2", "-c:v", "libwebp", "-lossless", "0", "-q:v", "62", "-loop", "0", str(webp)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    print(mp4)
    print(webp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
