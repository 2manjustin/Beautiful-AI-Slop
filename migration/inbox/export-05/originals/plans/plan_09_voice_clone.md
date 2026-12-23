# Plan: clone the reference narrator voice for generate_audio.py

## What I found (read-only)
- Project: `...\scratch-2026-12-20-2784e1`. `scripts/generate_audio.py` = edge-tts (AndrewMultilingual, +8%) -> trim (SIL_DB -60, LEAD 0.05 / TAIL 0.12) -> `encode_mp3` (-19 LUFS, -2 dB peak limiter, 48 kHz mp3 160k) -> json `{text,duration,words[{text,start,end}]}`. CLI: `--parts --force --voice --rate`.
- `gpu_lock.py`: atomic `<project>/gpu.lock` file, stale after 45 min or if the owner pid is dead. Currently free.
- 20 VO lines across 4 parts (p1_c1 = the reference line with an extra "And"). `config/STORY_READY` does not exist yet.
- GPU: RTX 3070, ~0.7 GB in use. D: has 283 GB free. Python 3.12.10.
- `chatterbox-tts 0.1.7` (MIT) is on PyPI and includes Chatterbox + Chatterbox-Turbo. It pins torch==2.6.0, torchaudio==2.6.0, numpy<2 (py<3.13), transformers==5.2.0, diffusers==0.29.0, gradio==6.8.0 (not needed), librosa 0.11, s3tokenizer, resemble-perth, conformer, safetensors 0.5.3, pyloudnorm, omegaconf, spacy-pkuseg, pykakasi.
- (Before plan mode started, I downloaded the wheel's metadata into the scratchpad `dl\` folder. That's my only change so far.)

## 1. TTS venv (D:\CornerBoothAI\venv-tts)
- `python -m venv D:\CornerBoothAI\venv-tts`. Set `HF_HOME=D:\CornerBoothAI\hf` and `TORCH_HOME=D:\CornerBoothAI\torch` for every call.
- `pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu124`.
- `pip install chatterbox-tts==0.1.7 --no-deps`, then install its runtime deps without gradio: numpy<2, librosa==0.11.0, s3tokenizer, transformers==5.2.0, diffusers==0.29.0, resemble-perth, conformer==0.3.2, safetensors==0.5.3, pyloudnorm, omegaconf, pykakasi==2.3.0, spacy-pkuseg (skip it if it won't build; it's only used for Chinese), huggingface_hub.
- Eval and prep tools in the same venv: demucs (MIT), resemblyzer (Apache-2.0), speechbrain (Apache-2.0, ECAPA spkrec-ecapa-voxceleb), faster-whisper, soundfile, noisereduce (MIT).
- Models come only from the authors' HF repos: ResembleAI/chatterbox, ResembleAI/chatterbox-turbo, speechbrain/spkrec-ecapa-voxceleb, and demucs htdemucs from the official demucs release URL.

## 2. Voice prompt (task 1)
- ffmpeg: mp4 -> 44.1 kHz stereo wav -> demucs `htdemucs --two-stems vocals` (GPU, inside `gpu_lock("voice")`).
- Trim the vocals to 0.52-6.94 s (about 0.1 s margin around 0.62-6.84 s). Check the cut with faster-whisper word timestamps so "in." keeps its tail.
- Light denoise: noisereduce with a stationary profile from non-speech parts of the vocal stem, prop_decrease ~0.5. Add a high-pass at 70 Hz.
- Write `assets/reference/voice_prompt.wav` (24 kHz mono, the S3Gen rate; Chatterbox resamples internally) and `voice_prompt.txt` ("Everyone's got a dream school. Mine is Yale and this corner booth is where I'm building my ticket in.").
- Also keep the full-band vocal stem as the similarity target: `scratchpad\voice\ref_vocals.wav`.

