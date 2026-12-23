# Qwen3-TTS 1.7B

**Status: allowed, the main voice engine.** Free, local, Apache-2.0. It made every locked voice and all released AI lines. (EXP-01-K-010, EXP-01-D-002)

| Model | Size | Use |
|---|---|---|
| `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign` | 4.52 GB | new voice from a description |
| `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | 4.54 GB | clone from a clip plus its exact words |

- Setup that works: Python 3.12.10, `qwen-tts==0.1.1`, `torch==2.8.0+cu128`, `transformers==4.57.3`. Full list: `studio/voice/requirements.lock.txt`. Loads on `cuda:0` with `bfloat16`. Warnings about SoX and flash-attn were harmless.
- Measured on an RTX 3070 8 GB: 4.9 GB for one line, 6.5 GB for batches of 3; batches of 4 also ran. About 2.5 s of work per second of speech. 56 short takes fit into 7 minutes. Loading takes 1 to 2 minutes or more. (EXP-01-K-011)
- One card job at a time when films are rendering.
- Limits: no acting directions when cloning; takes copy the clip's mood; about 12.5 tokens per second of speech, so `max_new_tokens` 300 ends at about 24 s.
- Out of memory: run alone. Another batch size gives other takes.

Tools: `studio/voice/README.md`. Lessons: `knowledge/audio/voices.md`.
