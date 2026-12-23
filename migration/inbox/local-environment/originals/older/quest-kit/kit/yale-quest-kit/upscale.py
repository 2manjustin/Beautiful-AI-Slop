#!/usr/bin/env python3
"""
upscale.py - make a video bigger (higher resolution) with ffmpeg.

Examples
  python upscale.py video.mp4                      # -> video_1080p.mp4
  python upscale.py video.mp4 --size 4k            # -> video_4k.mp4 (3840x2160)
  python upscale.py video.mp4 --size 4k --best     # slower encode, best quality
  python upscale.py video.mp4 --vertical           # 9:16 for TikTok/Reels/Shorts
  python upscale.py video.mp4 --size 4k --ai       # AI upscale (needs realesrgan-ncnn-vulkan)

Sizes: 1080p (1920x1080), 1440p (2560x1440), 4k (3840x2160).
With --vertical the same sizes are flipped (1080x1920, etc.) and the video
sits on a blurred copy of itself, so nothing is cropped.

Requires: ffmpeg + ffprobe on PATH. Python 3.8+. No pip packages.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SIZES = {
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "1440p": (2560, 1440),
    "4k": (3840, 2160),
}


def run(cmd):
    print("  $ " + " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True)


def need(tool):
    if shutil.which(tool) is None:
        sys.exit(f"ERROR: '{tool}' was not found on PATH. Install it first "
                 f"(ffmpeg: https://ffmpeg.org/download.html).")


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True, capture_output=True, text=True).stdout
    info = json.loads(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    num, den = v.get("avg_frame_rate", "24/1").split("/")
    fps = float(num) / float(den) if float(den) else 24.0
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": fps,
            "fps_str": v.get("avg_frame_rate", "24/1"), "has_audio": has_audio,
            "duration": float(info["format"].get("duration", 0))}


def target_size(size, vertical):
    w, h = SIZES[size]
    return (h, w) if vertical else (w, h)


def video_filter(tw, th, vertical, sharpen=True):
    """Build the ffmpeg filter that scales to exactly tw x th without stretching."""
    sharp = ",unsharp=5:5:0.6:5:5:0.0" if sharpen else ""
    if not vertical:
        # Fit inside the frame, pad any leftover (no stretching, no cropping).
        return (f"scale={tw}:{th}:force_original_aspect_ratio=decrease:flags=lanczos{sharp},"
                f"pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,format=yuv420p")
    # Vertical: blurred, zoomed copy behind; sharp full video centered on top.
    return (f"split=2[bg][fg];"
            f"[bg]scale={tw}:{th}:force_original_aspect_ratio=increase:flags=bicubic,"
            f"crop={tw}:{th},gblur=sigma=40,eq=brightness=-0.08[bgb];"
            f"[fg]scale={tw}:-2:flags=lanczos{sharp}[fgs];"
            f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p")


def encode_args(best, fps_str):
    preset = "slow" if best else "veryfast"
    crf = "16" if best else "18"
    return ["-c:v", "libx264", "-preset", preset, "-crf", crf, "-r", fps_str,
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
            "-color_trc", "bt709", "-movflags", "+faststart"]


def ai_upscale_frames(src, info, workdir, scale):
    """Upscale every frame with Real-ESRGAN (anime/cartoon model) and rebuild a silent video."""
    exe = shutil.which("realesrgan-ncnn-vulkan")
    if not exe:
        sys.exit("ERROR: --ai needs 'realesrgan-ncnn-vulkan' on PATH.\n"
                 "Download: https://github.com/xinntao/Real-ESRGAN/releases "
                 "(the *-ncnn-vulkan zip for your OS). Or run without --ai.")
    frames_in = workdir / "in"
    frames_out = workdir / "out"
    frames_in.mkdir()
    frames_out.mkdir()
    run(["ffmpeg", "-v", "error", "-i", src, "-vsync", "0", frames_in / "f_%06d.png"])
    run([exe, "-i", frames_in, "-o", frames_out, "-n", "realesr-animevideov3",
         "-s", str(scale), "-f", "png"])
    silent = workdir / "ai_upscaled.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-framerate", info["fps_str"],
         "-i", frames_out / "f_%06d.png", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "14", "-pix_fmt", "yuv420p", silent])
    return silent


def upscale(src, out=None, size="1080p", vertical=False, best=False, ai=False, quiet=False):
    need("ffmpeg")
    need("ffprobe")
    src = Path(src)
    if not src.exists():
        sys.exit(f"ERROR: input not found: {src}")
    info = probe(src)
    tw, th = target_size(size, vertical)
    if out is None:
        tag = size + ("_vertical" if vertical else "") + ("_ai" if ai else "")
        out = src.with_name(f"{src.stem}_{tag}.mp4")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not quiet:
        print(f"Input : {src.name}  {info['w']}x{info['h']} @ {info['fps']:.2f}fps, "
              f"{info['duration']:.1f}s, audio={'yes' if info['has_audio'] else 'no'}")
        print(f"Output: {out}  {tw}x{th}" + ("  (AI upscale)" if ai else ""))

    with tempfile.TemporaryDirectory() as tmp:
        video_in = src
        if ai:
            factor = max(2, min(4, -(-max(tw, th) // max(info["w"], info["h"]))))  # ceil, 2..4
            video_in = ai_upscale_frames(src, info, Path(tmp), factor)

        cmd = ["ffmpeg", "-v", "error", "-stats", "-y", "-i", video_in]
        if ai:
            cmd += ["-i", src]  # take audio from the original
        vf = video_filter(tw, th, vertical, sharpen=not ai)
        cmd += ["-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]"]
        if info["has_audio"]:
            cmd += ["-map", "1:a:0" if ai else "0:a:0", "-c:a", "aac", "-b:a", "192k"]
        cmd += encode_args(best, info["fps_str"]) + [out]
        run(cmd)

    if not quiet:
        o = probe(out)
        print(f"Done  : {out}  {o['w']}x{o['h']}, {o['duration']:.1f}s")
    return out


def main():
    p = argparse.ArgumentParser(description="Make a video bigger (upscale) with ffmpeg.")
    p.add_argument("input", help="input video file")
    p.add_argument("-o", "--out", help="output file (default: <input>_<size>.mp4)")
    p.add_argument("--size", choices=list(SIZES), default="1080p",
                   help="target resolution (default 1080p)")
    p.add_argument("--vertical", action="store_true",
                   help="make a 9:16 vertical version (TikTok/Reels/Shorts)")
    p.add_argument("--best", action="store_true",
                   help="slower encode with the highest quality")
    p.add_argument("--ai", action="store_true",
                   help="AI upscale with Real-ESRGAN (adds real detail; needs realesrgan-ncnn-vulkan)")
    a = p.parse_args()
    upscale(a.input, a.out, a.size, a.vertical, a.best, a.ai)


if __name__ == "__main__":
    main()
