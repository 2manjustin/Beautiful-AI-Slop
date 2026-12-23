"""tts_local.py JOB.json : n takes of one line in an approved, locked voice (started by build_audio.py with the voice_python of machine.local.json).
JOB: text, language, seed, n, out (start of the file names), voice_dir (voice.wav + voice.json with "text"), models (folder with the Qwen3-TTS models)"""
import json, sys, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
j = json.load(open(sys.argv[1], encoding="utf8")); d = j["voice_dir"]; m = Qwen3TTSModel.from_pretrained(j["models"] + "/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
p = m.create_voice_clone_prompt(ref_audio=d + "/voice.wav", ref_text=json.load(open(d + "/voice.json", encoding="utf8"))["text"], x_vector_only_mode=False); torch.manual_seed(j["seed"])
ws, sr = m.generate_voice_clone(text=[j["text"]] * j["n"], language=[j["language"]] * j["n"], voice_clone_prompt=p * j["n"], max_new_tokens=300)
for k, w in enumerate(ws): sf.write(f"{j['out']}{k + 1}.wav", w, sr); print(f"take {k + 1}: {len(w) / sr:.2f} s", flush=True)
