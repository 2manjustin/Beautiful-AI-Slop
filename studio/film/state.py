"""state.py: what is finished in a film folder, decided by checksums and not by file dates.

WORK/bundles/*.zip          exported shots, every stored block once (pack.py)
WORK/fix.json               corrections by eye for the whole episode (optional)
WORK/shots/ID/scene.json    the shot; key.png = Blender picture for the lights; refs.json = its stored blocks
WORK/shots/ID/look.json, tint.json, look_for.json    lights that were fitted, and for which shot and key picture
WORK/shots/ID/test, raw     pictures from Roblox Studio; done.json inside says for which shot, look and corrections
WORK/film_log.jsonl         times of every turn"""
import hashlib, json, os, shutil, time
LIGHTS = 110      # seconds that building a shot and fitting its lights may take


def load(p):
    with open(p, encoding="utf-8") as f: return json.load(f)


def save(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".part", "w", encoding="utf-8") as f: f.write(json.dumps(d))
    os.replace(p + ".part", p)


def raw(p):
    with open(p, "rb") as f: return f.read()


def sha(*files): return hashlib.sha256(b"|".join(hashlib.sha256(raw(f)).digest() for f in files)).hexdigest()[:16]


def read(p):
    try: return load(p)
    except (OSError, ValueError): return {}


def source(W, s): d = f"{W}/shots/{s}/"; return sha(d + "scene.json", d + "refs.json", d + "key.png")      # shot and its light reference


def look_ok(W, s): d = f"{W}/shots/{s}/"; return os.path.exists(d + "look.json") and os.path.exists(d + "tint.json") and read(d + "look_for.json").get("source") == source(W, s)


def look_made(W, s): save(f"{W}/shots/{s}/look_for.json", dict(source=source(W, s)))


def fixes(W, s): return [f for f in (f"{W}/fix.json", f"{W}/shots/{s}/fix.json") if os.path.exists(f)]


def stamp(W, s):
    """everything that changes how the pictures look"""
    d = f"{W}/shots/{s}/"; lua = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build.lua"); return source(W, s) + sha(d + "look.json", d + "tint.json", lua, *fixes(W, s))


def start_raw(W, s):
    """pictures of an older version of the shot are set aside (one older version is kept), pictures of this version stay"""
    d = f"{W}/shots/{s}/raw"; now = stamp(W, s)
    if os.path.isdir(d) and read(d + "/for.json").get("stamp") != now and os.listdir(d):
        shutil.rmtree(d + "_old", ignore_errors=True); os.replace(d, d + "_old")
    save(d + "/for.json", dict(stamp=now))


def missing(W, s):
    """pictures that still have to be taken"""
    d = f"{W}/shots/{s}/"; N = load(d + "scene.json")["frames"]
    if not look_ok(W, s) or read(d + "raw/for.json").get("stamp") != stamp(W, s): return N
    return N - sum(os.path.exists(f"{d}raw/{k + 1:04d}.png") for k in range(N))


def done(W, s, mode):
    if not look_ok(W, s): return False
    if mode == "test": return read(f"{W}/shots/{s}/test/done.json").get("stamp") == stamp(W, s)
    return missing(W, s) == 0 and read(f"{W}/shots/{s}/raw/done.json").get("stamp") == stamp(W, s)


def log(W, **k):
    with open(W + "/film_log.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(dict(at=time.strftime("%Y-%m-%d %H:%M:%S"), **k)) + "\n")
