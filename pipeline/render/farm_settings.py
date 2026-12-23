"""farm_settings.py : farm.json + farm.local.json (only this computer), read again while the service runs.
VIDEO_FARM_SETTINGS = one more file on top, used by the tests."""
import importlib, inspect, hashlib, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True                          # no __pycache__ in blender-kit, which stays as it is
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent)) if p not in sys.path]
import paths, store

APPROVED = dict(size=[1080, 1920], samples=48)          # a final is never made below this


def _merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def farm():
    """The settings now. A file that is being edited and cannot be read keeps its last good content."""
    out = store.load(HERE / "farm.json", None, last_good=True)
    if not out:
        raise ValueError("render/farm.json is missing or cannot be read")
    for p in (HERE / "farm.local.json", os.environ.get("VIDEO_FARM_SETTINGS")):
        if p:
            out = _merge(out, store.load(p, {}, last_good=True) or {})
    if min(out["size"]) < min(APPROVED["size"]) or max(out["size"]) < max(APPROVED["size"]) or out["samples"] < APPROVED["samples"]:
        raise ValueError("the settings ask for finals below the approved quality (1080x1920, 48 samples)")
    return out


def computers():
    """name -> settings of every computer that may be used now."""
    def usable(x):
        address = str(x.get("address") or "")
        return x.get("enabled") and (x.get("kind", "local") == "local" or address and "<" not in address)
    return {n: x for n, x in farm()["computers"].items() if isinstance(x, dict) and usable(x)}


def episode(n):
    """shot -> its entry in the settings file of the episode, in film order."""
    file = paths.episode_config(n)
    e = store.load(file, None, last_good=True)
    if not e:
        raise FileNotFoundError(f"the settings file of the episode is missing: {file}")
    return {x["id"]: x for x in e["shots"]}


def grade_of(look):
    looks = farm()["looks"]
    if look not in looks:
        raise ValueError(f"look '{look}' is not in render/farm.json (known: {', '.join(looks)})")
    return looks[look]


def grader(spec):
    """"post:look" -> (function(source, target, frame), fingerprint of its code)"""
    for p in farm()["grade_folders"]:
        q = str(paths.kit(p[4:]) if p.startswith("kit:") else (HERE / p))
        if q not in sys.path:
            sys.path.append(q)
    name, _, level = spec.partition(":")
    m = importlib.import_module(name)
    takes = inspect.signature(m.grade).parameters

    def go(src, dst, frame):
        extra = dict(level=level) if level else {}
        if "seed" in takes:
            extra["seed"] = frame
        m.grade(str(src), str(dst), **extra)
    return go, hashlib.md5(Path(m.__file__).read_bytes()).hexdigest()


def engine():
    p = Path(farm()["engine"])
    return p if p.is_absolute() else HERE / p


def engine_code():
    """Fingerprint of the renderer: the program and its helpers."""
    h = hashlib.md5()
    for p in sorted(engine().parent.glob("*.py")):
        h.update(p.name.encode() + p.read_bytes())
    return h.hexdigest()[:10]
