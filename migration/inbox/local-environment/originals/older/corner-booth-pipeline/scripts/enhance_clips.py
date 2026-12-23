"""Smooth and upscale generated clips so they match the 24fps/720p reference.

Free i2v models return 832x480 @ 16 fps, which judders and looks soft next to the
reference. This motion-interpolates to 30 fps (ffmpeg minterpolate, motion-compensated),
upscales to 1280x720 with lanczos, and applies a light unsharp mask. Results go to
assets/clips/enhanced/ and common.clip_sources() prefers them automatically.

Usage: python scripts/enhance_clips.py [--force]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CLIPS, FFMPEG, FFPROBE  # noqa: E402

ENHANCED = CLIPS / "enhanced"
VF = ("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
      "scale=1280:720:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,format=yuv420p")


def fps_of(path: Path) -> float:
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "default=nw=1:nk=1", str(path)],
                         capture_output=True, text=True).stdout.strip()
    n, _, d = out.partition("/")
    return float(n) / float(d or 1)


def enhance(src: Path, force: bool) -> str:
    dest = ENHANCED / src.relative_to(CLIPS)
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime and not force:
        return f"= {dest.name}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    vf = VF if fps_of(src) < 24 else VF.split(",", 1)[1]
    tmp = dest.with_suffix(".tmp.mp4")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(src), "-vf", vf, "-an",
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", str(tmp)], check=True)
    tmp.replace(dest)
    return f"+ {dest.relative_to(CLIPS)}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    srcs = [p for p in CLIPS.rglob("*.mp4")
            if ENHANCED not in p.parents and not p.name.endswith(".part.mp4")]
    with ThreadPoolExecutor(4) as ex:
        for msg in ex.map(lambda p: enhance(p, a.force), srcs):
            print(msg)


if __name__ == "__main__":
    main()
