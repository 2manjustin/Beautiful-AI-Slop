"""Generate narration voiceovers (mp3 + word-timing json) for every clip.

Usage:  python scripts/generate_audio.py [--parts 1 2 3 4] [--force] [--voice NAME] [--rate +8%]

For each clip writes assets/voiceover/{clip_id}.mp3 and {clip_id}.json:
    {"text": str, "duration": float, "words": [{"text", "start", "end"}, ...]}
Times are seconds relative to the start of the (silence-trimmed) mp3.

Primary engine: edge-tts with WordBoundary events. Fallback (no network):
Windows SAPI via PowerShell, with word timings estimated by character count.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FFMPEG, VOICEOVER, episode_parts, load_episode, probe_duration  # noqa: E402

VOICE_CHAIN = ["en-US-AndrewMultilingualNeural", "en-US-GuyNeural", "en-US-ChristopherNeural"]
DEFAULT_RATE = "+8%"
SR = 24000            # decode rate for analysis
OUT_SR = 48000
LEAD_PAD = 0.05       # seconds of silence kept before first sound
TAIL_PAD = 0.12       # seconds kept after last sound
SIL_DB = -60.0        # silence threshold (dBFS) for trimming. (-42 cut soft onsets like the "th" of
                      # "three" and final fricatives such as "booth"/"month"; edge-tts' floor is ~-94 dBFS)
TARGET_LUFS = -19.0   # every clip is loudness-matched to this integrated loudness (EBU R128)...
PEAK_CEIL_DB = -2.0   # ...with a transparent zero-latency peak limiter keeping sample peaks below this
TICKS = 10_000_000    # edge-tts offsets are 100 ns ticks

# Display-word -> spoken form (TTS only; captions keep the display word).
SPOKEN_OVERRIDES = {
    "3:30": "three thirty",
}


def spoken_form(word: str) -> str:
    core = word.strip(".,!?;:")
    if core in SPOKEN_OVERRIDES:
        return word.replace(core, SPOKEN_OVERRIDES[core])
    if word.startswith("..."):           # leading ellipsis confuses some voices
        return word[3:]
    return word


def norm_key(s: str) -> str:
    return re.sub(r"[^0-9a-z]", "", s.lower())


# ---------------------------------------------------------------- audio utils
def decode_pcm(data: bytes | None = None, path: Path | None = None) -> np.ndarray:
    src = ["-i", str(path)] if path else ["-i", "pipe:0"]
    out = subprocess.run(
        [FFMPEG, "-v", "error", *src, "-f", "s16le", "-ac", "1", "-ar", str(SR), "pipe:1"],
        input=data, capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, dtype=np.int16).astype(np.float32) / 32768.0


def trim_bounds(pcm: np.ndarray) -> tuple[int, int]:
    """Return (start, end) sample indices of the non-silent region incl. pads."""
    win = int(SR * 0.01)
    n = len(pcm) // win
    if n == 0:
        return 0, len(pcm)
    rms = np.sqrt(np.mean(pcm[: n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    thr = max(SIL_DB, 20 * np.log10(float(np.max(np.abs(pcm))) + 1e-12) - 56)   # relative guard for noisy SAPI
    loud = np.where(db > thr)[0]
    if len(loud) == 0:
        return 0, len(pcm)
    s = max(0, loud[0] * win - int(LEAD_PAD * SR))
    e = min(len(pcm), (loud[-1] + 1) * win + int(TAIL_PAD * SR))
    return s, e


def measure_lufs(pcm: np.ndarray) -> float:
    """Integrated loudness (LUFS) of mono float PCM at SR via ffmpeg's ebur128 filter."""
    res = subprocess.run(
        [FFMPEG, "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
         "-af", "ebur128", "-f", "null", "-"],
        input=pcm.astype("<f4").tobytes(), capture_output=True,
    ).stderr.decode("utf-8", "replace")
    m = re.findall(r"I:\s+(-?[\d.]+|-inf)\s+LUFS", res)
    try:
        return float(m[-1])
    except (IndexError, ValueError):
        return float("-inf")


def peak_limit(x: np.ndarray, ceiling: float) -> np.ndarray:
    """Offline (zero-latency, timing-preserving) peak limiter: windowed-min gain, Hann-smoothed."""
    from numpy.lib.stride_tricks import sliding_window_view
    g = np.minimum(1.0, ceiling / np.maximum(np.abs(x), 1e-9))
    if g.min() >= 1.0:
        return x
    w = int(0.004 * SR)
    gm = sliding_window_view(np.pad(g, (w, w), mode="edge"), 2 * w + 1).min(axis=1)
    k = np.hanning(2 * w + 3)[1:-1]
    gs = np.convolve(np.pad(gm, (w, w), mode="edge"), k / k.sum(), mode="valid")
    return np.clip(x * gs, -ceiling, ceiling)


def encode_mp3(pcm: np.ndarray, out: Path) -> None:
    pcm = pcm.astype(np.float64)
    lufs = measure_lufs(pcm)
    if np.isfinite(lufs) and lufs > -70:
        pcm = pcm * 10 ** ((TARGET_LUFS - lufs) / 20)  # loudness-match all clips
    else:                                              # too short to gate: fall back to peak normalisation
        pcm = pcm * (10 ** (PEAK_CEIL_DB / 20) / (float(np.max(np.abs(pcm))) or 1.0))
    pcm = peak_limit(pcm, 10 ** (PEAK_CEIL_DB / 20)).astype(np.float32)
    fade = int(0.008 * SR)
    if len(pcm) > 2 * fade:
        ramp = np.linspace(0, 1, fade, dtype=np.float32)
        pcm[:fade] *= ramp
        pcm[-fade:] *= ramp[::-1]
    raw = (np.clip(pcm, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "pipe:0",
         "-ar", str(OUT_SR), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "160k", str(out)],
        input=raw, check=True,
    )


