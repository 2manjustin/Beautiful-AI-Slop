"""Episode 2 ('I Chose the Essay') — Tight ~45s Viral Short Audio + Warm Mastering.

Built directly from Episode 1 YouTube Studio analytics:
- Target 42–48s (vs 88s Ep 1) so 0:32 AVD becomes 70%+ retention!
- Core conflict hits by 0:05; Mr. Wu's huge Yale twist lands right at 0:20!
- Keeps exact locked-in v5_final voices & warm in-room mastering chain:
  * Leo: en-US-AndrewMultilingualNeural (natural American-English contrast)
  * Mom: zh-CN-XiaoxiaoNeural (warm Chinese-English accent)
  * Grandma: zh-CN-liaoning-XiaobeiNeural
  * Mr. Wu: zh-CN-YunjianNeural
  * Bao-Bot: zh-CN-YunxiaNeural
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

ROOT = Path("episode_02")
AUD = ROOT / "audio"
SFX = ROOT / "sfx"
AUD.mkdir(parents=True, exist_ok=True)
SFX.mkdir(parents=True, exist_ok=True)

SR = 44100

LINES = [
    {
        "id": "s1_hook",
        "shot": "leo_booth",
        "speaker": "LEO",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+4%",
        "pitch": "+0Hz",
        "pause": 0.18,
        "text": "Four thousand dollars for a dead freezer, or my Yale essay. You guys voted essay. So I hid my laptop.",
        "hl": {"four", "thousand", "freezer", "yale", "essay", "laptop"},
    },
    {
        "id": "s2_mom_finds",
        "shot": "mom_window",
        "speaker": "MOM",
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "+12%",
        "pitch": "+0Hz",
        "pause": 0.18,
        "text": "Leo! Repair guy is outside! Why is that laptop still open? Where is the money?",
        "hl": {"leo", "repair", "laptop", "money"},
    },
    {
        "id": "s3_leo_confess",
        "shot": "leo_booth_close",
        "speaker": "LEO",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+3%",
        "pitch": "-1Hz",
        "pause": 0.18,
        "text": "I didn't fix the freezer, Mom. I paid the Yale application fee. If I submit tonight, everything changes.",
        "hl": {"freezer", "mom", "yale", "fee", "tonight"},
    },
    {
        "id": "s4_grandma",
        "shot": "elders_booth",
        "speaker": "GRANDMA",
        "voice": "zh-CN-liaoning-XiaobeiNeural",
        "rate": "+12%",
        "pitch": "-3Hz",
        "pause": 0.18,
        "text": "Good! Smart grandson! Frozen dumplings can melt. Your future cannot.",
        "hl": {"smart", "grandson", "dumplings", "future"},
    },
    {
        "id": "s5_wu_twist",
        "shot": "wu_counter",
        "speaker": "MR_WU",
        "voice": "zh-CN-YunjianNeural",
        "rate": "+4%",
        "pitch": "-4Hz",
        "pause": 0.22,
        "text": "Wait a second, kid. Let me read that essay. I used to interview students for Yale twenty years ago.",
        "hl": {"wait", "essay", "interview", "yale", "twenty"},
    },
    {
        "id": "s6_leo_shock",
        "shot": "leo_booth_warm",
        "speaker": "LEO",
        "voice": "en-US-AndrewMultilingualNeural",
        "rate": "+4%",
        "pitch": "+1Hz",
        "pause": 0.16,
        "text": "Wait... WHAT? Mr. Wu, the guy who orders one dumpling every night... went to Yale?",
        "hl": {"what", "wu", "dumpling", "yale"},
    },
    {
        "id": "s7_baobot",
        "shot": "bot_leo",
        "speaker": "BAOBOT",
        "voice": "zh-CN-YunxiaNeural",
        "rate": "+8%",
        "pitch": "+5Hz",
        "pause": 0.16,
        "text": "Plot twist detected. Heart rate critical. Emergency bao buns deployed for interview prep.",
        "hl": {"plot", "twist", "bao", "buns", "interview"},
    },
    {
        "id": "s8_outro",
        "shot": "wu_counter_close",
        "speaker": "MR_WU",
        "voice": "zh-CN-YunjianNeural",
        "rate": "+3%",
        "pitch": "-4Hz",
        "pause": 0.20,
        "text": "Your essay is weak, Leo. You have one hour to fix it. Comment rewrite or submit for part three.",
        "hl": {"weak", "hour", "rewrite", "submit", "three"},
    },
]

WARM_AF = (
    "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-46dB,"
    "areverse,silenceremove=start_periods=1:start_duration=0.06:start_threshold=-46dB,areverse,"
    "highpass=f=70,"
    "equalizer=f=220:width_type=o:width=1.4:g=1.8,"
    "equalizer=f=6500:width_type=h:width=1.0:g=-2.4,"
    "acompressor=threshold=-24dB:ratio=1.6:attack=12:release=110:makeup=1.4,"
    "aecho=0.88:0.86:26:0.065,"
    "alimiter=limit=0.95"
)


def write_wav(path: Path, samples):
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        clamped = [max(-1.0, min(1.0, s)) for s in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *(int(s * 32767) for s in clamped)))


def gen_sfx():
    # Soft opening reveal swell
    n = int(SR * 0.48)
    ph = 0.0
    sw = []
    for i in range(n):
        t = i / SR
        ph += 2 * math.pi * (96.0 * math.exp(-t * 4.2) + 46.0) / SR
        sw.append(math.sin(ph) * math.exp(-t * 5.2) * 0.36)
    write_wav(SFX / "hook.wav", sw)

    # Soft porcelain / plot-twist chime
    n = int(SR * 0.36)
    ch = [(0.5 * math.sin(2 * math.pi * 1046.5 * (i / SR)) + 0.35 * math.sin(2 * math.pi * 1568 * (i / SR))) * math.exp(-(i / SR) * 8.0) * 0.28 for i in range(n)]
    write_wav(SFX / "chime.wav", ch)

    # Polite Bao-Bot two-note chime
    n = int(SR * 0.32)
    rb = []
    for i in range(n):
        t = i / SR
        if t < 0.13:
            rb.append(math.sin(2 * math.pi * 784 * t) * math.sin((t / 0.13) * math.pi) * 0.25)
        elif t < 0.16:
            rb.append(0.0)
        else:
            tt = t - 0.16
            rb.append(math.sin(2 * math.pi * 1046.5 * tt) * math.sin(min(1.0, tt / 0.16) * math.pi) * 0.26)
    write_wav(SFX / "bot_chime.wav", rb)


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

    for i, ln in enumerate(LINES):
        raw = AUD / f"{i:02d}_{ln['id']}_raw.mp3"
        wav = AUD / f"{i:02d}_{ln['id']}.wav"
        if not raw.exists() or raw.stat().st_size == 0:
            asyncio.run(synth(ln["text"], raw, ln["voice"], ln["rate"], ln["pitch"]))
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw), "-af", WARM_AF, "-ar", str(SR), "-ac", "1", str(wav)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        d = dur(wav)
        pause = ln["pause"]
        proc_files.append((wav, t))
        beats.append({
            "id": ln["id"],
            "shot": ln["shot"],
            "speaker": ln["speaker"],
            "start": round(t, 3),
            "duration": round(d, 3),
            "end": round(t + d + pause, 3),
        })

        res = model.transcribe(str(wav), language="en", word_timestamps=True, temperature=0.0)
        words = [w for s in res.get("segments", []) for w in s.get("words", [])]
        for j in range(0, len(words), 3):
            ch = words[j : j + 3]
            if not ch:
                continue
            ws, we = t + float(ch[0]["start"]), t + float(ch[-1]["end"])
            base_col = {"MOM": r"&H00FFFF&", "GRANDMA": r"&H00FFAA&", "MR_WU": r"&H00D7FF&", "BAOBOT": r"&H00FFD8&"}.get(ln["speaker"], r"&H00FFFFFF&")
            toks = []
            for w in ch:
                raw_w = w["word"].strip()
                clean = raw_w.lower().strip(".,!?\"'—:")
                toks.append((r"{\c&H00D7FF&}" + raw_w.upper() + r"{\c" + base_col + "}") if clean in ln["hl"] else raw_w.upper())
            anim = r"{\fscx92\fscy92\t(0,70,\fscx104\fscy104)\t(70,130,\fscx100\fscy100)}"
            events.append(f"Dialogue: 0,{fmt_ass(ws)},{fmt_ass(we)},Pop,,0,0,0,,{anim}{' '.join(toks)}")
        print(f"  {i+1:02d} {ln['id']} ({ln['speaker']} / {ln['voice']}): {d:.2f}s")
        t += d + pause

    total = round(t, 3)

    sfx_cues = [
        (SFX / "hook.wav", 0.0, 0.42),
        (SFX / "chime.wav", beats[4]["start"] + 2.4, 0.36),   # Mr. Wu Yale reveal!
        (SFX / "bot_chime.wav", beats[6]["start"] + 0.02, 0.34),
        (SFX / "hook.wav", beats[7]["start"] + 0.05, 0.34),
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
    filter_parts.append(f"{mix_inputs}amix=inputs={idx}:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=8[out]")
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-t", str(total), "-c:a", "libmp3lame", "-q:a", "2", str(AUD / "ep2_vo.mp3")]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,80,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,3,2,65,65,255,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    caps = (header + "\n".join(events) + "\n").replace("BELL BUNS", "BAO BUNS").replace("BOW BUNS", "BAO BUNS").replace("BAOBUN'S", "BAO BUNS")
    (AUD / "ep2_caps.ass").write_text(caps, encoding="utf-8")
    (AUD / "beats.json").write_text(json.dumps({"total": total, "beats": beats}, indent=2), encoding="utf-8")
    print(f"DONE EP2 AUDIO: {total:.2f}s ({len(beats)} beats)")


if __name__ == "__main__":
    build_audio()
