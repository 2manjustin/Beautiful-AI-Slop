"""Grade only Shot 4 (416..587), re-encode MP4, and rebuild contact sheet."""

import json
import subprocess
from pathlib import Path
from PIL import Image
from assemble_v2 import post_grade_frame

raw = Path("export/_work/antigravity_studio_v2")
graded = raw / "graded"
for f in range(416, 588):
    post_grade_frame(raw / f"frame_{f:04d}.jpg", graded / f"frame_{f:04d}.jpg")

ass = Path("antigravity_studio_v2/audio/v2_caps.ass").resolve().as_posix().replace(":", r"\:")
out = Path("export/antigravity_studio_v2.mp4")
subprocess.run(
    [
        "ffmpeg", "-y", "-framerate", "30", "-i", str(graded / "frame_%04d.jpg"),
        "-i", "antigravity_studio_v2/audio/v2_vo.mp3",
        "-vf", f"scale=1080:1920:flags=lanczos,ass='{ass}'",
        "-map", "0:v:0", "-map", "1:a:0", "-shortest",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", str(out), "-loglevel", "error",
    ],
    check=True,
)

beats = json.loads(Path("antigravity_studio_v2/audio/beats.json").read_text())["beats"]
chk = Path("export/_analysis/ag_v2_check")
imgs = []
for i, b in enumerate(beats):
    mid = b["start"] + b["duration"] * 0.55
    fp = chk / f"shot_{i+1}_{b['id']}.jpg"
    subprocess.run(["ffmpeg", "-y", "-ss", f"{mid:.2f}", "-i", str(out), "-vframes", "1", str(fp), "-loglevel", "error"], check=True)
    imgs.append(Image.open(fp).resize((360, 640)))
sheet = Image.new("RGB", (360 * 3, 640 * 2), (16, 12, 10))
for i, im in enumerate(imgs):
    sheet.paste(im, ((i % 3) * 360, (i // 3) * 640))
sheet.save("export/antigravity_v2_contact_sheet.jpg", quality=92)
print("ALL DONE")
