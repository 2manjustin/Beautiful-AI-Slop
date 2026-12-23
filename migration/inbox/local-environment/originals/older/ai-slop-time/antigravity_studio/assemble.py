"""Encode Antigravity Studio showcase MP4 + build 5-panel contact sheet."""

import subprocess
from pathlib import Path
from PIL import Image


def main():
    ass_path = Path("antigravity_studio/audio/showcase_caps.ass")
    # Quick fix for common Whisper phonetic quirk on "bao"
    txt = ass_path.read_text(encoding="utf-8").replace("BELL BUNS", "BAO BUNS").replace("BOW BUNS", "BAO BUNS")
    ass_path.write_text(txt, encoding="utf-8")

    ass = ass_path.resolve().as_posix().replace(":", r"\:")
    out = Path("export/antigravity_studio_showcase.mp4")

    subprocess.run(
        [
            "ffmpeg", "-y", "-framerate", "30",
            "-i", "export/_work/antigravity_studio/frame_%04d.jpg",
            "-i", "antigravity_studio/audio/showcase_vo.mp3",
            "-vf", f"scale=1080:1920:flags=lanczos,ass='{ass}'",
            "-map", "0:v:0", "-map", "1:a:0", "-shortest",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", str(out), "-loglevel", "error",
        ],
        check=True,
    )

    chk = Path("export/_analysis/ag_check")
    chk.mkdir(parents=True, exist_ok=True)
    times = [2.5, 7.2, 12.0, 18.5, 25.8]
    names = ["ag1_leo_booth.jpg", "ag2_mom.jpg", "ag3_leo_walk.jpg", "ag4_mr_wu.jpg", "ag5_baobot.jpg"]
    for t, n in zip(times, names):
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", str(out), "-vframes", "1", str(chk / n), "-loglevel", "error"],
            check=True,
        )

    imgs = [Image.open(chk / n).resize((360, 640)) for n in names]
    sheet = Image.new("RGB", (360 * 5, 640), (16, 12, 10))
    for i, im in enumerate(imgs):
        sheet.paste(im, (i * 360, 0))
    sheet.save("export/antigravity_contact_sheet.jpg", quality=92)
    print(f"DONE: {out} + export/antigravity_contact_sheet.jpg")


if __name__ == "__main__":
    main()
