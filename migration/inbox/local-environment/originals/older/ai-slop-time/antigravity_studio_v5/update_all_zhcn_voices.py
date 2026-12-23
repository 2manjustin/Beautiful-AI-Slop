"""Test & rebuild FULL Episode 1 v5 audio with strong native Mandarin-English (zh-CN-*)
voices for ALL characters, then lossless-remux onto export/antigravity_studio_v5.mp4.
"""

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path("antigravity_studio_v5")
AUD = ROOT / "audio"
SFX = ROOT / "sfx"
SR = 44100

VOICE_MAP = {
    "LEO": ("zh-CN-YunxiNeural", "+4%", "+0Hz"),
    "MOM": ("zh-CN-XiaoxiaoNeural", "+6%", "+1Hz"),
    "GRANDMA": ("zh-CN-liaoning-XiaobeiNeural", "-4%", "-4Hz"),
    "GRANDPA": ("zh-CN-YunyangNeural", "-6%", "-5Hz"),
    "MR_WU": ("zh-CN-YunjianNeural", "-2%", "-4Hz"),
    "BAOBOT": ("zh-CN-YunxiaNeural", "+6%", "+6Hz"),
}

TEXTS = {
    "s1_hook": "Yale costs ninety thousand dollars a year. Last Tuesday, my family's takeout shop made fourteen dollars.",
    "s2_mom_call": "Leo, stop staring at that screen for one minute. Table four is waiting on hot dumplings.",
    "s3_walk": "That's my mom. She gets up at five every morning to fold dough, and she still thinks Yale is just an overpriced sweatshirt.",
    "s4_grandma": "Sit down and eat first, Leo. Your books are not going to run away.",
    "s5_grandpa": "She's right, grandson. Even a genius needs warm soup before he changes the world.",
    "s6_wu": "Fourteen dollars doesn't cover the electric bill, kid. Your mom has until Friday before the city shuts the lights off.",
    "s7_leo_essay": "I sat back down and stared at the Yale essay prompt. Describe the community you come from. How do I write about sesame oil and overdue rent?",
    "s8_mom_quiet": "You skipped dinner again. I left extra pork dumplings on the counter. If you're going to stay up this late... don't waste your shot.",
    "s9_leo_heart": "That's the closest my mom gets to saying I love you. She doesn't give speeches. She just puts more food in the bowl.",
    "s10_baobot": "Study fuel detected. Fresh bao buns delivered. Reminder: even future Yale students need to drink water.",
    "s11_leo_focus": "For a long time, I thought this little shop was holding me back. Now I finally realize... this place is my whole essay.",
    "s12_cliffhanger": "Oh, one more thing, Leo. The walk-in freezer just died. That's four thousand dollars by morning.",
    "s13_outro": "Part two drops tomorrow. Should Leo use his savings for the freezer, or submit his Yale essay tonight? Comment freezer or essay.",
}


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


def main():
    beats_data = json.loads((AUD / "beats.json").read_text(encoding="utf-8"))
    beats = beats_data["beats"]
    total = beats_data["total"]

    cn_dir = AUD / "zh_cn"
    cn_dir.mkdir(exist_ok=True)

    af = (
        "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-46dB,"
        "areverse,silenceremove=start_periods=1:start_duration=0.06:start_threshold=-46dB,areverse,"
        "highpass=f=75,"
        "equalizer=f=150:width_type=o:width=1.4:g=1.4,"
        "equalizer=f=3200:width_type=o:width=1.5:g=1.2,"
        "acompressor=threshold=-22dB:ratio=2.2:attack=8:release=90:makeup=1.8,"
        "alimiter=limit=0.95"
    )

    for i, b in enumerate(beats):
        bid = b["id"]
        spk = b["speaker"]
        voice, rate, pitch = VOICE_MAP[spk]
        slot = max(1.0, b["end"] - b["start"] - 0.14)
        raw = cn_dir / f"{i:02d}_{bid}_raw.mp3"
        tmp = cn_dir / f"{i:02d}_{bid}_tmp.wav"
        out = cn_dir / f"{i:02d}_{bid}.wav"

        print(f"  [{i+1:02d}/13] {bid} ({spk} -> {voice})...")
        asyncio.run(synth(TEXTS[bid], raw, voice, rate, pitch))
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "1", str(tmp)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        d = dur(tmp)
        if d > slot:
            tempo = min(1.38, d / slot)
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(tmp), "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "1", str(out)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            tmp.unlink(missing_ok=True)
            print(f"      {d:.2f}s -> fit {dur(out):.2f}s (atempo {tempo:.2f}x)")
        else:
            tmp.replace(out)
            print(f"      {d:.2f}s (fits slot {slot:.2f}s)")

    sfx_cues = [
        (SFX / "chime.wav", beats[0]["start"] + max(1.0, beats[0]["duration"] - 1.5), 0.35),
        (SFX / "clink.wav", beats[7]["start"] + 0.12, 0.30),
        (SFX / "bot_chime.wav", beats[9]["start"] + 0.02, 0.35),
        (SFX / "cliff.wav", beats[11]["start"] + max(0.5, beats[11]["duration"] * 0.42), 0.48),
        (SFX / "bot_chime.wav", beats[12]["start"] + 0.02, 0.30),
    ]

    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    idx = 0
    for i, b in enumerate(beats):
        wav_p = cn_dir / f"{i:02d}_{b['id']}.wav"
        cmd += ["-i", str(wav_p)]
        ms = int(round(b["start"] * 1000))
        filter_parts.append(f"[{idx}:a]adelay={ms}|{ms},volume=1.0[a{idx}]")
        idx += 1
    for sfx_p, start_s, vol in sfx_cues:
        cmd += ["-i", str(sfx_p)]
        ms = int(round(start_s * 1000))
        filter_parts.append(f"[{idx}:a]adelay={ms}|{ms},volume={vol}[a{idx}]")
        idx += 1

    mix_inputs = "".join(f"[a{k}]" for k in range(idx))
    filter_parts.append(f"{mix_inputs}amix=inputs={idx}:normalize=0:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=8[out]")
    new_vo = AUD / "v5_vo_zhcn.mp3"
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-t", str(total), "-c:a", "libmp3lame", "-q:a", "2", str(new_vo)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    src_mp4 = Path("export/antigravity_studio_v5.mp4")
    out_mp4 = Path("export/antigravity_studio_v5_zhcn.mp4")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(src_mp4),
            "-i", str(new_vo),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print(f"DONE: {out_mp4}")


if __name__ == "__main__":
    main()
