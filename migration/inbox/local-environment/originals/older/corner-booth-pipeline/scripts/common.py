"""Shared paths and helpers for the Corner Booth to Yale pipeline."""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Load KEY=value lines from ROOT/.env into os.environ (real env vars win)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv(ROOT / ".env")
CONFIG = ROOT / "config"
ASSETS = ROOT / "assets"
CLIPS = ASSETS / "clips"
VOICEOVER = ASSETS / "voiceover"
SFX = ASSETS / "sfx"
REFERENCE = ASSETS / "reference"
OUTPUT = ROOT / "output"

FORMATS = {
    "horizontal": (1920, 1080),
    "vertical": (1080, 1920),
}
# Whole pipeline runs at 24 fps: the reference is 24 fps and the Wan 2.2 pipeline delivers
# 24 fps RIFE-interpolated clips, so every source frame maps 1:1 to an output frame
# (no pulldown cadence). All HUD / caption / audio timing is in seconds, not frames.
FPS = 24
# enhance_clips.py output version; enhanced copies with an older (or missing) sidecar are
# ignored so stale 30 fps minterpolate renders never reach the timeline.
ENHANCE_VERSION = 2
# Footage-only folders that must never be picked up as takes.
EXCLUDED_CLIP_DIRS = {"_old_story", "enhanced", "keyframes"}

# Visual identity sampled from the reference clip.
PALETTE = {
    "hud_cyan": (120, 235, 255),
    "hud_cyan_dim": (40, 150, 190),
    "hud_panel": (8, 30, 48),
    "lantern_red": (226, 48, 36),
    "booth_red": (150, 22, 24),
    "navy": (24, 38, 92),
    "gold": (255, 205, 90),
    "stamina_green": (90, 235, 120),
    "warn_red": (255, 70, 70),
    "white": (245, 248, 255),
}

FONTS = {
    "hud": r"C:\Windows\Fonts\bahnschrift.ttf",      # variable DIN-style; use bold via size/weight
    "caption": r"C:\Windows\Fonts\seguibl.ttf",      # Segoe UI Black
    "impact": r"C:\Windows\Fonts\impact.ttf",
}


def _find_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    pattern = os.path.expandvars(
        rf"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\**\bin\{name}.exe"
    )
    hits = glob.glob(pattern, recursive=True)
    if hits:
        return hits[0]
    raise FileNotFoundError(f"{name} not found; install FFmpeg (winget install Gyan.FFmpeg)")


FFMPEG = os.environ.get("FFMPEG") or _find_tool("ffmpeg")
FFPROBE = os.environ.get("FFPROBE") or _find_tool("ffprobe")


def probe_duration(path: str | Path) -> float:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def load_episode(part: int | str) -> dict:
    path = CONFIG / f"part{part}.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def episode_parts() -> list[int]:
    with open(CONFIG / "episodes.json", encoding="utf-8") as f:
        return [e["part"] for e in json.load(f)["episodes"]]


def parse_range(rng: str) -> tuple[float, float]:
    a, b = rng.rstrip("s").split("-")
    return float(a), float(b)


def clip_sources(clip_id: str) -> list[Path]:
    """All generated takes for a clip: {id}.mp4 then {id}__alt1.mp4, __alt2...

    If none have been generated yet, returns the stopgap cut in
    assets/clips/fallback/{id}.mp4 (assembled from real footage) when present.
    """
    main = CLIPS / f"{clip_id}.mp4"
    alts = sorted(CLIPS.glob(f"{clip_id}__alt*.mp4"))
    takes = ([main] if main.exists() else []) + alts
    if not takes:
        fallback = CLIPS / "fallback" / f"{clip_id}.mp4"
        takes = [fallback] if fallback.exists() else []
    return [_enhanced(p) for p in takes]


def enhanced_path(src: Path) -> Path:
    return CLIPS / "enhanced" / src.relative_to(CLIPS)


def sidecar_path(enh: Path) -> Path:
    return enh.with_suffix(".json")


def clip_meta(path: Path) -> dict:
    """Enhance sidecar for an enhanced clip ({} for anything else)."""
    sc = sidecar_path(Path(path))
    if sc.exists():
        try:
            return json.loads(sc.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return {}
    return {}


def _enhanced(src: Path) -> Path:
    """Prefer the scaled / re-timed copy from scripts/enhance_clips.py when it is current
    (same or newer than the source and written by the current enhance version)."""
    enh = enhanced_path(src)
    if (enh.exists() and enh.stat().st_mtime >= src.stat().st_mtime
            and int(clip_meta(enh).get("version", 0)) >= ENHANCE_VERSION):
        return enh
    return src


def video_info(path: str | Path) -> dict:
    """{w, h, fps, frames, duration} of the first video stream."""
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    j = json.loads(out)
    st = (j.get("streams") or [{}])[0]
    n, _, d = str(st.get("r_frame_rate", "0/1")).partition("/")
    fps = float(n) / float(d or 1) if float(d or 1) else 0.0
    try:
        frames = int(st.get("nb_frames"))
    except (TypeError, ValueError):
        frames = 0
    return {"w": int(st.get("width", 0)), "h": int(st.get("height", 0)), "fps": fps,
            "frames": frames, "duration": float(j.get("format", {}).get("duration", 0) or 0)}


def interp_filter(fps: int = FPS) -> str:
    """Frame-rate conversion used when a source is not already at `fps` (16 fps i2v clips,
    0.85x slowdowns): linear frame blending. Chosen over minterpolate (motion-compensated
    interpolation tears hands/props into blocks on this footage) and over plain fps=
    (repeats every 3rd frame -> 2:1 judder). See enhance_clips.py docstring."""
    return f"framerate=fps={fps}"
