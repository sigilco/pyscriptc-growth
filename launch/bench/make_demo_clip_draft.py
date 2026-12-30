"""Render the owner-review draft of the 15-second yt-dlp launch clip.

The comparison cells are read from the measured comparison JSON. The default
command/output cells come from the e6e48403 artifact; regenerate them against
the exact v0.13.2 artifact before posting.
"""

from __future__ import annotations

import argparse
import html
import json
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

# Exact yt-dlp compile spelling published in launch/comparison-table.md for
# the measured e6e48403 artifact.
DEFAULT_COMPILE_LINES = [
    "$ python -m pyscriptc compile vtree --force-island --skip-check \\",
    "    --emit bin --embed-python bundle --onefile --strip-runtime \\",
    "    --no-host-deps --bundle-exclude hypothesis --bundle-exclude mypy \\",
    "    --bundle-exclude ziglang --bundle-exclude pyrefly \\",
    "    --bundle-exclude wcwidth --bundle-exclude requests -o OUT",
]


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
<text x="900" y="73" fill="{MUTED}" class="foot" xml:space="preserve">github.com/sigilco/pyscriptc</text>
{chr(10).join(body)}
<text x="72" y="654" fill="{MUTED}" class="foot" xml:space="preserve">{html.escape(footer)}</text>
</svg>'''


def build_slides(args: argparse.Namespace, measured: dict) -> list[tuple[str, list[tuple[str, str]], str]]:
    psc = measured["yt-dlp"]["pyscriptc"]
    pinst = measured["yt-dlp"]["pyinstaller"]
    artifact = args.artifact_label
    ls_line = args.ls_output or f"-rwxr-xr-x 1 owner owner {psc['size_mb']:.0f}M {artifact}"
    compile_footer = "exact compile spelling used for the measured artifact" if args.final else "actual compile stdout from the measured tree; final clip should use the v0.13.2 spelling"
    final_footer = "measured launch evidence" if args.final else "draft for owner review; regenerate against v0.13.2 before posting"
    return [
        (
            "compile yt-dlp into one file",
            [(GREEN, line) for line in args.compile_line] + [(TEXT, artifact)],
            compile_footer,
        ),
        (
            "the artifact is one file",
            [
                (GREEN, f"$ ls -lh {artifact}"),
                (TEXT, ls_line),
                (MUTED, "no Python installation needed on the target"),
            ],
            f"{psc['size_mb']:.2f} MB is the measured artifact size",
        ),
        (
            "it runs the real program",
            [
                (GREEN, f"$ ./{artifact} --version"),
                (TEXT, args.version_output),
                (MUTED, "yt-dlp extraction and a direct mp4 download were byte-exact in validation"),
            ],
            "behavioral evidence: spikes/yt-dlp/one-pager.md",
        ),
        (
            "warm starts avoid the unpacking tax",
            [
                (TEXT, "warm start median, yt-dlp"),
                (BLUE, f"pyscriptc    {psc['warm_median_ms']:.1f} ms"),
                (YELLOW, f"PyInstaller  {pinst['warm_median_ms']:.1f} ms"),
            ],
            "median of 20 warm runs on the same machine and hour",
        ),
        (
            "no fresh tempdir unpack per launch",
            [
                (TEXT, "files created in /tmp per launch"),
                (BLUE, f"pyscriptc    {psc['tmp_writes_help']}"),
                (YELLOW, f"PyInstaller {pinst['tmp_writes_help']:2d}"),
                (MUTED, "size/RSS/first-cold losses are reported in the full table"),
            ],
            final_footer,
        ),
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--comparison-json", type=Path, default=ROOT / "comparison-raw.json")
    parser.add_argument("--compile-line", action="append", help="one displayed compile command line; repeat for wrapped lines")
    parser.add_argument("--artifact-label", default="OUT.onefile")
    parser.add_argument("--ls-output", help="exact displayed ls output line")
    parser.add_argument("--version-output", default="2026.12.12")
    parser.add_argument("--output-prefix", default="yt-dlp-demo-draft")
    parser.add_argument("--final", action="store_true", help="remove owner-review draft wording")
    args = parser.parse_args()
    if args.compile_line is None:
        args.compile_line = DEFAULT_COMPILE_LINES
    return args


def main() -> int:
    args = parse_args()
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if chrome is None and Path("/home/ubuntu/.local/bin/google-chrome").exists():
        chrome = "/home/ubuntu/.local/bin/google-chrome"
    if not chrome or not shutil.which("ffmpeg"):
        print("error: need Chrome/Chromium and ffmpeg", file=sys.stderr)
        return 1
    measured = json.loads(args.comparison_json.read_text(encoding="utf-8"))
    slides = build_slides(args, measured)
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for index, (title, lines, footer) in enumerate(slides):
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
        mp4 = OUT / f"{args.output_prefix}.mp4"
        webp = OUT / f"{args.output_prefix}.webp"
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
