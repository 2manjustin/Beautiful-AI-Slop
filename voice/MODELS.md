# Models and setup

All free and local. "Checked" says where the licence was read. Look at the model page again before a big commercial use.

| Used for | Name and version | Licence, checked | Get it from |
|---|---|---|---|
| Speaking in a locked voice | `Qwen3-TTS-12Hz-1.7B-Base`, revision `fd4b254389122332181a7c3db7f27e918eec64e3`, about 4.5 GB | Apache-2.0, model's own README | huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base |
| Inventing a voice | `Qwen3-TTS-12Hz-1.7B-VoiceDesign`, revision `5ecdb67327fd37bb2e042aab12ff7391903235d3`, about 4.5 GB | Apache-2.0, model's own README | huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign |
| Program for both | `qwen-tts` 0.1.1 | Apache-2.0, package | pip; github.com/Qwen/Qwen3-TTS |
| Turning an angry recording into a character | `chatterbox-tts` 0.1.7 and its model. Puts an inaudible "made by AI" mark in the sound. | MIT, package; for the model: project notes only | pip; github.com/resemble-ai/chatterbox; huggingface.co/ResembleAI/chatterbox |
| Checking words | `openai-whisper` 20250625, model `base` (145 MB) | MIT, package | pip; github.com/openai/whisper; the model downloads itself on first use |
| Scoring anger (optional) | Earshot 1.0.0, commit `613c867` (commit from project notes) | MIT, licence file. **Someone else's program: not copied here.** | github.com/Leonxlnx/earshot |
| used by Earshot | `laion/larger_clap_general` (`ada0c23`) and `MIT/ast-finetuned-audioset-10-10-0.4593` (`f826b80`) | **licence not recorded here** | huggingface.co |

Spare, not used for the locked voices: VoxCPM2 (Apache-2.0 by project notes, `voxcpm` 2.0.3 with torch 2.8.0). It accepts directions such as "(tired, flat)". It ran on the MacBook.

Turned down: Kokoro and Windows voices (robotic), Chatterbox speaking whole lines by itself (rejected by ear), Fish S2 Pro and IndexTTS-2 (licence), Seed-VC (GPL-3.0, not tried).

## Setup
Use three separate Python environments. Their needs clash. Keep them, the models and the caches off drive C.

**1. Voice Python** (Python 3.12.10; the exact list is `requirements_voice.lock.txt`)
```bash
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install qwen-tts==0.1.1 transformers==4.57.3 soundfile
hf download Qwen/Qwen3-TTS-12Hz-1.7B-Base        --revision fd4b254389122332181a7c3db7f27e918eec64e3 --local-dir models/Qwen3-TTS-12Hz-1.7B-Base
hf download Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign --revision 5ecdb67327fd37bb2e042aab12ff7391903235d3 --local-dir models/Qwen3-TTS-12Hz-1.7B-VoiceDesign
```
Set `VOICE_MODELS` to that `models` folder. Never add models to the repository.

**2. Checking Python** (3.13 was used): `pip install openai-whisper==20250625 numpy`

**3. Chatterbox Python** (only for screams): `pip install chatterbox-tts==0.1.7 "setuptools<81"`. This PC has torch 2.6.0 and setuptools 80.10.2. Download the model once and set `CHATTERBOX_MODEL` to the folder with `s3gen.safetensors`.

**4. Earshot** (optional): install it from its page in its own Python. Set `EARSHOT_DIR` to a folder for its models. The first time, add `--online` so it can fetch them:
```bash
python listen_mad.py scores.json "../out/ep05/*.wav" --online
```

These commands were put together from the installed versions. Nothing was installed again to test them.

## Speed on an RTX 3070 with 8 GB (project notes)
One take at a time needs 4.9 GB, three at a time 6.5 GB. Four also worked. About 2.5 seconds of work per second of speech when the card is free.
