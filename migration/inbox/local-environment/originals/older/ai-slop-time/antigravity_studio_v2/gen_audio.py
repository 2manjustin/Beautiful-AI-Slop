"""Generate 6-character Edge TTS dialogue + Whisper pop-in ASS captions for Antigravity Studio v2."""

import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts
import whisper

WORK = Path("antigravity_studio_v2/audio")
WORK.mkdir(parents=True, exist_ok=True)

LINES = [
    {
        "id": "s1_leo",
        "speaker": "LEO",
        "voice": "en-US-AndrewNeural",
        "rate": "+8%",
        "pitch": "+0Hz",
        "text": "Welcome to the night shift. Main quest? Get into Yale before anyone catches me studying.",
        "hl": {"night", "shift", "main", "quest", "yale"},
    },
    {
        "id": "s2_mom",
        "speaker": "MOM",
        "voice": "en-US-AvaNeural",
        "rate": "+12%",
        "pitch": "+3Hz",
        "text": "Leo! Table four needs hot dumplings right now! Move it!",
        "hl": {"leo", "dumplings", "now", "move"},
    },
    {
        "id": "s3_walk",
        "speaker": "LEO",
        "voice": "en-US-AndrewNeural",
        "rate": "+6%",
        "pitch": "-1Hz",
        "text": "Ugh, I hate this stuff. Plates by day, Ivy League dreams by night.",
        "hl": {"ugh", "hate", "stuff", "ivy", "league"},
    },
    {
        "id": "s4_elders",
        "speaker": "GRANDMA",
        "voice": "en-US-EmmaNeural",
        "rate": "-8%",
        "pitch": "-6Hz",
        "text": "Eat first, study second, grandson. You cannot enter Yale on an empty stomach.",
        "hl": {"eat", "first", "yale", "empty", "stomach"},
    },
    {
        "id": "s5_wu",
        "speaker": "MR_WU",
        "voice": "en-US-ChristopherNeural",
        "rate": "-6%",
        "pitch": "-9Hz",
        "text": "That college costs more than this building. Look at these overdue bills.",
        "hl": {"college", "building", "overdue", "bills"},
    },
    {
        "id": "s6_bot",
        "speaker": "BAOBOT",
        "voice": "en-US-EricNeural",
        "rate": "+14%",
        "pitch": "+12Hz",
        "text": "Beep boop. Acceptance odds are low. Deploying emergency bao buns.",
        "hl": {"beep", "boop", "low", "bao", "buns"},
    },
]


async def synth(text, out, voice, rate, pitch):
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch).save(str(out))
            return
        except Exception as e:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))


def dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def fmt_ass(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        secs += 1
        cs -= 100
    return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"


def main():
    model = whisper.load_model("base")
    t = 0.0
    files, beats, events = [], [], []
    for i, ln in enumerate(LINES):
        mp3 = WORK / f"{i}_{ln['id']}.mp3"
        if not mp3.exists() or mp3.stat().st_size == 0:
            asyncio.run(synth(ln["text"], mp3, ln["voice"], ln["rate"], ln["pitch"]))
        d = dur(mp3)
        files.append(mp3)
        beats.append({"id": ln["id"], "speaker": ln["speaker"], "start": round(t, 3), "duration": round(d, 3), "end": round(t + d, 3)})
        res = model.transcribe(str(mp3), language="en", word_timestamps=True, temperature=0.0)
        words = [w for s in res.get("segments", []) for w in s.get("words", [])]
        for j in range(0, len(words), 2):
            ch = words[j : j + 2]
            if not ch:
                continue
            ws, we = t + float(ch[0]["start"]), t + float(ch[-1]["end"])
            base_col = {"MOM": r"&H00FFFF&", "GRANDMA": r"&H00FFAA&", "MR_WU": r"&H00D7FF&", "BAOBOT": r"&H00FFD8&"}.get(ln["speaker"], r"&H00FFFFFF&")
            toks = []
            for w in ch:
                raw = w["word"].strip()
                clean = raw.lower().strip(".,!?\"'")
                toks.append((r"{\c&H00D7FF&}" + raw.upper() + r"{\c" + base_col + "}") if clean in ln["hl"] else raw.upper())
            anim = r"{\fscx86\fscy86\t(0,65,\fscx107\fscy107)\t(65,120,\fscx100\fscy100)}"
            events.append(f"Dialogue: 0,{fmt_ass(ws)},{fmt_ass(we)},Pop,,0,0,0,,{anim}{' '.join(toks)}")
        print(f"  {ln['id']} ({ln['speaker']}): {d:.2f}s")
        t += d

    concat = WORK / "concat.txt"
    concat.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in files), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c:a", "libmp3lame", "-q:a", "2", str(WORK / "v2_vo.mp3")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,84,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,3,2,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    caps_txt = (header + "\n".join(events) + "\n").replace("BELL BUNS", "BAO BUNS").replace("BOW BUNS", "BAO BUNS").replace("BAOBUN'S", "BAO BUNS")
    (WORK / "v2_caps.ass").write_text(caps_txt, encoding="utf-8")
    (WORK / "beats.json").write_text(json.dumps({"total": round(t, 3), "beats": beats}, indent=2), encoding="utf-8")
    print(f"DONE V2 AUDIO: {t:.2f}s")


if __name__ == "__main__":
    main()
