"""Generate raw visual clips for each shot in config/partN.json.

Continuity strategy (image-to-video keyframe chaining):
  * Every clip starts from a keyframe PNG: a reference frame from the verified
    Clip 1 (assets/reference/ref_*.png) or the LAST frame of an earlier take
    ("prev" / "<clip_id>" / "<clip_id>__alt1"), so the character, booth, banner and
    lantern lighting carry over from shot to shot.
  * Prompts are visuals-only and pass the sanitization rules in sanitize_prompt().

Providers (first available wins, or force with --provider):
  veo     GEMINI_API_KEY        Google Veo via the Gemini API (set VEO_MODEL to override)
  runway  RUNWAYML_API_SECRET   Runway gen4_turbo image-to-video
  fal     FAL_KEY               Kling 2.1 image-to-video on fal.ai
  wan     (no key; HF_TOKEN optional for more quota)  Wan 2.2 I2V Hugging Face Space

Usage:
  python scripts/generate_clips.py --parts 1 [--only p1_c3] [--force] [--provider wan]
"""
from __future__ import annotations

import argparse
import base64
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CLIPS, FFMPEG, REFERENCE, ROOT, load_episode, episode_parts  # noqa: E402

KEYFRAMES = CLIPS / "keyframes"

BANNED = {
    r"\bblocky\b": "stylized low-poly",
    r"\bminecraft\b|\broblox\b|\blego\b": "stylized low-poly",
    r"\bhigh[- ]school\b": "",
    r"\bstudents?\b": "young adult character",
    r"\bclassmates?\b": "young adults",
    r"\bAP [A-Z][a-z]+\b": "notebooks",
    r"\btextbooks?\b": "thick hardcover books",
    r"\byale\b": "",
    r"\bivy league\b": "",
    r"\bcollege pennant\b": "navy blue triangular wall banner",
    r"\bpennant\b": "triangular wall banner",
    r"\b\d+\s*seconds? long\b": "",
}

NEGATIVE = ("text, subtitles, watermark, logo, letters, blurry, low quality, distorted face, "
            "extra fingers, deformed hands, static frame, jittery motion, flicker")

MOTION_SUFFIX = "smooth cinematic camera motion, consistent character, high detail"


def sanitize_prompt(prompt: str, style_prefix: str) -> str:
    p = prompt
    for pat, rep in BANNED.items():
        p = re.sub(pat, rep, p, flags=re.IGNORECASE)
    p = re.sub(r"\s{2,}", " ", p).strip(" ,")
    if not p.lower().startswith(style_prefix.lower().rstrip(",")):
        p = f"{style_prefix} {p}"
    return f"{p}, {MOTION_SUFFIX}"


# ---------------------------------------------------------------- keyframes
def last_frame(video: Path, out_png: Path) -> Path:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-sseof", "-0.15", "-i", str(video),
                    "-frames:v", "1", "-update", "1", str(out_png)], check=True)
    return out_png


def resolve_init(init: str | None, prev_take: Path | None) -> Path:
    init = init or "ref_frame"
    if init.startswith("ref_"):
        return REFERENCE / f"{init}.png"
    if init.startswith("kf_"):  # custom keyframe made by scripts/make_keyframes.py
        kf = ROOT / "assets" / "keyframes" / f"{init}.png"
        if kf.exists():
            return kf
        print(f"  ! keyframe {init} not generated yet, using ref_frame.png")
        return REFERENCE / "ref_frame.png"
    if init == "prev":
        if prev_take is None:
            return REFERENCE / "ref_frame.png"
        return last_frame(prev_take, KEYFRAMES / f"{prev_take.stem}_last.png")
    take = CLIPS / f"{init}.mp4"
    if take.exists():
        return last_frame(take, KEYFRAMES / f"{init}_last.png")
    cand = ROOT / init
    if cand.exists():
        return cand
    print(f"  ! init '{init}' not available yet, using ref_frame.png")
    return REFERENCE / "ref_frame.png"


