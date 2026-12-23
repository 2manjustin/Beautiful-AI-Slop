"""Build a moving 9:16 animated Episode 1 sample using real moving 3D clips, multi-character Edge TTS voices, and bold Whisper ASS pop-in captions."""

import asyncio
import subprocess
from pathlib import Path
import edge_tts
import whisper


SR_VIDEO = Path(r"style refrences\HOUzYLN7ht4Z06yfV6Y2sA.mp4")
HF_VIDEO = Path(r"Raw videos\higgsfield-8cacf34d-8252-4d12-b8c6-d0030ecbe157.mp4")
WORK = Path("export/_work/anim_sample")
OUT = Path("export/episode_01_animated_sample.mp4")


# Each beat maps a dialogue line (with speaker voice) to a real moving 3D clip
BEATS = [
    {
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+8%",
        "pitch": "+0Hz",
        "color": r"&H00FFFFFF&",  # white
        "text": "Every morning before opening, I taped up that Yale pennant. Main quest? Get out of here.",
        "src": SR_VIDEO,
        "start": 2.0,
        "crop_x": "iw*0.42-ow/2",  # centered on kid + pennant
        "highlight": {"yale", "main", "quest"},
    },
    {
        "speaker": "mom",
        "voice": "en-US-AvaNeural",
        "rate": "+4%",
        "pitch": "+2Hz",
        "color": r"&H0088FFFF&",  # warm soft yellow-white
        "text": "Order up! Table three needs hot tea right now!",
        "src": HF_VIDEO,
        "start": 0.5,
        "crop_x": "iw*0.50-ow/2",
        "highlight": {"order", "up", "now"},
    },
    {
        "speaker": "dad",
        "voice": "en-US-ChristopherNeural",
        "rate": "-4%",
        "pitch": "-8Hz",
        "color": r"&H0000D7FF&",  # gold/yellow
        "text": "Stop daydreaming about colleges. Rent is due Friday.",
        "src": HF_VIDEO,
        "start": 5.0,
        "crop_x": "iw*0.38-ow/2",
        "highlight": {"colleges", "rent", "friday"},
    },
    {
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+10%",
        "pitch": "+2Hz",
        "color": r"&H00FFFFFF&",
        "text": "So I turned every shift into a side quest. Serve the regulars, bank the tips, memorize vocab.",
        "src": SR_VIDEO,
        "start": 27.0,
        "crop_x": "iw*0.48-ow/2",
        "highlight": {"side", "quest", "tips", "vocab"},
    },
    {
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+6%",
        "pitch": "+0Hz",
        "color": r"&H00FFFFFF&",
        "text": "My whole family was counting on this shop. They just didn't know I was counting on something bigger.",
        "src": SR_VIDEO,
        "start": 42.0,
        "crop_x": "iw*0.50-ow/2",
        "highlight": {"family", "shop", "bigger"},
    },
    {
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "color": r"&H00FFFFFF&",
        "text": "2 AM. Lights out. Just me, the laptop, and one shot at Yale. And my dad... was watching from the door.",
        "src": SR_VIDEO,
        "start": 56.0,
        "crop_x": "iw*0.42-ow/2",
        "highlight": {"2", "am", "yale", "door"},
    },
]


async def synth(text: str, out_path: Path, voice: str, rate: str, pitch: str) -> None:
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(out_path))


def get_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def fmt_ass(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        secs += 1
        cs -= 100
    return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    print("[1/4] Synthesizing multi-character Edge TTS lines...")
    model = whisper.load_model("base")

    audio_files: list[Path] = []
    video_files: list[Path] = []
    ass_events: list[str] = []
    timeline = 0.0

    for i, beat in enumerate(BEATS):
        mp3 = WORK / f"beat_{i}_{beat['speaker']}.mp3"
        asyncio.run(synth(beat["text"], mp3, beat["voice"], beat["rate"], beat["pitch"]))
        dur = get_duration(mp3)
        audio_files.append(mp3)

        # Transcribe with word timestamps for pop-in captions
        res = model.transcribe(str(mp3), language="en", word_timestamps=True, temperature=0.0)
        words = [w for seg in res.get("segments", []) for w in seg.get("words", [])]
        hl = beat["highlight"]
        base_color = beat["color"]

        for j in range(0, len(words), 2):
            chunk = words[j : j + 2]
            if not chunk:
                continue
            ws = timeline + float(chunk[0]["start"])
            we = timeline + float(chunk[-1]["end"])
            # Pop-in scale bounce animation on each caption chunk!
            tokens = []
            for w in chunk:
                raw = w["word"].strip()
                clean = raw.lower().strip(".,!?\"'")
                if clean in hl:
                    tokens.append(r"{\c&H00FFFF&}" + raw.upper() + r"{\c" + base_color + "}")
                else:
                    tokens.append(raw.upper())
            anim = r"{\fscx85\fscy85\t(0,70,\fscx108\fscy108)\t(70,130,\fscx100\fscy100)}"
            ass_events.append(
                f"Dialogue: 0,{fmt_ass(ws)},{fmt_ass(we)},Pop,,0,0,0,,{anim}{' '.join(tokens)}"
            )

        # Cut & reframe the real moving 3D video clip to 9:16 (1080x1920, 30fps)
        # Add subtle dynamic zoom pulse so the camera feels alive when talking
        seg_mp4 = WORK / f"beat_{i}.mp4"
        vf = (
            f"crop=ih*9/16:ih:{beat['crop_x']}:0,"
            f"scale=1080:1920:flags=lanczos,"
            f"eq=contrast=1.05:saturation=1.10,"
            f"fps=30"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{beat['start']:.2f}",
                "-i",
                str(beat["src"]),
                "-t",
                f"{dur:.3f}",
                "-vf",
                vf,
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-pix_fmt",
                "yuv420p",
                str(seg_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        video_files.append(seg_mp4)
        print(f"  Beat {i+1}/{len(BEATS)} ({beat['speaker']}): {dur:.2f}s")
        timeline += dur

    print("[2/4] Writing animated pop-in ASS captions...")
    ass_path = WORK / "animated_captions.ass"
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,3,2,60,60,460,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_path.write_text(header + "\n".join(ass_events) + "\n", encoding="utf-8")

    print("[3/4] Concatenating video and audio tracks...")
    v_list = WORK / "v_concat.txt"
    v_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in video_files), encoding="utf-8"
    )
    a_list = WORK / "a_concat.txt"
    a_list.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in audio_files), encoding="utf-8"
    )

    raw_v = WORK / "raw_video.mp4"
    raw_a = WORK / "raw_audio.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(v_list), "-c", "copy", str(raw_v)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(a_list),
            "-c:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(raw_a),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    print(f"[4/4] Burning animated captions & exporting -> {OUT}...")
    ass_esc = ass_path.resolve().as_posix().replace(":", r"\:")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_v),
            "-i",
            str(raw_a),
            "-vf",
            f"ass='{ass_esc}'",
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
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(OUT),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"DONE: {OUT} ({timeline:.2f}s)")


if __name__ == "__main__":
    main()
