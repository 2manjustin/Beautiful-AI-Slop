"""Shared helpers for the voice tools: settings, project files, wav reading, the speech engine.

Machine paths never stand in the code. They come from an environment variable, or from the settings of this computer that
the episode builder uses too: studio/pipeline/machine.local.json (copy of machine.example.json). See README.md, "Settings".
Only numpy is needed until a model is really loaded.
"""
import hashlib, json, os, re, shutil, subprocess, sys, time, wave
from pathlib import Path

for _s in (sys.stdout, sys.stderr):          # Mandarin text must not crash a Windows console
    if hasattr(_s, "reconfigure"): _s.reconfigure(encoding="utf-8", errors="replace")

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[2]
CLONE_MODEL = "Qwen3-TTS-12Hz-1.7B-Base"
DESIGN_MODEL = "Qwen3-TTS-12Hz-1.7B-VoiceDesign"


def stop(msg):
    sys.exit("STOP: " + msg)


# ---------------------------------------------------------------- files
def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def shown(path):
    """repo-relative path with forward slashes when possible"""
    p = Path(path).resolve()
    return p.relative_to(REPO).as_posix() if p.is_relative_to(REPO) else p.as_posix()


def copy_exact(src, dst):
    """byte-exact copy; never overwrites a different file"""
    src, dst = Path(src), Path(dst)
    if dst.exists():
        if sha256(src) == sha256(dst): return
        stop(f"{shown(dst)} exists and is different. Nothing was overwritten.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    if sha256(src) != sha256(dst): stop(f"the copy {shown(dst)} is not identical")


# ---------------------------------------------------------------- settings
IN_MACHINE_FILE = {"VOICE_STUDIO_HOME": "voice_studio", "VOICE_GPU_LOCK": "gpu_lock", "PROJECTS_ROOT": "projects_root"}


def setting(name, default=None):
    if os.environ.get(name): return os.environ[name]
    if name in IN_MACHINE_FILE:
        lib = str(REPO / "studio/pipeline/lib")
        if lib not in sys.path: sys.path.append(lib)
        import machine
        return machine.settings().get(IN_MACHINE_FILE[name]) or default
    return default


def studio_home():
    h = setting("VOICE_STUDIO_HOME")
    if not h: stop("the voice studio is not set up here: give voice_studio in studio/pipeline/machine.local.json or VOICE_STUDIO_HOME (the folder that holds models/). See studio/voice/README.md")
    if not Path(h).is_dir(): stop(f"VOICE_STUDIO_HOME does not exist: {h}")
    return Path(h)


def keep_caches_in(home):
    """temporary files and caches stay beside the models, not on the system drive (the old env.sh)"""
    for k, d in dict(TMP="tmp", TEMP="tmp", TMPDIR="tmp", HF_HOME="hf-home", TORCH_HOME="cache/torch", NUMBA_CACHE_DIR="cache/numba",
                     XDG_CACHE_HOME="cache", MPLCONFIGDIR="cache/mpl").items():
        p = Path(home) / d; p.mkdir(parents=True, exist_ok=True); os.environ[k] = str(p)


# ---------------------------------------------------------------- project
class Project:
    """projects/<slug>, or any folder path with the same layout"""

    def __init__(self, project):
        p = Path(project)
        self.root = p.resolve() if p.is_dir() and (p / "voices").is_dir() else Path(setting("PROJECTS_ROOT") or REPO / "projects") / str(project)
        self.voices = self.root / "voices"
        if not self.voices.is_dir(): stop(f"no voices folder: {shown(self.voices)}")
        f = self.voices / "cast.json"
        self.cast = read_json(f) if f.exists() else {"voices": {}, "no_voice_yet": {}}
        f = self.voices / "pronunciations.json"
        self.spelling = {k: v for k, v in read_json(f).items() if k != "_"} if f.exists() else {}

    def spoken(self, text):
        """written text -> what the engine gets. Same rule as the episode builder: whole words, longest first"""
        for k in sorted(self.spelling, key=len, reverse=True):
            text = re.sub(r"(?<!\w)" + re.escape(k) + r"(?!\w)", lambda m: self.spelling[k], text)
        return text

    def config(self, ep):
        f = self.root / "episodes" / ep / "config.json"
        if not f.exists(): stop(f"no episode settings: {shown(f)}")
        return read_json(f)

    def has_voice(self, name):
        d = self.voices / name
        return (d / "voice.wav").exists() and (d / "voice.json").exists()

    def voice(self, name):
        """(clip, exact transcript, language) of a locked voice"""
        d = self.voices / name
        if not self.has_voice(name): stop(f"no locked voice for '{name}' in {shown(self.voices)}")
        return d / "voice.wav", read_json(d / "voice.json")["text"], self.cast["voices"].get(name, {}).get("language")

    def work_dir(self, *parts):
        """where scratch takes go: voices/work/, or VOICE_WORK_DIR/<project>/ when set"""
        w = setting("VOICE_WORK_DIR")
        return (Path(w) / self.root.name if w else self.voices / "work").joinpath(*parts)

    def work(self, *parts):
        """the same folder, made if needed. It hides itself from git; only approved takes are kept, in voices/takes/"""
        base = self.work_dir(); base.mkdir(parents=True, exist_ok=True)
        if not (base / ".gitignore").exists(): (base / ".gitignore").write_text("*\n", encoding="utf-8")
        d = self.work_dir(*parts); d.mkdir(parents=True, exist_ok=True)
        return d

    def lines(self, ep):
        """the spoken lines of an episode: [dict(id, character, text, say, spoken, language, delivery)]"""
        out = []
        for l in self.config(ep).get("vo_lines", []):
            say = l.get("say", l["text"])
            if "[BLEEP]" in say: stop(f"line {l['id']}: 'text' has [BLEEP], so 'say' must hold the real spoken words")
            lang = l.get("voice_settings", {}).get("language") or self.cast["voices"].get(l["character"], {}).get("language")
            if not lang: lang = "English" if not self.has_voice(l["character"]) else stop(f"line {l['id']}: no language in voice_settings or cast.json")
            out.append(dict(id=l["id"], character=l["character"], text=l["text"], say=say, spoken=self.spoken(say), language=lang, delivery=l.get("delivery", ""), acting=l.get("voice_settings", {}).get("acting")))
        return out

    def acting(self, l):
        """(clip, exact transcript) a line takes its ACTING from: voice_settings.acting = {"file", "text"}. Who speaks still comes from the locked voice. None = the locked clip itself"""
        a = l.get("acting")
        if not a: return None
        if not a.get("file") or not a.get("text"): stop(f"line {l['id']}: voice_settings.acting needs file and text (the exact words of that clip)")
        f = next((q for q in (self.root / a["file"], self.voices / a["file"], Path(a["file"])) if q.is_file()), None)
        return (f, a["text"]) if f else stop(f"line {l['id']}: the acting clip {a['file']} was not found")

    def write_sums(self):
        """SHA256SUMS of every locked voice and approved take"""
        F = sorted(f for f in self.voices.rglob("*") if f.is_file() and f.suffix in (".wav", ".json") and (f.name.startswith("voice.") or f.suffix == ".wav")
                   and "work" not in f.relative_to(self.voices).parts)
        (self.voices / "SHA256SUMS").write_bytes("".join(f"{sha256(f)}  {f.relative_to(self.voices).as_posix()}\n" for f in F).encode())


def estimate_seconds(text, pace=None):
    """rough length before any take exists: syllables + breaks. An estimate, often too short; measure the takes"""
    pace = pace or {"seconds_per_syllable": .2, "seconds_per_break": .35}
    syl = sum(max(1, len(re.findall(r"[aeiouy]+", w.lower()))) for w in re.findall(r"[A-Za-z']+", text)) + len(re.findall(r"[\u4e00-\u9fff]", text))
    syl += 2 * len(re.findall(r"\d", text))
    return syl * pace["seconds_per_syllable"] + len(re.findall(r"[.,?!…—。，？！]+(?=\s*\S)", text)) * pace["seconds_per_break"]


# ---------------------------------------------------------------- audio
def read_wav(path):
    """mono float samples and rate. 16-bit wav needs only numpy; other files need the soundfile package"""
    import numpy as np
    try:
        with wave.open(str(path), "rb") as w:
            if w.getsampwidth() == 2:
                y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float64) / 32768
                return (y.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else y), w.getframerate()
    except wave.Error:
        pass
    import soundfile as sf
    y, sr = sf.read(str(path)); return (y if y.ndim == 1 else y.mean(1)), sr


