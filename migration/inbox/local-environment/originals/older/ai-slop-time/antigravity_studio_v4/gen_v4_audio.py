"""Antigravity Studio v4 — High-Energy Viral Voice Acting + Procedural SFX + Kinetic Captions.

Improvements over v3:
- Newer expressive Neural voices (AndrewMultilingual, Aria, EmmaMultilingual, Guy, Ana)
- Faster, zero-dead-air viral pacing (+8% to +24% rate + silence trimming)
- Comedic punctuation/stress ("...", "—", ALL CAPS) for stronger inflection
- Per-speaker studio compression + presence EQ + -14 LUFS loudness norm
- Procedural SFX bed (whip whooshes on cuts, bass hits, coin ding, spatula clang, beep-boop)
- Clean graphic badge overlays planned for FFmpeg ($90,000/YR vs $14/TUE)
"""

import asyncio
import json
import math
import struct
import subprocess
import wave
from pathlib import Path

import edge_tts
import whisper

ROOT = Path("antigravity_studio_v4")
AUD = ROOT / "audio"
SFX = ROOT / "sfx"
AUD.mkdir(parents=True, exist_ok=True)
SFX.mkdir(parents=True, exist_ok=True)

SR = 44100

LINES = [
    {
        "id": "s1_hook",
        "speaker": "LEO",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+20%",
        "pitch": "+2Hz",
        "text": "Yale costs ninety THOUSAND dollars a year! My family's takeout shop? ...Fourteen dollars. Last Tuesday.",
        "hl": {"yale", "ninety", "thousand", "fourteen", "dollars", "tuesday"},
        "eq": "highpass=f=85,equalizer=f=3200:width_type=o:width=1.2:g=3.2",
    },
    {
        "id": "s2_mom",
        "speaker": "MOM",
        "voice": "en-US-AriaNeural",
        "rate": "+24%",
        "pitch": "+7Hz",
        "text": "LEO! Table four needs hot dumplings—RIGHT NOW! MOVE IT!",
        "hl": {"leo", "hot", "dumplings", "right", "now", "move"},
        "eq": "highpass=f=110,equalizer=f=2800:width_type=o:width=1.2:g=4.0",
    },
    {
        "id": "s3_walk",
        "speaker": "LEO",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+18%",
        "pitch": "+0Hz",
        "text": "Bro, I hate this stuff... Plates by day, Ivy League dreams by night!",
        "hl": {"bro", "hate", "stuff", "ivy", "league", "night"},
        "eq": "highpass=f=85,equalizer=f=3200:width_type=o:width=1.2:g=3.2",
    },
    {
        "id": "s4_elders",
        "speaker": "GRANDMA",
        "voice": "en-US-EmmaMultilingualNeural",
        "rate": "+2%",
        "pitch": "-5Hz",
        "text": "Eat first, study second, grandson... You cannot enter Yale on an empty stomach!",
        "hl": {"eat", "first", "yale", "empty", "stomach"},
        "eq": "highpass=f=90,equalizer=f=2200:width_type=o:width=1.4:g=2.5",
    },
    {
        "id": "s5_wu",
        "speaker": "MR_WU",
        "voice": "en-US-GuyNeural",
        "rate": "+10%",
        "pitch": "-7Hz",
        "text": "That college costs MORE than this building! Look at these... OVERDUE bills!",
        "hl": {"college", "more", "building", "overdue", "bills"},
        "eq": "highpass=f=70,equalizer=f=180:width_type=o:width=1.2:g=2.8,equalizer=f=2900:width_type=o:width=1.2:g=2.8",
    },
    {
        "id": "s6_bot",
        "speaker": "BAOBOT",
        "voice": "en-US-AnaNeural",
        "rate": "+22%",
        "pitch": "+10Hz",
        "text": "Beep boop! Emergency bao buns deployed! Comment SHIFT or ESSAY for part two!",
        "hl": {"beep", "boop", "bao", "buns", "shift", "essay", "two"},
        "eq": "highpass=f=160,equalizer=f=4000:width_type=o:width=1.2:g=3.8",
    },
]


