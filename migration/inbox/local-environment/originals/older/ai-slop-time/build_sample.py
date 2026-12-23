"""Build a 9:16 Episode 1 sample video with Edge TTS, Whisper ASS captions, and FFmpeg."""

import subprocess
from pathlib import Path
from engine.voiceover import generate_voiceover
from engine.captions import generate_viral_ass_captions


def main() -> None:
    work = Path("export/_work")
    work.mkdir(parents=True, exist_ok=True)

    script = (
        "Every morning at 6 AM, before the first customer walked in, I looked at that Yale pennant. "
        "My dad did not care about Ivy League rankings. He cared if the rent was paid. "
        "So I learned to do both. Take an order, memorize vocab. Wash dishes, write one paragraph. "
        "I hit submit anyway. Because if I did not get in, I would be stuck behind this counter forever."
    )

    vo = generate_voiceover(
        script, work / "sample_vo.mp3", voice="en-US-ChristopherNeural", rate="+6%"
    )
    ass = generate_viral_ass_captions(
        vo,
        work / "sample_captions.ass",
        model_name="base",
        words_per_chunk=2,
        highlight_words={"yale", "rent", "both", "submit", "forever"},
    )

    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(vo),
        ],
        text=True,
    ).strip()
    dur = float(probe)
    seg_dur = dur / 3.0
    frames = int(seg_dur * 30) + 15

    imgs = [
        r"C:\Users\justi\.gemini\antigravity\brain\a82d7598-6f10-4b17-8232-5b5fa89c6460\scene1_pennant_1797835329965.jpg",
        r"C:\Users\justi\.gemini\antigravity\brain\a82d7598-6f10-4b17-8232-5b5fa89c6460\scene2_grind_v2_1797835368431.jpg",
        r"C:\Users\justi\.gemini\antigravity\brain\a82d7598-6f10-4b17-8232-5b5fa89c6460\scene3_latenight_v2_1797835357505.jpg",
    ]

    clips = []
    for idx, img in enumerate(imgs):
        clip = work / f"seg_{idx}.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loop",
                "1",
                "-i",
                img,
                "-vf",
                (
                    f"scale=1080:1920:force_original_aspect_ratio=increase,"
                    f"crop=1080:1920,"
                    f"zoompan=z='min(zoom+0.0008,1.12)':d={frames}:"
                    f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30"
                ),
                "-t",
                f"{seg_dur:.2f}",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(clip),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        clips.append(clip)

    concat_txt = work / "sample_concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{c.resolve().as_posix()}'" for c in clips), encoding="utf-8"
    )
    raw_vid = work / "sample_raw.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c",
            "copy",
            str(raw_vid),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    ass_esc = ass.resolve().as_posix().replace(":", r"\:")
    out = Path("export/episode_01_sample.mp4")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_vid),
            "-i",
            str(vo),
            "-vf",
            f"ass='{ass_esc}'",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
            "-c:v",
            "libx264",
            "-c:a",
            "aac",
            str(out),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"DONE: {out} ({dur:.2f}s)")


if __name__ == "__main__":
    main()