def _data_uri(png: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode()


def _download(url: str, dest: Path, headers: dict | None = None) -> None:
    with requests.get(url, headers=headers or {}, stream=True, timeout=300) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)


# ---------------------------------------------------------------- providers
def gen_wan(prompt: str, image: Path, dest: Path, seconds: float) -> None:
    from gradio_client import Client, handle_file
    space = os.environ.get("WAN_SPACE", "zerogpu-aoti/wan2-2-fp8da-aoti-faster")
    kw = {"hf_token": os.environ["HF_TOKEN"]} if os.environ.get("HF_TOKEN") else {}
    client = Client(space, verbose=False, **kw)
    vid, _seed = client.predict(handle_file(str(image)), prompt, 6, NEGATIVE,
                                min(seconds, 5.0), 1, 1, 42, True, api_name="/generate_video")
    src = vid if isinstance(vid, str) else vid["video"]
    shutil.copy(src, dest)


def gen_ltx(prompt: str, image: Path, dest: Path, seconds: float) -> None:
    """LTX-Video distilled Space: lighter on ZeroGPU quota than Wan, slightly softer."""
    from gradio_client import Client, handle_file
    kw = {"hf_token": os.environ["HF_TOKEN"]} if os.environ.get("HF_TOKEN") else {}
    client = Client(os.environ.get("LTX_SPACE", "Lightricks/ltx-video-distilled"), verbose=False, **kw)
    vid, _seed = client.predict(prompt, NEGATIVE, handle_file(str(image)), None, 480, 832,
                                "image-to-video", min(seconds, 5.0), 9, 42, True, 1, True,
                                api_name="/image_to_video")
    shutil.copy(vid["video"] if isinstance(vid, dict) else vid, dest)


def gen_runway(prompt: str, image: Path, dest: Path, seconds: float) -> None:
    base = "https://api.dev.runwayml.com/v1"
    h = {"Authorization": f"Bearer {os.environ['RUNWAYML_API_SECRET']}",
         "X-Runway-Version": "2024-11-06"}
    r = requests.post(f"{base}/image_to_video", headers=h, timeout=60, json={
        "model": os.environ.get("RUNWAY_MODEL", "gen4_turbo"), "promptImage": _data_uri(image),
        "promptText": prompt[:1000], "ratio": "1280:720", "duration": 5 if seconds <= 5 else 10})
    r.raise_for_status()
    task = r.json()["id"]
    while True:
        time.sleep(6)
        s = requests.get(f"{base}/tasks/{task}", headers=h, timeout=60).json()
        if s["status"] == "SUCCEEDED":
            return _download(s["output"][0], dest)
        if s["status"] in ("FAILED", "CANCELLED"):
            raise RuntimeError(f"runway: {s.get('failure')}")


def gen_fal(prompt: str, image: Path, dest: Path, seconds: float) -> None:
    model = os.environ.get("FAL_MODEL", "fal-ai/kling-video/v2.1/standard/image-to-video")
    h = {"Authorization": f"Key {os.environ['FAL_KEY']}"}
    r = requests.post(f"https://queue.fal.run/{model}", headers=h, timeout=60, json={
        "prompt": prompt, "image_url": _data_uri(image), "duration": "5",
        "negative_prompt": NEGATIVE})
    r.raise_for_status()
    job = r.json()
    while True:
        time.sleep(6)
        s = requests.get(job["status_url"], headers=h, timeout=60).json()
        if s["status"] == "COMPLETED":
            out = requests.get(job["response_url"], headers=h, timeout=60).json()
            return _download(out["video"]["url"], dest)
        if s["status"] in ("FAILED", "ERROR"):
            raise RuntimeError(f"fal: {s}")


