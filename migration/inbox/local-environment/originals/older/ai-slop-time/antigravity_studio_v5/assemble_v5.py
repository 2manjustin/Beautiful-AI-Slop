"""Antigravity Studio v5 — Bloom/S-Curve Post-Grade + 24fps Encode + 12-Shot Contact Sheet."""

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORK = Path("export/_work/antigravity_studio_v5")
GRADED = WORK / "graded"
GRADED.mkdir(parents=True, exist_ok=True)
CHECK = Path("export/_analysis/ag_v5_check")
CHECK.mkdir(parents=True, exist_ok=True)
AUD = Path("antigravity_studio_v5/audio")
BADGE_DIR = Path("antigravity_studio_v5/badges")
BADGE_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = Path("export/antigravity_studio_v5.mp4")

BEATS = json.loads((AUD / "beats.json").read_text(encoding="utf-8"))
FRAMES = sorted(WORK.glob("frame_*.jpg"))
N = len(FRAMES)


def get_font(size: int):
    for p in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_badges():
    specs = [
        ("badge_90k.png", "YALE TUITION", "$90,000 / YR", (206, 40, 46, 236)),
        ("badge_14.png", "SHOP REVENUE", "$14 / TUE", (24, 148, 72, 236)),
    ]
    for fname, sub, big, bg in specs:
        W, H = 520, 152
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([6, 6, W - 6, H - 6], radius=22, fill=bg, outline=(255, 228, 128, 255), width=7)
        d.text((30, 18), sub, font=get_font(30), fill=(255, 244, 210, 255))
        d.text((30, 58), big, font=get_font(56), fill=(255, 255, 255, 255))
        img.save(BADGE_DIR / fname)


def grade_frame(img: Image.Image) -> Image.Image:
    arr = np.asarray(img, dtype=np.float32) / 255.0
    lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    mask = np.clip((lum - 0.78) / 0.22, 0.0, 1.0)[..., None]
    bright = (arr * mask * 255.0).astype(np.uint8)
    b1 = np.asarray(Image.fromarray(bright).filter(ImageFilter.GaussianBlur(radius=9)), dtype=np.float32) / 255.0
    b2 = np.asarray(Image.fromarray(bright).filter(ImageFilter.GaussianBlur(radius=22)), dtype=np.float32) / 255.0
    bloom = 0.16 * b1 + 0.12 * b2 * np.array([1.0, 0.74, 0.52], dtype=np.float32)
    out = np.clip(arr + bloom, 0.0, 1.0)
    out = np.clip((out - 0.5) * 1.09 + 0.5, 0.0, 1.0)
    h, w, _ = out.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx / w - 0.5) * 2.0) ** 2 + ((yy / h - 0.5) * 2.0) ** 2
    vig = np.clip(1.0 - 0.13 * np.clip(r2 - 0.25, 0.0, 2.0), 0.78, 1.0)[..., None]
    return Image.fromarray((np.clip(out * vig, 0.0, 1.0) * 255.0).astype(np.uint8))


def main():
    assert N > 0, "No frames found!"
    make_badges()
    print(f"[1/3] Post-grading {N} frames...")
    for idx, f in enumerate(FRAMES, 1):
        grade_frame(Image.open(f).convert("RGB")).save(GRADED / f.name, quality=94)
        if idx % 300 == 0 or idx == N:
            print(f"  graded {idx}/{N}")

    print("[2/3] Encoding 1080x1920 24fps MP4 with realistic voices, SFX & clean captions...")
    b1_end = BEATS["beats"][0]["end"]
    b1_mid = round(b1_end * 0.52, 2)
    caps_esc = (AUD / "v5_caps.ass").resolve().as_posix().replace(":", r"\:")
    fc = (
        f"[0:v]scale=1080:1920:flags=lanczos[bg];"
        f"[bg][2:v]overlay=x=50:y=80:enable='between(t,0.15,{b1_mid})'[v1];"
        f"[v1][3:v]overlay=x=50:y=80:enable='between(t,{b1_mid},{b1_end})'[v2];"
        f"[v2]subtitles='{caps_esc}'[vout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-framerate", "24",
            "-i", str(GRADED / "frame_%04d.jpg"),
            "-i", str(AUD / "v5_vo.mp3"),
            "-i", str(BADGE_DIR / "badge_90k.png"),
            "-i", str(BADGE_DIR / "badge_14.png"),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            str(OUT_MP4),
        ],
        check=True,
    )

    print("[3/3] Extracting 12 hero shots & building 4x3 contact sheet...")
    sel = BEATS["beats"][:12]
    sheet = Image.new("RGB", (4 * 360, 3 * 640), (16, 16, 20))
    for i, b in enumerate(sel):
        t = b["start"] + b["duration"] * 0.50
        jpg = CHECK / f"shot_{i+1:02d}_{b['id']}.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(OUT_MP4), "-frames:v", "1", "-q:v", "2", str(jpg)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        tile = Image.open(jpg).convert("RGB").resize((360, 640), Image.LANCZOS)
        sheet.paste(tile, ((i % 4) * 360, (i // 4) * 640))
    sheet.save("export/antigravity_v5_contact_sheet.jpg", quality=92)
    print(f"DONE: {OUT_MP4} + export/antigravity_v5_contact_sheet.jpg")


if __name__ == "__main__":
    main()