def write_wav(path: Path, samples):
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        clamped = [max(-1.0, min(1.0, s)) for s in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *(int(s * 32767) for s in clamped)))


def gen_sfx():
    # 1. Whip whoosh (filtered noise sweep)
    dur_w = 0.24
    n = int(SR * dur_w)
    import random
    rng = random.Random(42)
    whoosh = []
    lp = 0.0
    for i in range(n):
        t = i / n
        env = math.sin(t * math.pi) ** 1.4
        alpha = 0.04 + 0.45 * math.sin(t * math.pi)
        lp = lp + alpha * (rng.uniform(-1, 1) - lp)
        whoosh.append(lp * env * 0.48)
    write_wav(SFX / "whoosh.wav", whoosh)

    # 2. Sub-bass comedic boom (punch-in hit)
    dur_b = 0.42
    n = int(SR * dur_b)
    boom = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        freq = 120.0 * math.exp(-t * 7.5) + 42.0
        ph += 2 * math.pi * freq / SR
        env = math.exp(-t * 6.8)
        boom.append(math.sin(ph) * env * 0.65)
    write_wav(SFX / "boom.wav", boom)

    # 3. Crisp coin/cash ding (for "$14" punchline)
    dur_d = 0.35
    n = int(SR * dur_d)
    ding = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 9.5)
        sig = 0.55 * math.sin(2 * math.pi * 1568 * t) + 0.35 * math.sin(2 * math.pi * 2349 * t)
        ding.append(sig * env * 0.42)
    write_wav(SFX / "ding.wav", ding)

    # 4. Metallic spatula clang (Mom)
    dur_c = 0.28
    n = int(SR * dur_c)
    clang = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 14.0)
        sig = (
            0.45 * math.sin(2 * math.pi * 780 * t)
            + 0.35 * math.sin(2 * math.pi * 1190 * t)
            + 0.25 * math.sin(2 * math.pi * 1940 * t)
            + 0.15 * rng.uniform(-1, 1) * math.exp(-t * 35.0)
        )
        clang.append(sig * env * 0.42)
    write_wav(SFX / "clang.wav", clang)

    # 5. Cute robot beep-boop (Bao-Bot)
    dur_r = 0.28
    n = int(SR * dur_r)
    rb = []
    for i in range(n):
        t = i / SR
        if t < 0.12:
            env = math.sin((t / 0.12) * math.pi)
            rb.append(math.sin(2 * math.pi * 880 * t) * env * 0.34)
        elif t < 0.15:
            rb.append(0.0)
        else:
            tt = t - 0.15
            env = math.sin(min(1.0, tt / 0.13) * math.pi)
            rb.append(math.sin(2 * math.pi * 1318 * tt) * env * 0.36)
    write_wav(SFX / "beepboop.wav", rb)


async def synth(text, out, voice, rate, pitch):
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch).save(str(out))
            return
        except Exception:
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


