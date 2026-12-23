"""Encode rendered Blender 3D frames into a 1080x1920 30fps MP4 with Edge TTS audio & Whisper ASS captions."""

import subprocess
from pathlib import Path
from engine.captions import generate_viral_ass_captions


def main() -> None:
    vo = Path("export/_work/ep1_seq/ep1_full_vo.mp3")
    ass = Path("export/_work/blender_ep1/ep1_blender_caps.ass")
    out = Path("export/episode_01_blender_3d.mp4")

    print("[1/2] Generating Whisper word-level pop-in captions...")
    generate_viral_ass_captions(
        vo,
        ass,
        model_name="base",
        words_per_chunk=2,
        highlight_words={
            "yale",
            "hate",
            "stuff",
            "sat",
            "flashcards",
            "overdue",
            "bills",
            "bao",
            "buns",
            "now",
            "five",
            "thirty",
            "am",
        },
    )

    print("[2/2] Encoding 1,081 Blender frames -> 1080x1920 30fps MP4 with audio & captions...")
    ass_esc = ass.resolve().as_posix().replace(":", r"\:")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-framerate",
            "30",
            "-i",
            "export/_work/blender_ep1/frame_%04d.jpg",
            "-i",
            str(vo),
            "-vf",
            f"scale=1080:1920:flags=lanczos,ass='{ass_esc}'",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(out),
        ],
        check=True,
    )
    print(f"DONE: {out}")


if __name__ == "__main__":
    main()
