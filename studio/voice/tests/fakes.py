"""Stand-ins for torch, qwen_tts, soundfile, whisper and chatterbox. They make no speech: they write down every model call, so
the tests can compare what our tools ask for with what the original, approved scripts asked for."""
from pathlib import Path

FILES = {
"torch/__init__.py": '''
import json, os
bfloat16 = "bfloat16"; seed = None
def log(**k): open(os.environ["FAKE_LOG"], "a", encoding="utf-8").write(json.dumps(k, ensure_ascii=False) + "\\n")
def manual_seed(s): global seed; seed = s
def set_num_threads(n): pass
def cat(a, d=0): return "+".join(a)
class cuda:
    empty_cache = staticmethod(lambda: None); max_memory_allocated = staticmethod(lambda: 0)
''',
"torch/nn/__init__.py": "",
"torch/nn/functional.py": '''
class _V:
    def item(self): return .99
def cosine_similarity(a, b, dim=0): return _V()
''',
"qwen_tts/__init__.py": '''
import hashlib, os, numpy as np, torch
class Emb:
    def __init__(s, mix): s.mix = mix
    def float(s): return s
    def __rmul__(s, x): return Emb([(x * a, b) for a, b in s.mix])
    __mul__ = __rmul__
    def __add__(s, o): return Emb(s.mix + o.mix)
class Prompt:
    def __init__(s, clip, text): s.ref_text = text; s.ref_code = "code-" + clip; s.ref_spk_embedding = Emb([(1., clip)])
def show(p): return [p.ref_text, p.ref_code, [m for m in p.ref_spk_embedding.mix if m[0]]]
class Qwen3TTSModel:
    @classmethod
    def from_pretrained(c, path, device_map=None, dtype=None): m = c(); m.name = os.path.basename(path); torch.log(load=m.name, device=device_map, dtype=dtype); return m
    def create_voice_clone_prompt(s, ref_audio, ref_text=None, x_vector_only_mode=None):
        clip = hashlib.sha256(open(ref_audio, "rb").read()).hexdigest()[:12] if isinstance(ref_audio, str) else "take"
        return [Prompt(clip, ref_text)]
    def _sound(s, n, words=""): return [np.sin(2 * np.pi * (170 + len(str(words)) % 19) * np.arange(12000 + 2400 * k) / 24000) * .3 for k in range(n)], 24000
    def generate_voice_clone(s, text, language, voice_clone_prompt, **k):
        many = isinstance(text, list); torch.log(clone=text, language=language, prompt=[show(p) for p in voice_clone_prompt], seed=torch.seed, model=s.name, **k); return s._sound(len(text) if many else 1, text)
    def generate_voice_design(s, text, language, instruct, **k):
        torch.log(design=text, language=language, instruct=instruct, seed=torch.seed, model=s.name, **k); return s._sound(1)
''',
"soundfile.py": '''
import wave, numpy as np
def write(p, y, sr):
    w = wave.open(p, "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((np.asarray(y) * 32767).astype("<i2").tobytes()); w.close()
class info:
    def __init__(s, p): w = wave.open(p); s.duration = w.getnframes() / w.getframerate()
''',
"torchaudio.py": "",
"whisper.py": '''
import json, os, sys
sys.path.insert(0, os.environ["VOICE_TOOLS"])
def load_audio(p): import voicelib; load_audio.last = os.path.basename(p); return voicelib.read_wav(p)[0]
class M:
    def transcribe(s, y, **k): return {"text": json.loads(os.environ["FAKE_HEARD"]).get(load_audio.last, "")}
def load_model(n, device=None, download_root=None): return M()
''',
"chatterbox/__init__.py": "",
"chatterbox/vc.py": '''
import os, hashlib, numpy as np, torch
class W:
    shape = (1, 24000)
    def squeeze(s): return s
    def cpu(s): return s
    def numpy(s): return np.zeros(24000)
class ChatterboxVC:
    sr = 24000
    @classmethod
    def from_local(c, path, device): torch.log(load="chatterbox", device=device); return c()
    def generate(s, src, target_voice_path=None): h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]; torch.log(convert=h(src), target=h(target_voice_path), seed=torch.seed); return W()
''',
}


def make(folder):
    for name, text in FILES.items():
        p = Path(folder) / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8")
    return str(folder)
