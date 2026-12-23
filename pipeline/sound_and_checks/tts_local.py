"""tts_local.py JOB.json : some takes of one line in an approved voice. Started by build_audio.py inside the Python of VoiceStudio.
Not run in the tests: it needs the graphics card, VoiceStudio and its model."""
import json, sys

import soundfile, torch

job = json.load(open(sys.argv[1], encoding="utf-8"))
sys.path.insert(0, job["home"] + "/scripts")
from common import load      # VoiceStudio's own common.py

voice = f"{job['home']}/voices/{job['who']}"
model = load("Qwen3-TTS-12Hz-1.7B-Base")
text = json.load(open(voice + "/voice.json", encoding="utf-8"))["text"]
prompt = model.create_voice_clone_prompt(ref_audio=voice + "/voice.wav", ref_text=text, x_vector_only_mode=False)
torch.manual_seed(job["seed"])
n = job["n"]
waves, rate = model.generate_voice_clone(text=[job["text"]] * n, language=[job["language"]] * n, voice_clone_prompt=prompt * n, max_new_tokens=300)
for k, w in enumerate(waves):
    soundfile.write(f"{job['out']}{k + 1}.wav", w, rate)
    print(f"take {k + 1}: {len(w) / rate:.2f} s", flush=True)
