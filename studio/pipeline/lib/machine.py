"""machine.py: the ONLY place that knows this computer. Reads studio/pipeline/machine.local.json (copy of machine.example.json) and STUDIO_* environment variables.
Order: environment variable, then machine.local.json, then the default below. Run this file to see the settings in use and what is missing."""
import glob, json, os, re, shutil, sys, tempfile
PIPE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/")
REPO = os.path.dirname(os.path.dirname(PIPE))
DEFAULT = dict(projects_root="projects", build_root=PIPE + "/build", media_root=PIPE + "/media", voice_cache=PIPE + "/voice_cache", temp_dir=None, path_map={}, ffmpeg=None, ffprobe=None,
               font_semi=None, font_bold=None, voice_studio=None, voice_python=None, whisper_python=None, gpu_lock=None, voice_command=None, quality_floor=None,
               film_root=None, bash=None, cpu_queue=None, factory_root=None, factory_cpu=None)
STRUCTURED = ("path_map", "voice_command")      # JSON in an environment variable
NUMBERS = ("factory_cpu",)
FILES = ("ffmpeg", "ffprobe", "font_semi", "font_bold")      # must exist when given; the voice tools are only checked when a voice is made
FULL = re.compile(r"^([A-Za-z]:/|/)")
_seen = {}; sys.dont_write_bytecode = True


def stop(text): raise SystemExit("STOP: " + text)


def slash(p): return str(p).replace("\\", "/")


def full(p):
    """a path of the settings file: relative ones start at the repository"""
    p = slash(os.path.expanduser(str(p))); return p if FULL.match(p) else f"{REPO}/{p}"


def settings():
    if _seen: return _seen
    f = os.environ.get("STUDIO_MACHINE") or PIPE + "/machine.local.json"; d = {}
    if os.path.exists(f):
        try: d = json.load(open(f, encoding="utf-8-sig"))
        except ValueError as e: stop(f"{f} is not valid JSON: {e}")
        bad = [k for k in d if not k.startswith("_") and k not in DEFAULT]
        if bad: stop(f"{f}: unknown setting {', '.join(bad)}. Known: {', '.join(DEFAULT)}")
    elif os.environ.get("STUDIO_MACHINE"): stop(f"STUDIO_MACHINE points to {f}, which does not exist")
    s = {k: v if d.get(k) is None else d[k] for k, v in DEFAULT.items()}
    for k in DEFAULT:
        v = os.environ.get("STUDIO_" + k.upper())
        if v:
            try: s[k] = json.loads(v) if k in STRUCTURED else v
            except ValueError: stop(f"environment variable STUDIO_{k.upper()} must be JSON")
    if not isinstance(s["path_map"], dict): stop("setting path_map must look like {\"D:/old folder\": \"/new/folder\"}")
    for k, v in s.items():
        if v and k not in STRUCTURED + NUMBERS: s[k] = full(v)
    for k in FILES:
        if s[k] and not os.path.exists(s[k]): stop(f"setting {k}: there is no file {s[k]} ({f} or STUDIO_{k.upper()})")
    _seen.update(s); return _seen


def get(name, why=None):
    """one setting; why = what it is needed for, then a missing one stops with a clear text"""
    v = settings()[name]
    if v is None and why: stop(f"setting '{name}' is missing. It is needed to {why}. Put it into {PIPE}/machine.local.json (copy machine.example.json) or set STUDIO_{name.upper()}")
    return v


def activate():
    """makes the settings work for ffmpeg, temporary files and fonts, also in child processes"""
    s = settings()
    for k in ("ffmpeg", "ffprobe"):
        if s[k]:
            d = os.path.dirname(s[k])
            if d not in os.environ["PATH"].split(os.pathsep): os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]
        if not shutil.which(k): stop(f"{k} was not found. Install ffmpeg (free) or set '{k}' in {PIPE}/machine.local.json to the full path of the program")
    if s["temp_dir"]:
        os.makedirs(s["temp_dir"], exist_ok=True); tempfile.tempdir = s["temp_dir"]
        for k in ("TMP", "TEMP", "TMPDIR"): os.environ[k] = s["temp_dir"]
    for k, e in (("font_semi", "STUDIO_FONT_SEMI"), ("font_bold", "STUDIO_FONT_BOLD"), ("quality_floor", "BRICK_FLOOR")):
        if s[k]: os.environ[e] = s[k]


def mapped(p):
    """an old full path -> the same place on this computer (path_map, longest beginning first)"""
    p = slash(p)
    for a, b in sorted(settings()["path_map"].items(), key=lambda q: -len(q[0])):
        a = slash(a).rstrip("/")
        if p.lower() == a.lower() or p.lower().startswith(a.lower() + "/"): return full(slash(b).rstrip("/") + p[len(a):])
    return p


def foreign(p): return os.name != "nt" and bool(re.match(r"^[A-Za-z]:/", p))      # a Windows path that path_map did not translate


def locate(ref):
    """"series/ep05", "ep05" (when only one series has it) or a path to a settings file -> (project folder, project name, episode name, settings file)"""
    ref = slash(ref).rstrip("/"); root = get("projects_root")
    if ref.endswith(".json"):
        f = slash(os.path.abspath(ref)); m = re.search(r"^(.*)/([^/]+)/episodes/([^/]+)/config\.json$", f)
        if m: return f"{m[1]}/{m[2]}", m[2], m[3], f
        return os.path.dirname(f), "loose_" + os.path.basename(os.path.dirname(f)), os.path.basename(f)[:-5], f
    q = [x for x in (ref[len(root):] if ref.startswith(root + "/") else ref).split("/") if x not in ("projects", "episodes", "", ".")]
    if len(q) == 1:
        h = [x for x in sorted(glob.glob(f"{root}/*/episodes/{q[0]}/config.json")) if "/_" not in slash(x)[len(root):]]
        if len(h) != 1: stop(f"'{q[0]}' is " + ("in more than one series" if h else "in no series") + f" under {root}. Write series/episode, for example my-series/{q[0]}")
        return locate(h[0])
    if len(q) != 2: stop(f"cannot read '{ref}'. Write series/episode, for example my-series/ep05")
    return f"{root}/{q[0]}", q[0], q[1], f"{root}/{q[0]}/episodes/{q[1]}/config.json"


if __name__ == "__main__":
    s = settings()
    for k, v in s.items(): print(f"{k:15} {json.dumps(v, ensure_ascii=False)}")
    print(); activate(); print("ffmpeg:", shutil.which("ffmpeg")); sys.path.insert(0, PIPE + "/lib")
    import finish_kit; print("caption font:", " ".join(finish_kit.font(40).getname()), "(approved: Segoe UI Semibold)")
    print("new voices:", "possible" if s["voice_studio"] and (s["voice_python"] or s["voice_command"]) else "not set up (voice_studio, voice_python)"); print("word times:", "possible" if s["whisper_python"] else "not set up (whisper_python)")


def pause_warning(project):
    """says loudly when the series is paused in its STATE.json; the person or session decides, the tool does not block"""
    try: p = json.load(open(project + "/STATE.json", encoding="utf-8-sig")).get("pause") or {}
    except (OSError, ValueError): return False
    if p.get("paused"): print(f"WARNING: production of this series is PAUSED. Go on only if the user has said \"{p.get('resume_word', 'continue')}\".", flush=True)
    return bool(p.get("paused"))
