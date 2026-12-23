"""Re-grade only patched Bao-Bot frames, re-encode v5 MP4, and rebuild contact sheet."""
import subprocess
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, "antigravity_studio_v5")
import assemble_v5 as a

patched = list(range(1411, 1589)) + list(range(1919, 2114))
for idx, n in enumerate(patched, 1):
    src = a.WORK / f"frame_{n:04d}.jpg"
    if src.exists():
        a.grade_frame(Image.open(src).convert("RGB")).save(a.GRADED / src.name, quality=94)
print(f"Re-graded {len(patched)} Bao-Bot frames")

b1_end = a.BEATS["beats"][0]["end"]
b1_mid = round(b1_end * 0.52, 2)
caps_esc = (a.AUD / "v5_caps.ass").resolve().as_posix().replace(":", r"\:")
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
        "-i", str(a.GRADED / "frame_%04d.jpg"),
        "-i", str(a.AUD / "v5_vo.mp3"),
        "-i", str(a.BADGE_DIR / "badge_90k.png"),
        "-i", str(a.BADGE_DIR / "badge_14.png"),
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
        str(a.OUT_MP4),
    ],
    check=True,
)

sheet = Image.new("RGB", (4 * 360, 3 * 640), (16, 16, 20))
for i, b in enumerate(a.BEATS["beats"][:12]):
    t = b["start"] + b["duration"] * 0.50
    jpg = a.CHECK / f"shot_{i+1:02d}_{b['id']}.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t:.2f}", "-i", str(a.OUT_MP4), "-frames:v", "1", "-q:v", "2", str(jpg)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    sheet.paste(Image.open(jpg).convert("RGB").resize((360, 640), Image.LANCZOS), ((i % 4) * 360, (i // 4) * 640))
sheet.save("export/antigravity_v5_contact_sheet.jpg", quality=92)
print("PATCHED V5 COMPLETE")
