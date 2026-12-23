"""Update Mom's 2 lines in Episode 1 v5 to an authentic Hong Kong/Chinese-English
accent (en-HK-YanNeural) with zero Blender re-render!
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

MOM_VOICE = "en-HK-YanNeural"
MOM_LINES = {
    "s2_mom_call": {
        "idx": 1,
        "text": "Leo, stop staring at that screen for one minute. Table four is waiting on hot dumplings.",
        "rate": "+2%",
        "pitch": "+0Hz",
    },
    "s8_mom_quiet": {
        "idx": 7,
        "text": "You skipped dinner again. I left extra pork dumplings on the counter. If you're going to stay up this late... don't waste your shot.",
        "rate": "-2%",
        "pitch": "-1Hz",
    },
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

    for bid, cfg in MOM_LINES.items():
        i = cfg["idx"]
        b = beats[i]
        slot = b["end"] - b["start"] - 0.12
        raw = AUD / f"{i:02d}_{bid}_hk_raw.mp3"
        out_wav = AUD / f"{i:02d}_{bid}.wav"

        print(f"Synthesizing {bid} with {MOM_VOICE}...")
        asyncio.run(synth(cfg["text"], raw, MOM_VOICE, cfg["rate"], cfg["pitch"]))

        tmp_wav = AUD / f"{i:02d}_{bid}_hk_tmp.wav"
        af = (
            "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-46dB,"
            "areverse,silenceremove=start_periods=1:start_duration=0.06:start_threshold=-46dB,areverse,"
            "highpass=f=75,"
            "equalizer=f=150:width_type=o:width=1.4:g=1.4,"
            "equalizer=f=3200:width_type=o:width=1.5:g=1.1,"
            "acompressor=threshold=-22dB:ratio=2.0:attack=8:release=90:makeup=1.6,"
            "alimiter=limit=0.95"
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), "-ac", "1", str(tmp_wav)],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        d = dur(tmp_wav)
        if d > slot:
            tempo = min(1.22, d / slot)
            print(f"  {bid}: {d:.2f}s > slot {slot:.2f}s -> gentle atempo {tempo:.3f}x")
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(tmp_wav), "-af", f"atempo={tempo:.4f}", "-ar", str(SR), "-ac", "1", str(out_wav)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            tmp_wav.unlink(missing_ok=True)
        else:
            tmp_wav.replace(out_wav)
        print(f"  {bid}: final {dur(out_wav):.2f}s (slot {slot:.2f}s)")

    # Re-mix full Episode 1 audio using original beat start times + SFX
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
        wav_p = AUD / f"{i:02d}_{b['id']}.wav"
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
    new_vo = AUD / "v5_vo_hk.mp3"
    cmd += ["-filter_complex", ";".join(filter_parts), "-map", "[out]", "-t", str(total), "-c:a", "libmp3lame", "-q:a", "2", str(new_vo)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Instant lossless video remux (no Blender re-render, no x264 re-encode!)
    src_mp4 = Path("export/antigravity_studio_v5.mp4")
    out_mp4 = Path("export/antigravity_studio_v5_mom_hk.mp4")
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
