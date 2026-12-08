#!/usr/bin/env python3
"""
Render a vertical short to MP4.

    python3 tools/shorts/render.py [out.mp4] [--fps 30]

How it works: the template exposes seek(t), so the animation is driven by a
frame counter rather than by the clock. Every run produces identical frames,
which means a short can be regenerated from source at any time instead of
being a video file nobody can edit.

Needs: playwright (chromium), ffmpeg with libx264.
"""

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "template.html"
W, H = 1080, 1920


def render(out_path: pathlib.Path, fps: int) -> None:
    if not TEMPLATE.exists():
        sys.exit(f"template not found: {TEMPLATE}")
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found on PATH")

    frames_dir = pathlib.Path(tempfile.mkdtemp(prefix="short-frames-"))

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            args=["--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1"],
        )
        page = browser.new_page(viewport={"width": W, "height": H})

        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)

        page.goto(TEMPLATE.as_uri())
        page.wait_for_function("window.__ready === true", timeout=20_000)
        if errors:
            sys.exit("template errors: " + "; ".join(errors[:3]))

        duration = page.evaluate("window.__dur")
        total = int(duration * fps)
        print(f"  {duration:g}s at {fps}fps = {total} frames")

        stage = page.locator("#stage")
        for i in range(total):
            t = i / fps
            page.evaluate("t => window.seek(t)", t)
            stage.screenshot(path=str(frames_dir / f"f{i:05d}.png"))
            if i % 60 == 0:
                print(f"    {i}/{total}", flush=True)

        browser.close()

    if errors:
        print("  warnings:", errors[:3])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", str(frames_dir / "f%05d.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "18",
        "-preset", "slow",
        # even dimensions and a sane GOP keep every platform happy
        "-vf", "scale=1080:1920:flags=lanczos",
        "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)
    shutil.rmtree(frames_dir, ignore_errors=True)

    size = out_path.stat().st_size
    print(f"  wrote {out_path}  ({size/1_000_000:.1f} MB)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default="out/short-checksum.mp4")
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()
    render(pathlib.Path(args.out), args.fps)


if __name__ == "__main__":
    main()