## 3. Evaluation (task 2) -> scratchpad\voice\eval\
- Test lines: (a) the reference line, (b) p1_c3 "Ten equations done, then the dinner rush hits...", (c) p4_c3 "It says congratulations. I got into Yale."
- Candidates (MIT/Apache-licensed and fit in 8 GB):
  1. Chatterbox (original 0.5B, MIT): grid over exaggeration {0.5, 0.7, 0.9} x cfg_weight {0.3, 0.5} x temperature {0.8}, with 2 seeds.
  2. Chatterbox-Turbo (350M, MIT): temperature {0.7, 0.9} (Turbo has no exaggeration/cfg), 2 seeds; paralinguistic tags off.
  3. Stretch goal if time allows: Higgs Audio v2 (Apache-2.0; 3B is tight on 8 GB) or IndexTTS2 (its license restricts commercial use, so it's only a reference point). Zonos v0.1 (Apache) is a fallback third candidate.
- Baseline: the current edge-tts p1_c1.mp3 plus edge-tts renders of (b) and (c).
- Metrics, in `scripts/voice_eval.py` (kept under scratchpad unless it is reused):
  - Speaker similarity: cosine to the ref vocals with both resemblyzer and ECAPA; report both and rank on ECAPA.
  - WER: faster-whisper small.en (numpy input), normalized text.
  - Pace: words/s over the speech span, compared with the reference's ~3.1.
  - Also F0 median and range (pyin) and RTF / seconds per line.
- Selection score: ECAPA sim x (1 - WER) x pace penalty (|wps - 3.1| > 0.5 is penalized). I'll also listen-check via the stats (pitch range for "energetic").
- Optional post: gentle EQ match to the ref vocals' long-term spectrum (smoothed 1/3-octave curve, clamped to ±4 dB, applied with a linear-phase FIR), plus a -50 dBFS room-tone bed taken from the denoise residual. I'll keep it only if ECAPA similarity doesn't drop.
- GPU: one `gpu_lock("voice")` per candidate batch, released between batches; `torch.cuda.empty_cache()` before releasing.

## 4. Integration (task 3)
- New `scripts/tts_clone.py`, run with the venv-tts python:
  - Input: JSON job file `{prompt_wav, ref_vocals, items:[{id,text}], takes, params, out_dir}`.
  - Loads the chosen model once and holds `gpu_lock("voice")` per batch (one part = one batch). It imports gpu_lock from the scripts dir.
  - For each line it makes N takes (default 3), scores each (ECAPA sim x (1-WER)) using faster-whisper inside the venv, and picks the best. If the WER of every take is over 0.15, it makes 2 more.
  - Output: a 24 kHz wav per id plus a `result.json` with whisper word timestamps for the chosen take, its scores, and the generation time.
- `scripts/generate_audio.py` changes (the edge path is unchanged):
  - Add `--engine {clone,edge}` with clone as the default; existing flags still work. `--voice` and `--rate` apply to edge only. Add `--takes` (default 3) and `--tts-python` (default `D:\CornerBoothAI\venv-tts\Scripts\python.exe`, env `TTS_PYTHON`).
  - Clone path: collect all lines that need generating -> one subprocess call per part -> for each clip: decode the wav at SR, apply the optional EQ/room tone, then `trim_bounds` (the -60 dB floor keeps word tails; the clone's noise floor is checked, with a relative -50 dB guard as for SAPI) -> `encode_mp3` (-19 LUFS) -> map the whisper words onto the manifest display words.
  - Word mapping: a new `map_whisper_words(display, whisper_words)`. It reuses the char-stream approach of `align_words` (whisper words used as bounds) and falls back to difflib on normalized tokens. Numbers ("3:30" vs "three thirty", "fifteen-twenty") go through `spoken_form` and are normalized the same way on both sides. Unmatched words are interpolated. Then shift by the trim lead and clamp, as now.
  - If the clone engine fails (venv missing or a CUDA error), it prints a warning and falls back to edge for that clip.

## 5. Validation (task 4)
- Run the clone engine on all current-config lines with the output dir redirected to `C:\Users\justi\AppData\Local\Temp\claude\s\164568186216\scratchpad\voice\` (a hidden `--out-dir` flag in generate_audio.py), and render edge-tts to the same place for the baseline.
- Report: per line, ECAPA/resemblyzer sim of clone vs ref and edge vs ref, WER, words/s, and generation seconds. Check the json schema and that captions are word-for-word the manifest text.
- Then: if `config/STORY_READY` exists, run `generate_audio.py --parts 1 2 3 4 --force` into assets/voiceover. If not, poll every 60 s for up to 25 min, then run. If it still doesn't appear, stop and report.
- No edits to config/, render_episode.py, or generate_clips.py.

## Progress so far (execution paused when plan mode came back on)
- Created `D:\CornerBoothAI\venv-tts` (Python 3.12). Background task bkpp1y735 is still running: `pip install torch==2.6.0 torchaudio==2.6.0` from download.pytorch.org/whl/cu124. I left it running and did not stop it.
- Extracted the reference audio to `scratchpad\voice\prep\ref_full.wav` (44.1 kHz stereo; the source is AAC 48 kHz stereo).
- Wrote `scratchpad\voice\tools\prep_voice.py` (demucs htdemucs, shifts=4, under gpu_lock -> noisereduce on the vocal stem -> 70 Hz high-pass -> trim 0.50-6.98 s -> 24 kHz voice_prompt plus raw ref vocals). It has not been run yet.
- Checked the Chatterbox 0.1.7 API:
  - Turbo: `ChatterboxTurboTTS.from_pretrained(device)` (HF_TOKEN optional). `generate(text, audio_prompt_path, temperature=0.8, top_k=1000, top_p=0.95, repetition_penalty=1.2, norm_loudness=True)`. The prompt must be over 5 s, which ours is (about 6.5 s).
  - Original: `generate(text, audio_prompt_path, exaggeration=0.5, cfg_weight=0.5, temperature=0.8, repetition_penalty=1.2, min_p=0.05, top_p=1.0)`.
  - `punc_norm` maps "..." and ":" to commas, so "3:30" still needs spoken_form -> "three thirty". The output sample rate is model.sr (24 kHz).
- Dependency notes: demucs 4.0.1 deps are dora-search, einops, julius, lameenc, openunmix, pyyaml, tqdm, with no torchaudio cap in the minimal requirements. Resemblyzer needs webrtcvad, so I'll use `webrtcvad-wheels` on Windows and install `--no-deps` to skip the bogus `typing` dep.
- Plan detail: whisper inside venv-tts runs on CPU int8 (small.en) to avoid ctranslate2 CUDA DLL issues. The word mapper uses character-level difflib alignment, with the same number-to-words normalization applied on both sides.

## Risks
- torch 2.6 cu124 on Windows works; perth watermarker needs nothing special. Chatterbox's own watermark is inaudible and is fine to keep.
- Windows has no `triton`, which is fine for Chatterbox.
- Clip prompt is only 6.2 s, while Chatterbox recommends about 10 s. It works, but similarity may be lower. I could concatenate the speech twice as a fallback test.
