"""Apply cinema lantern-bloom + warm tungsten S-curve + soft vignette post-grade (inspired by Claude Pro's director.py),
encode final 1080x1920 30fps MP4 with 6-voice audio & Whisper captions, and build a 6-panel contact sheet!
"""

import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

RAW = Path("export/_work/antigravity_studio_v2")
GRADED = RAW / "graded"
OUT = Path("export/antigravity_studio_v2.mp4")


def post_grade_frame(src: Path, dst: Path) -> None:
    im = Image.open(src).convert("RGB")
    a = np.asarray(im, dtype=np.float32) / 255.0
    h, w, _ = a.shape
    lum = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    hi = np.clip((lum - 0.78) / 0.22, 0.0, 1.0)[..., None] * a
    hi_im = Image.fromarray((hi * 255.0).astype(np.uint8))
    b1 = np.asarray(hi_im.filter(ImageFilter.GaussianBlur(max(2.0, w * 0.012))), dtype=np.float32) / 255.0
    b2 = np.asarray(hi_im.filter(ImageFilter.GaussianBlur(max(4.0, w * 0.036))), dtype=np.float32) / 255.0
    a = a + 0.15 * b1 + 0.11 * b2 * np.array([1.0, 0.76, 0.54], dtype=np.float32)
    a = np.clip(a, 0.0, 1.0)
    # Mild cinema contrast S-curve
    a = a + 0.28 * (a - a * a) * (2.0 * a - 1.0)
    # Soft radial vignette
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w * 0.5) / (w * 0.5)) ** 2 + ((yy - h * 0.5) / (h * 0.5)) ** 2) / math.sqrt(2.0)
    vig = 1.0 - 0.28 * np.clip(r - 0.36, 0.0, 1.0) ** 1.6 / (0.64 ** 1.6)
    a = np.clip(a * vig[..., None], 0.0, 1.0)
    Image.fromarray((a * 255.0 + 0.5).astype(np.uint8)).save(dst, quality=94)


def main():
    GRADED.mkdir(parents=True, exist_ok=True)
    frames = sorted(RAW.glob("frame_*.jpg"))
    print(f"[1/3] Applying lantern-bloom + S-curve + vignette to {len(frames)} frames...")
    for idx, src in enumerate(frames, 1):
        post_grade_frame(src, GRADED / src.name)
        if idx % 200 == 0 or idx == len(frames):
            print(f"  graded {idx}/{len(frames)}")

    print("[2/3] Encoding 1080x1920 30fps MP4 with 6-voice audio & Whisper pop-in captions...")
    ass = Path("antigravity_studio_v2/audio/v2_caps.ass").resolve().as_posix().replace(":", r"\:")
    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "30",
            "-i", str(GRADED / "frame_%04d.jpg"),
            "-i", "antigravity_studio_v2/audio/v2_vo.mp3",
            "-vf", f"scale=1080:1920:flags=lanczos,ass='{ass}'",
            "-map", "0:v:0", "-map", "1:a:0", "-shortest",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", str(OUT), "-loglevel", "error",
        ],
        check=True,
    )

    print("[3/3] Extracting 6 hero shots & building contact sheet...")
    beats = json.loads(Path("antigravity_studio_v2/audio/beats.json").read_text(encoding="utf-8"))["beats"]
    chk = Path("export/_analysis/ag_v2_check")
    chk.mkdir(parents=True, exist_ok=True)
    imgs = []
    for i, b in enumerate(beats):
        mid = b["start"] + b["duration"] * 0.55
        fp = chk / f"shot_{i+1}_{b['id']}.jpg"
        subprocess.run(["ffmpeg", "-y", "-ss", f"{mid:.2f}", "-i", str(OUT), "-vframes", "1", str(fp), "-loglevel", "error"], check=True)
        imgs.append(Image.open(fp).resize((360, 640)))

    # 3x2 grid contact sheet
    sheet = Image.new("RGB", (360 * 3, 640 * 2), (16, 12, 10))
    for i, im in enumerate(imgs):
        sheet.paste(im, ((i % 3) * 360, (i // 3) * 640))
    sheet.save("export/antigravity_v2_contact_sheet.jpg", quality=92)
    print(f"DONE: {OUT} + export/antigravity_v2_contact_sheet.jpg")


if __name__ == "__main__":
    main()
