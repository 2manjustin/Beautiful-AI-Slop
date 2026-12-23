"""Final Episode 1 v5 Voice Polish:
- Leo: natural American-English en-US-AndrewMultilingualNeural (authentic contrast!)
- Family (Mom, Grandma, Grandpa, Mr. Wu, Bao-Bot): keep loved zh-CN-* accents,
  regenerate Mom/Grandma with slightly faster NATIVE rate (avoid FFmpeg atempo artifacts),
  and apply warm cinematic restaurant-room vocal mastering (gentle high-shelf rolloff,
  warm low-mid, soft 1.6:1 compression, subtle 28ms room air echo).
"""

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path("antigravity_studio_v5")
AUD = ROOT / "audio"
CN_DIR = AUD / "zh_cn"
SFX = ROOT / "sfx"
SR = 44100

# Only regenerate lines that previously needed >1.12x atempo, so neural engine handles pace natively!
REGEN_NATIVE = {
    "s2_mom_call": ("zh-CN-XiaoxiaoNeural", "+10%", "+0Hz", "Leo, stop staring at that screen for one minute. Table four is waiting on hot dumplings."),
    "s4_grandma": ("zh-CN-liaoning-XiaobeiNeural", "+16%", "-3Hz", "Sit down and eat first, Leo. Your books are not going to run away."),
    "s8_mom_quiet": ("zh-CN-XiaoxiaoNeural", "+18%", "-1Hz", "You skipped dinner again. I left extra pork dumplings on the counter. If you're going to stay up this late... don't waste your shot."),
}

# Warm cinematic in-room vocal chain (reduces dry/digital TTS harshness!)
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

    fin_dir = AUD / "final_mix"
    fin_dir.mkdir(exist_ok=True)

    for i, b in enumerate(beats):
        bid = b["id"]
        spk = b["speaker"]
        slot = max(1.0, b["end"] - b["start"] - 0.12)
        out = fin_dir / f"{i:02d}_{bid}.wav"

        if spk == "LEO":
            # Use original natural American-English AndrewMultilingual raw MP3!
            src_raw = AUD / f"{i:02d}_{bid}_raw.mp3"
            print(f"  [{i+1:02d}/13] {bid} (LEO -> natural AndrewMultilingual)")
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(src_raw), "-af", WARM_AF, "-ar", str(SR), "-ac", "1", str(out)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            print(f"      {dur(out):.2f}s (slot {slot:.2f}s)")
            continue

        if bid in REGEN_NATIVE:
            voice, rate, pitch, txt = REGEN_NATIVE[bid]
            src_raw = fin_dir / f"{i:02d}_{bid}_native_raw.mp3"
            print(f"  [{i+1:02d}/13] {bid} ({spk} -> native {voice} @ {rate})")
            asyncio.run(synth(txt, src_raw, voice, rate, pitch))
        else:
            src_raw = CN_DIR / f"{i:02d}_{bid}_raw.mp3"
            print(f"  [{i+1:02d}/13] {bid} ({spk} -> warm-mastered zh-CN)")

        tmp = fin_dir / f"{i:02d}_{bid}_tmp.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(src_raw), "-af", WARM_AF, "-ar", str(SR), "-ac", "1", str(tmp)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        d = dur(tmp)
        if d > slot:
            tempo = min(1.12, d / slot)
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(tmp), "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "1", str(out)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            tmp.unlink(missing_ok=True)
            print(f"      {d:.2f}s -> tiny atempo {tempo:.2f}x -> {dur(out):.2f}s")
        else:
            tmp.replace(out)
            print(f"      {d:.2f}s (clean native fit, slot {slot:.2f}s)")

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
        wav_p = fin_dir / f"{i:02d}_{b['id']}.wav"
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
    new_vo = AUD / "v5_vo_final.mp3"
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-t", str(total), "-c:a", "libmp3lame", "-q:a", "2", str(new_vo)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    src_mp4 = Path("export/antigravity_studio_v5.mp4")
    out_mp4 = Path("export/antigravity_studio_v5_final.mp4")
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
