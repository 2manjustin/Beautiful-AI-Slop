"""Zero-shot narrator voice clone (Chatterbox, MIT) - helper run with the TTS venv python.

    D:\\CornerBoothAI\\venv-tts\\Scripts\\python.exe scripts/tts_clone.py --job job.json

job.json:
    {"engine": "chatterbox" | "turbo",
     "prompt_wav": ".../voice_prompt.wav",           # conditioning prompt (24 kHz)
     "ref_wav": ".../voice_prompt.wav",              # similarity target (defaults to prompt_wav)
     "params": {"exaggeration": .., "cfg_weight": .., "temperature": ..},
     "takes": 3, "seed": 1000, "out_dir": "...",
     "items": [{"id": "p1_c1", "text": "spoken text"}, ...]}

For every item it renders `takes` takes (GPU, holding gpu_lock("voice") for the whole
batch only), then - with the GPU released - scores each take on CPU:
    sim = cosine(ECAPA(take), ECAPA(ref))   (speechbrain spkrec-ecapa-voxceleb)
    wer = word error rate of faster-whisper small.en transcript vs text
and keeps the best by sim * (1 - wer). Writes out_dir/{id}.wav (24 kHz mono) and
out_dir/result.json with scores, generation time and whisper word timestamps.

Also: --score list.json  (list of {"wav", "text"}) -> prints/writes metrics for arbitrary files.

The text-normalisation helpers at the top are stdlib-only so generate_audio.py (project
venv) can import them for caption alignment.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL_HOME = Path(os.environ.get("CORNERBOOTH_AI", r"D:\CornerBoothAI"))
os.environ.setdefault("HF_HOME", str(MODEL_HOME / "hf"))
os.environ.setdefault("TORCH_HOME", str(MODEL_HOME / "torch"))
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

SR = 24000

# ---------------------------------------------------------------- text normalisation (stdlib only)
_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen " \
        "sixteen seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n: int) -> list[str]:
    if n < 20:
        return [_ONES[n]]
    if n < 100:
        return [_TENS[n // 10]] + ([_ONES[n % 10]] if n % 10 else [])
    if n < 1000:
        return [_ONES[n // 100], "hundred"] + (num_words(n % 100) if n % 100 else [])
    if 1100 <= n <= 2099 and n % 100:                       # year / score style: 1520 -> fifteen twenty
        lo = n % 100
        return num_words(n // 100) + (["oh"] + num_words(lo) if lo < 10 else num_words(lo))
    if n < 1_000_000:
        return num_words(n // 1000) + ["thousand"] + (num_words(n % 1000) if n % 1000 else [])
    return list(str(n))


def norm_tokens(text: str) -> list[str]:
    """Lower-case spoken tokens: digits/times expanded, punctuation & apostrophes dropped."""
    t = text.lower().replace("’", "'")
    t = re.sub(r"\b(\d{1,2}):(\d{2})\b",
               lambda m: " ".join(num_words(int(m.group(1))) +
                                  ([] if m.group(2) == "00" else
                                   (["oh"] + num_words(int(m.group(2))) if m.group(2)[0] == "0"
                                    else num_words(int(m.group(2)))))), t)
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    t = re.sub(r"\d+", lambda m: " " + " ".join(num_words(int(m.group(0)))) + " ", t)
    t = t.replace("p.m.", "pm").replace("a.m.", "am").replace("%", " percent")
    t = re.sub(r"[-/]", " ", t)
    t = re.sub(r"[^a-z0-9' ]", " ", t).replace("'", "")
    return t.split()


def wer(ref: str, hyp: str) -> float:
    r, h = norm_tokens(ref), norm_tokens(hyp)
    if not r:
        return 0.0 if not h else 1.0
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(h)] / len(r)


def map_words(display_spoken: list[str], asr_words: list[dict]) -> list[tuple[float, float] | None]:
    """Map ASR word timings onto display words.

    display_spoken: the spoken form of each display word (same length as the caption words).
    asr_words: [{"word", "start", "end"}] from faster-whisper.
    Returns per display word (start, end) or None if it could not be placed.
    """
    dtok, downer = [], []
    for i, w in enumerate(display_spoken):
        for t in norm_tokens(w):
            dtok.append(t); downer.append(i)
    atok, atime = [], []
    for w in asr_words:
        toks = norm_tokens(w["word"])
        n = len(toks)
        for k, t in enumerate(toks):                       # split a multi-token ASR word evenly
            s = w["start"] + (w["end"] - w["start"]) * k / n
            e = w["start"] + (w["end"] - w["start"]) * (k + 1) / n
            atok.append(t); atime.append((s, e))
    ttime: list[tuple[float, float] | None] = [None] * len(dtok)
    sm = difflib.SequenceMatcher(None, dtok, atok, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                ttime[i1 + k] = atime[j1 + k]
        elif op == "replace":                              # misheard: spread the ASR span by characters
            s0, e0 = atime[j1][0], atime[j2 - 1][1]
            lens = [max(1, len(t)) for t in dtok[i1:i2]]
            tot, acc = sum(lens), 0
            for k, ln in enumerate(lens):
                ttime[i1 + k] = (s0 + (e0 - s0) * acc / tot, s0 + (e0 - s0) * (acc + ln) / tot)
                acc += ln
    out: list[tuple[float, float] | None] = [None] * len(display_spoken)
    for k, tt in enumerate(ttime):
        if tt is None:
            continue
        i = downer[k]
        out[i] = tt if out[i] is None else (min(out[i][0], tt[0]), max(out[i][1], tt[1]))
    return out


# ---------------------------------------------------------------- models (lazy, TTS venv only)
_scorer = {}


def _ecapa():
    if "ecapa" not in _scorer:
        from speechbrain.inference.speaker import EncoderClassifier
        from speechbrain.utils.fetching import LocalStrategy
        _scorer["ecapa"] = EncoderClassifier.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb", savedir=str(MODEL_HOME / "models" / "ecapa"),
            run_opts={"device": "cpu"}, local_strategy=LocalStrategy.COPY)
    return _scorer["ecapa"]


def _whisper():
    if "whisper" not in _scorer:
        from faster_whisper import WhisperModel
        _scorer["whisper"] = WhisperModel("small.en", device="cpu", compute_type="int8")
    return _scorer["whisper"]


def load_wav(path, sr=SR):
    import librosa
    y, _ = librosa.load(str(path), sr=sr, mono=True)
    return y


def embed(y24):
    import librosa
    import torch
    y16 = librosa.resample(y24, orig_sr=SR, target_sr=16000)
    with torch.no_grad():
        e = _ecapa().encode_batch(torch.from_numpy(y16).float()[None])[0, 0]
    return (e / e.norm()).numpy()


def transcribe(y24):
    import librosa
    y16 = librosa.resample(y24, orig_sr=SR, target_sr=16000).astype("float32")
    segs, _ = _whisper().transcribe(y16, language="en", beam_size=5, word_timestamps=True,
                                    condition_on_previous_text=False, vad_filter=False)
    words, text = [], []
    for s in segs:
        text.append(s.text)
        for w in s.words or []:
            words.append({"word": w.word.strip(), "start": round(float(w.start), 3), "end": round(float(w.end), 3)})
    return " ".join(t.strip() for t in text), words


def speech_span(y24, floor_db=-45.0):
    """(start, end) seconds of the region above floor_db relative to peak (10 ms frames)."""
    import numpy as np
    win = SR // 100
    n = len(y24) // win
    if n == 0:
        return 0.0, len(y24) / SR
    rms = np.sqrt((y24[: n * win].reshape(n, win) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms / (rms.max() + 1e-12))
    on = np.where(db > floor_db)[0]
    return on[0] * win / SR, (on[-1] + 1) * win / SR


def score(y24, text, ref_emb):
    import numpy as np
    hyp, words = transcribe(y24)
    sim = float(np.dot(embed(y24), ref_emb))
    w = wer(text, hyp)
    s, e = speech_span(y24)
    n = len(norm_tokens(text))
    return {"sim": round(sim, 4), "wer": round(w, 4), "wps": round(n / max(e - s, 1e-3), 3),
            "dur": round(len(y24) / SR, 3), "hyp": hyp, "words": words}


# ---------------------------------------------------------------- generation
def load_engine(engine: str):
    import torch
    if engine == "turbo":
        from chatterbox.tts_turbo import ChatterboxTurboTTS
        return ChatterboxTurboTTS.from_pretrained(device="cuda")
    from chatterbox.tts import ChatterboxTTS
    return ChatterboxTTS.from_pretrained(device="cuda")


def generate_takes(job: dict) -> dict[str, list]:
    """Render all takes for all items on the GPU (one lock hold). Returns id -> [(wav, secs, seed)]."""
    import numpy as np
    import torch
    sys.path.insert(0, str(HERE))
    from gpu_lock import gpu_lock
    params = dict(job.get("params") or {})
    takes = int(job.get("takes", 3))
    seed0 = int(job.get("seed", 1000))
    out: dict[str, list] = {}
    with gpu_lock(job.get("lock_owner", "voice")):
        t = time.time()
        model = load_engine(job.get("engine", "chatterbox"))
        model.prepare_conditionals(job["prompt_wav"], exaggeration=params.get("exaggeration", 0.5)) \
            if job.get("engine") != "turbo" else model.prepare_conditionals(job["prompt_wav"])
        print(f"[tts_clone] model loaded in {time.time() - t:.1f}s", flush=True)
        for it in job["items"]:
            res = []
            extra = int(it.get("takes", takes))
            for k in range(extra):
                seed = seed0 + 97 * k + int(it.get("seed_offset", 0))
                torch.manual_seed(seed); np.random.seed(seed % 2**32)
                t = time.time()
                with torch.inference_mode():
                    wav = model.generate(it["text"], **params)
                torch.cuda.synchronize()
                secs = time.time() - t
                res.append((wav.squeeze(0).float().cpu().numpy(), secs, seed))
                print(f"[tts_clone] {it['id']} take {k + 1}/{extra}: {len(res[-1][0]) / SR:.2f}s audio "
                      f"in {secs:.1f}s", flush=True)
            out[it["id"]] = res
        del model
        torch.cuda.empty_cache()
    return out


def run_job(job: dict) -> dict:
    import numpy as np
    import soundfile as sf
    out_dir = Path(job["out_dir"]); out_dir.mkdir(parents=True, exist_ok=True)
    rendered = generate_takes(job)
    ref_emb = embed(load_wav(job.get("ref_wav") or job["prompt_wav"]))
    max_wer = float(job.get("retry_wer", 0.15))
    results = {}
    retry = []
    for it in job["items"]:
        cands = []
        for k, (y, secs, seed) in enumerate(rendered[it["id"]]):
            sc = score(y, it["text"], ref_emb)
            sc.update(gen_seconds=round(secs, 2), seed=seed, take=k)
            sc["q"] = round(sc["sim"] * max(0.0, 1.0 - sc["wer"]), 4)
            cands.append((sc, y))
            if job.get("keep_takes"):
                sf.write(out_dir / f"{it['id']}__take{k}.wav", y, SR, subtype="PCM_16")
        results[it["id"]] = cands
        if min(c[0]["wer"] for c in cands) > max_wer and job.get("retries", 1) > 0:
            retry.append({**it, "seed_offset": 5000, "takes": 2})
    if retry:                                               # one extra round for lines that never came out clean
        print(f"[tts_clone] retrying {[r['id'] for r in retry]}", flush=True)
        more = generate_takes({**job, "items": retry})
        for it in retry:
            for k, (y, secs, seed) in enumerate(more[it["id"]]):
                sc = score(y, it["text"], ref_emb)
                sc.update(gen_seconds=round(secs, 2), seed=seed, take=100 + k)
                sc["q"] = round(sc["sim"] * max(0.0, 1.0 - sc["wer"]), 4)
                results[it["id"]].append((sc, y))
    summary = {}
    for iid, cands in results.items():
        best, y = max(cands, key=lambda c: c[0]["q"])
        sf.write(out_dir / f"{iid}.wav", y, SR, subtype="PCM_16")
        summary[iid] = {**best, "wav": str(out_dir / f"{iid}.wav"),
                        "takes": [{k: c[0][k] for k in ("take", "seed", "sim", "wer", "wps", "dur", "gen_seconds", "q")}
                                  for c in cands]}
        print(f"[tts_clone] {iid}: best take {best['take']} sim={best['sim']:.3f} wer={best['wer']:.2f} "
              f"wps={best['wps']:.2f}", flush=True)
    (out_dir / "result.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def score_files(items: list[dict], ref_wav: str) -> list[dict]:
    ref_emb = embed(load_wav(ref_wav))
    out = []
    for it in items:
        sc = score(load_wav(it["wav"]), it["text"], ref_emb)
        out.append({**it, **sc})
        print(f"{Path(it['wav']).name}: sim={sc['sim']:.3f} wer={sc['wer']:.2f} wps={sc['wps']:.2f}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job")
    ap.add_argument("--score", help="json list of {wav,text}; needs --ref")
    ap.add_argument("--ref")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.job:
        run_job(json.loads(Path(a.job).read_text(encoding="utf-8")))
    elif a.score:
        res = score_files(json.loads(Path(a.score).read_text(encoding="utf-8")), a.ref)
        if a.out:
            Path(a.out).write_text(json.dumps(res, indent=2), encoding="utf-8")
    else:
        ap.error("--job or --score required")


if __name__ == "__main__":
    main()