# ---------------------------------------------------------------- edge-tts
async def _edge_synth(text: str, voice: str, rate: str):
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    audio = bytearray()
    bounds = []
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            st = chunk["offset"] / TICKS
            bounds.append((chunk["text"], st, st + chunk["duration"] / TICKS))
    if not audio:
        raise RuntimeError("edge-tts returned no audio")
    return bytes(audio), bounds


def align_words(display: list[str], bounds: list[tuple[str, float, float]]) -> list[dict]:
    """Map edge-tts boundary events onto display words via a character stream."""
    stream, owner = [], []
    for i, w in enumerate(display):
        for ch in norm_key(spoken_form(w)):
            stream.append(ch)
            owner.append(i)
    stream_s = "".join(stream)
    times: list[list[float]] = [[] for _ in display]
    cursor = 0
    for btext, st, en in bounds:
        key = norm_key(btext)
        if not key:
            continue
        pos = stream_s.find(key, cursor)
        if pos < 0:
            continue
        for idx in set(owner[pos: pos + len(key)]):
            times[idx] += [st, en]
        cursor = pos + len(key)
    words = []
    for i, w in enumerate(display):
        if times[i]:
            words.append({"text": w, "start": min(times[i]), "end": max(times[i])})
        else:
            words.append({"text": w, "start": None, "end": None})
    # interpolate any unmatched words between neighbours
    for i, wd in enumerate(words):
        if wd["start"] is None:
            prev_end = next((words[j]["end"] for j in range(i - 1, -1, -1) if words[j]["end"] is not None), 0.0)
            nxt = next((words[j]["start"] for j in range(i + 1, len(words)) if words[j]["start"] is not None), prev_end + 0.3)
            wd["start"], wd["end"] = prev_end, max(prev_end, nxt)
    return words


# ---------------------------------------------------------------- SAPI fallback
def sapi_synth(text: str, wav: Path) -> None:
    txt = wav.with_suffix(".txt")
    txt.write_text(text, encoding="utf-8")
    ps = (
        "Add-Type -AssemblyName System.Speech;"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        "try { $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::Male) } catch {};"
        "$s.Rate = 1;"
        f"$s.SetOutputToWaveFile('{wav}');"
        f"$s.Speak([IO.File]::ReadAllText('{txt}'));"
        "$s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], check=True)


def proportional_words(display: list[str], t0: float, t1: float) -> list[dict]:
    weights = [len(norm_key(spoken_form(w))) + 2 + (3 if w[-1] in ".,!?" else 0) for w in display]
    total = sum(weights)
    words, t = [], t0
    for w, wt in zip(display, weights):
        d = (t1 - t0) * wt / total
        words.append({"text": w, "start": t, "end": t + d * 0.92})
        t += d
    return words


# ---------------------------------------------------------------- per clip
def make_clip(clip_id: str, text: str, voices: list[str], rate: str) -> str:
    VOICEOVER.mkdir(parents=True, exist_ok=True)
    mp3 = VOICEOVER / f"{clip_id}.mp3"
    js = VOICEOVER / f"{clip_id}.json"
    display = text.split()
    tts_text = " ".join(spoken_form(w) for w in display)

    engine = None
    for voice in voices:
        try:
            audio, bounds = asyncio.run(_edge_synth(tts_text, voice, rate))
            pcm = decode_pcm(audio)
            s, e = trim_bounds(pcm)
            lead = s / SR
            words = align_words(display, bounds)
            for w in words:
                w["start"] -= lead
                w["end"] -= lead
            engine = voice
            break
        except Exception as exc:  # network / voice unavailable
            print(f"  [{clip_id}] edge-tts {voice} failed: {exc}")
    if engine is None:
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "sapi.wav"
            sapi_synth(tts_text, wav)
            pcm = decode_pcm(path=wav)
        s, e = trim_bounds(pcm)
        words = proportional_words(display, LEAD_PAD, (e - s) / SR - TAIL_PAD)
        engine = "SAPI"

    encode_mp3(pcm[s:e].copy(), mp3)
    duration = round(probe_duration(mp3), 3)
    for w in words:
        w["start"] = round(min(max(w["start"], 0.0), duration), 3)
        w["end"] = round(min(max(w["end"], w["start"]), duration), 3)
    js.write_text(json.dumps({"text": text, "duration": duration, "words": words},
                             indent=2, ensure_ascii=False), encoding="utf-8")
    return engine


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parts", nargs="+", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--voice", default=None, help="override voice (falls back to chain)")
    ap.add_argument("--rate", default=DEFAULT_RATE)
    args = ap.parse_args()

    parts = args.parts or episode_parts()
    voices = ([args.voice] if args.voice else []) + [v for v in VOICE_CHAIN if v != args.voice]
    for part in parts:
        ep = load_episode(part)
        for clip in ep["clips"]:
            cid, text = clip["id"], (clip.get("voiceover") or "").strip()
            if not text:
                continue
            if not args.force and (VOICEOVER / f"{cid}.mp3").exists() and (VOICEOVER / f"{cid}.json").exists():
                print(f"skip {cid} (exists)")
                continue
            engine = make_clip(cid, text, voices, args.rate)
            d = json.loads((VOICEOVER / f"{cid}.json").read_text(encoding="utf-8"))["duration"]
            print(f"wrote {cid}: {d:.2f}s via {engine}")


if __name__ == "__main__":
    main()
