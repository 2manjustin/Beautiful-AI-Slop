"""shared by the tools: where things are, the locked voices, the spoken spelling"""
import json, os, pathlib, re
KIT = pathlib.Path(__file__).resolve().parents[1]
MODELS = pathlib.Path(os.environ.get("VOICE_MODELS", KIT / "models"))      # folder that holds the two Qwen3-TTS model folders
BASE, DESIGN = "Qwen3-TTS-12Hz-1.7B-Base", "Qwen3-TTS-12Hz-1.7B-VoiceDesign"
LANGUAGE = {"leo": "English"}                                             # everyone else: "Chinese" keeps the approved accent, also for English words
PITCH = {"leo": 182, "mom": 222}                                          # middle pitch of the locked clips in Hz

def voice(name):
    d = KIT / "voices" / name
    return str(d / "voice.wav"), json.loads((d / "voice.json").read_text(encoding="utf8"))["text"]

def spoken(text):
    """written words -> spoken spelling (pronunciations.json); longest first, whole words only"""
    m = {k: v for k, v in json.loads((KIT / "pronunciations.json").read_text(encoding="utf8")).items() if k != "_"}
    for k in sorted(m, key=len, reverse=True): text = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", m[k], text)
    return text

def load(name):
    p = MODELS / name
    if not (p / "model.safetensors").exists(): raise SystemExit(f"Model missing: {p}\nDownload it (see MODELS.md) or set VOICE_MODELS to the folder that holds it.")
    import torch
    from qwen_tts import Qwen3TTSModel
    return Qwen3TTSModel.from_pretrained(str(p), device_map="cuda:0", dtype=torch.bfloat16)