def build_audio():
    gen_sfx()
    model = whisper.load_model("base")
    t = 0.0
    proc_files, beats, events = [], [], []
    gap = 0.06  # snappy tiny gap (zero dead air!)

    for i, ln in enumerate(LINES):
        raw_mp3 = AUD / f"{i}_{ln['id']}_raw.mp3"
        proc_wav = AUD / f"{i}_{ln['id']}.wav"
        if not raw_mp3.exists() or raw_mp3.stat().st_size == 0:
            asyncio.run(synth(ln["text"], raw_mp3, ln["voice"], ln["rate"], ln["pitch"]))

        # Trim dead air + studio EQ + punchy compressor
        af = (
            "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-42dB,"
            "areverse,silenceremove=start_periods=1:start_duration=0.04:start_threshold=-42dB,areverse,"
            f"{ln['eq']},"
            "acompressor=threshold=-20dB:ratio=3.5:attack=4:release=45:makeup=2.5,"
            "alimiter=limit=0.95"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw_mp3), "-af", af, "-ar", str(SR), "-ac", "1", str(proc_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        d = dur(proc_wav)
        proc_files.append((proc_wav, t))
        beats.append({"id": ln["id"], "speaker": ln["speaker"], "start": round(t, 3), "duration": round(d, 3), "end": round(t + d + gap, 3)})

        res = model.transcribe(str(proc_wav), language="en", word_timestamps=True, temperature=0.0)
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
                clean = raw.lower().strip(".,!?\"'—")
                toks.append((r"{\c&H00D7FF&}" + raw.upper() + r"{\c" + base_col + "}") if clean in ln["hl"] else raw.upper())
            # Extra-snappy viral pop-in spring overshoot!
            anim = r"{\fscx76\fscy76\t(0,55,\fscx114\fscy114)\t(55,115,\fscx100\fscy100)}"
            events.append(f"Dialogue: 0,{fmt_ass(ws)},{fmt_ass(we)},Pop,,0,0,0,,{anim}{' '.join(toks)}")
        print(f"  {ln['id']} ({ln['speaker']} / {ln['voice']}): {d:.2f}s")
        t += d + gap

    total = round(t, 3)

    # Mix voice tracks + timed procedural SFX with FFmpeg adelay + amix!
    sfx_cues = [
        (SFX / "boom.wav", 0.0, 0.55),                          # Opening hook hit!
        (SFX / "ding.wav", beats[0]["start"] + 2.25, 0.45),      # "$14" punchline ding
        (SFX / "whoosh.wav", max(0.0, beats[1]["start"] - 0.08), 0.55),
        (SFX / "clang.wav", beats[1]["start"] + 0.08, 0.42),     # Mom spatula slam
        (SFX / "whoosh.wav", max(0.0, beats[2]["start"] - 0.08), 0.55),
        (SFX / "whoosh.wav", max(0.0, beats[3]["start"] - 0.08), 0.48),
        (SFX / "whoosh.wav", max(0.0, beats[4]["start"] - 0.08), 0.55),
        (SFX / "boom.wav", beats[4]["start"] + max(0.5, beats[4]["duration"] - 1.35), 0.60),  # "OVERDUE bills!"
        (SFX / "whoosh.wav", max(0.0, beats[5]["start"] - 0.08), 0.50),
        (SFX / "beepboop.wav", beats[5]["start"] + 0.02, 0.52),  # Bao-Bot cue
    ]

    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    idx = 0
    for wav_p, start_s in proc_files:
        cmd += ["-i", str(wav_p)]
        ms = int(round(start_s * 1000))
        filter_parts.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.0[a{idx}]")
        idx += 1
    for sfx_p, start_s, vol in sfx_cues:
        cmd += ["-i", str(sfx_p)]
        ms = int(round(start_s * 1000))
        filter_parts.append(f"[{idx}:a]adelay={ms}|{ms},volume={vol}[a{idx}]")
        idx += 1

    mix_inputs = "".join(f"[a{k}]" for k in range(idx))
    filter_parts.append(f"{mix_inputs}amix=inputs={idx}:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1.2:LRA=9[out]")
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-t", str(total), "-c:a", "libmp3lame", "-q:a", "2", str(AUD / "v4_vo.mp3")]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,88,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,10,4,2,60,60,265,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    caps = (header + "\n".join(events) + "\n").replace("BELL BUNS", "BAO BUNS").replace("BOW BUNS", "BAO BUNS").replace("BAOBUN'S", "BAO BUNS")
    (AUD / "v4_caps.ass").write_text(caps, encoding="utf-8")
    (AUD / "beats.json").write_text(json.dumps({"total": total, "beats": beats}, indent=2), encoding="utf-8")
    print(f"DONE V4 EXPRESSIVE AUDIO + SFX: {total:.2f}s")


if __name__ == "__main__":
    build_audio()
