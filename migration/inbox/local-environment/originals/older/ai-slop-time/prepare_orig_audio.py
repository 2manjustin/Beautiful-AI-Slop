"""Generate 100% original multi-character dialogue and Whisper word-level timestamps for Episode 1."""

import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts
import whisper

WORK = Path("export/_work/orig_ep1")

# 100% original grounded Episode 1 script matching our 5 brand-new scenes
BEATS = [
    {
        "id": "shot1_dawn",
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+6%",
        "pitch": "+0Hz",
        "color": "#FFFFFF",
        "text": "Five thirty AM. Before the neon sign even flips on, I unlock my dad's shop with one secret in my backpack.",
        "highlight": {"five", "thirty", "am", "secret", "backpack"},
    },
    {
        "id": "shot2_wok",
        "speaker": "mom",
        "voice": "en-US-AvaNeural",
        "rate": "+8%",
        "pitch": "+2Hz",
        "color": "#9EF6FF",
        "text": "Hey! Phone is ringing off the hook and table four needs rice, move it!",
        "highlight": {"phone", "rice", "move"},
    },
    {
        "id": "shot3_register",
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+9%",
        "pitch": "+1Hz",
        "color": "#FFFFFF",
        "text": "So I hide my SAT flashcards behind the tip jar. Take an order, memorize two words. Drop the change, check the clock.",
        "highlight": {"sat", "flashcards", "tip", "jar", "two", "words"},
    },
    {
        "id": "shot4_dad",
        "speaker": "dad",
        "voice": "en-US-ChristopherNeural",
        "rate": "-5%",
        "pitch": "-8Hz",
        "color": "#FFD84D",
        "text": "That dream college costs more than this whole building. Do you even see these bills?",
        "highlight": {"dream", "college", "whole", "building", "bills"},
    },
    {
        "id": "shot5_buns",
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "color": "#FFFFFF",
        "text": "He never said he was proud. But at two AM, in the quiet dark... three hot bao buns always appeared beside my laptop. Episode one starts now.",
        "highlight": {"never", "proud", "two", "am", "bao", "buns", "episode", "one"},
    },
]


async def synth(text: str, out: Path, voice: str, rate: str, pitch: str) -> None:
    await edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch).save(str(out))


def get_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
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
    )


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    model = whisper.load_model("base")

    timeline = 0.0
    beat_meta = []
    words_out = []
    audio_files = []

    for i, b in enumerate(BEATS):
        mp3 = WORK / f"{i}_{b['id']}.mp3"
        asyncio.run(synth(b["text"], mp3, b["voice"], b["rate"], b["pitch"]))
        dur = get_dur(mp3)
        audio_files.append(mp3)

        res = model.transcribe(str(mp3), language="en", word_timestamps=True, temperature=0.0)
        seg_words = [w for s in res.get("segments", []) for w in s.get("words", [])]

        for j in range(0, len(seg_words), 2):
            chunk = seg_words[j : j + 2]
            if not chunk:
                continue
            ws = round(timeline + float(chunk[0]["start"]), 3)
            we = round(timeline + float(chunk[-1]["end"]), 3)
            tokens = []
            for w in chunk:
                raw = w["word"].strip()
                clean = raw.lower().strip(".,!?\"'")
                tokens.append(
                    {
                        "text": raw.upper(),
                        "highlight": clean in b["highlight"],
                    }
                )
            words_out.append(
                {
                    "start": ws,
                    "end": we,
                    "color": b["color"],
                    "speaker": b["speaker"],
                    "tokens": tokens,
                }
            )

        beat_meta.append(
            {
                "id": b["id"],
                "speaker": b["speaker"],
                "start": round(timeline, 3),
                "end": round(timeline + dur, 3),
                "duration": round(dur, 3),
            }
        )
        print(f"  {b['id']} ({b['speaker']}): {dur:.2f}s")
        timeline += dur

    # Concatenate all audio lines into one track
    concat_txt = WORK / "audio_concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in audio_files), encoding="utf-8"
    )
    full_mp3 = WORK / "episode_01_orig_vo.mp3"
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
            "-c:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(full_mp3),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    manifest = {
        "totalDuration": round(timeline, 3),
        "beats": beat_meta,
        "captions": words_out,
    }
    (WORK / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"DONE audio+manifest: {timeline:.2f}s, {len(words_out)} caption chunks")


if __name__ == "__main__":
    main()
