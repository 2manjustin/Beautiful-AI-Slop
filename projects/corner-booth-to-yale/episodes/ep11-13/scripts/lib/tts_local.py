"""tts_local.py JOB.json : n takes of one line in an approved, locked voice (run by build_audio.py inside VoiceStudio's Python)"""
import json, sys, torch, soundfile as sf
sys.path.insert(0, "D:/AI slop for claude/VoiceStudio/scripts"); from common import load, ROOT
j = json.load(open(sys.argv[1], encoding="utf8")); d = f"{ROOT}/voices/{j['who']}"; m = load("Qwen3-TTS-12Hz-1.7B-Base")
p = m.create_voice_clone_prompt(ref_audio=d + "/voice.wav", ref_text=json.load(open(d + "/voice.json", encoding="utf8"))["text"], x_vector_only_mode=False); torch.manual_seed(j["seed"])
ws, sr = m.generate_voice_clone(text=[j["text"]] * j["n"], language=[j["language"]] * j["n"], voice_clone_prompt=p * j["n"], max_new_tokens=300)
for k, w in enumerate(ws): sf.write(f"{j['out']}{k + 1}.wav", w, sr); print(f"take {k + 1}: {len(w) / sr:.2f} s", flush=True)