def gen_veo(prompt: str, image: Path, dest: Path, seconds: float) -> None:
    base = "https://generativelanguage.googleapis.com/v1beta"
    key = os.environ["GEMINI_API_KEY"]
    model = os.environ.get("VEO_MODEL", "veo-3.0-generate-001")
    h = {"x-goog-api-key": key}
    body = {"instances": [{"prompt": prompt, "image": {
                "bytesBase64Encoded": base64.b64encode(image.read_bytes()).decode(),
                "mimeType": "image/png"}}],
            "parameters": {"aspectRatio": "16:9", "negativePrompt": NEGATIVE}}
    r = requests.post(f"{base}/models/{model}:predictLongRunning", headers=h, json=body, timeout=60)
    r.raise_for_status()
    op = r.json()["name"]
    while True:
        time.sleep(10)
        s = requests.get(f"{base}/{op}", headers=h, timeout=60).json()
        if s.get("done"):
            if "error" in s:
                raise RuntimeError(f"veo: {s['error']}")
            uri = s["response"]["generateVideoResponse"]["generatedSamples"][0]["video"]["uri"]
            return _download(uri, dest, headers=h)


PROVIDERS = {"veo": ("GEMINI_API_KEY", gen_veo), "runway": ("RUNWAYML_API_SECRET", gen_runway),
             "fal": ("FAL_KEY", gen_fal), "wan": (None, gen_wan), "ltx": (None, gen_ltx)}


def pick_provider(forced: str | None) -> str:
    if forced:
        return forced
    for name, (env, _) in PROVIDERS.items():
        if env is None or os.environ.get(env):
            return name
    return "wan"


# ---------------------------------------------------------------- main
NO_ALTS = False


def takes_for(clip: dict) -> list[tuple[str, str, str | None]]:
    """(take_id, prompt, init) for the main prompt and each alt prompt."""
    out = [(clip["id"], clip["video_prompt"], clip.get("init"))]
    if NO_ALTS:
        return out
    for i, alt in enumerate(clip.get("alt_prompts", []), 1):
        inits = clip.get("alt_inits", [])
        out.append((f"{clip['id']}__alt{i}", alt, inits[i - 1] if i - 1 < len(inits) else "prev"))
    return out


def run(parts: list[int], only: set[str], force: bool, provider: str, retries: int) -> int:
    CLIPS.mkdir(parents=True, exist_ok=True)
    gen = PROVIDERS[provider][1]
    failures = 0
    for part in parts:
        ep = load_episode(part)
        prev: Path | None = None
        for clip in ep["clips"]:
            if clip.get("source"):
                prev = ROOT / clip["source"]["path"]
                continue
            for take_id, raw_prompt, init in takes_for(clip):
                dest = CLIPS / f"{take_id}.mp4"
                if only and clip["id"] not in only and take_id not in only:
                    prev = dest if dest.exists() else prev
                    continue
                if dest.exists() and not force:
                    print(f"= {take_id} exists")
                    prev = dest
                    continue
                prompt = sanitize_prompt(raw_prompt, ep["style_prefix"])
                image = resolve_init(init, prev)
                print(f"> {take_id} [{provider}] init={image.name}\n  {prompt}")
                for attempt in range(1, retries + 1):
                    try:
                        t = time.time()
                        tmp = dest.with_suffix(".part.mp4")
                        gen(prompt, image, tmp, float(clip.get("clip_seconds", 5)))
                        tmp.replace(dest)
                        print(f"  ok in {time.time() - t:.0f}s -> {dest.name}")
                        break
                    except Exception as e:  # quota, network, moderation
                        msg = str(e)[:300]
                        print(f"  attempt {attempt} failed: {type(e).__name__}: {msg}")
                        if "quota" in msg.lower() or "exceeded" in msg.lower():
                            print("  ! GPU quota exhausted; set HF_TOKEN or a paid provider key and rerun.")
                            return failures + 1
                        time.sleep(15 * attempt)
                else:
                    failures += 1
                prev = dest if dest.exists() else prev
    return failures


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", type=int, nargs="*")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--provider", choices=list(PROVIDERS))
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--no-alts", action="store_true", help="main takes only (saves quota)")
    a = ap.parse_args()
    global NO_ALTS
    NO_ALTS = a.no_alts
    provider = pick_provider(a.provider)
    print(f"provider: {provider}")
    fails = run(a.parts or episode_parts(), set(a.only), a.force, provider, a.retries)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