def write_wav(path, y, sr):
    import numpy as np
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


def speech_span(y, sr):
    """first and last moment above 2 % of the peak, in seconds"""
    import numpy as np
    i = np.where(abs(y) > .02 * abs(y).max())[0]
    return (i[0] / sr, i[-1] / sr) if len(i) else (0., 0.)


# ---------------------------------------------------------------- engine
def share_the_card():
    """one graphics card job at a time: if a lock is set (gpu_lock = a script, or VOICE_GPU_LOCK = a whole command), run this same
    script again behind it. The lock may end a job after some minutes; start it again then, finished batches are kept."""
    if os.environ.get("VOICE_HAS_LOCK"): return
    import shlex
    cmd = shlex.split(os.environ["VOICE_GPU_LOCK"]) if os.environ.get("VOICE_GPU_LOCK") else None
    if not cmd and setting("VOICE_GPU_LOCK"):
        git = Path("C:/Program Files/Git/bin/bash.exe")
        cmd = [str(git) if git.exists() else shutil.which("bash") or stop("gpu_lock is set but there is no bash"), setting("VOICE_GPU_LOCK")]
    if not cmd: return
    env = dict(os.environ, VOICE_HAS_LOCK="1", GPU_TEST="1")      # before final frames; the word tts tells gpu.sh to keep voices out of the second lane
    sys.exit(subprocess.run([*cmd, sys.executable, "-X", "utf8", "-X", "tts_voice_job", *sys.argv], env=env).returncode)


def load_engine(name):
    """Qwen3-TTS exactly as in the approved runs: cuda:0, bfloat16"""
    home = studio_home(); keep_caches_in(home)
    if not (home / "models" / name).is_dir(): stop(f"model missing: {home / 'models' / name}")
    import torch
    from qwen_tts import Qwen3TTSModel
    t = time.time(); m = Qwen3TTSModel.from_pretrained((home / "models" / name).as_posix(), device_map="cuda:0", dtype=torch.bfloat16)
    print(f"model {name} loaded in {time.time() - t:.0f} s", flush=True)
    return m


def free_engine():
    import gc, torch
    gc.collect(); torch.cuda.empty_cache()


def closeness(model, home, w, sr):
    """voice print of a take against the locked voice (0-1). Finds a different speaker, NOT a wrong pitch"""
    import torch.nn.functional as F
    e = model.create_voice_clone_prompt(ref_audio=(w, sr), x_vector_only_mode=True)[0].ref_spk_embedding.float()
    return round(F.cosine_similarity(home, e, dim=0).item(), 3)
