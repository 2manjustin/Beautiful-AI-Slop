"""finals.py : release of a shot, the colour finish with its checks, and the ONE answer to "is this shot final?".

Other programs ask only this:
    import finals
    ok, why = finals.is_final(5, "s1")        True only with all frames, the video, and a passed check of exactly these pictures and this scene

Folder of a shot: finals/SHOT/   release.json  pack/  final_raw/  graded/  SHOT.mp4  check.json  by.json (which computer made a frame)"""
import hashlib, json, re, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import farm_settings as settings                         # also makes paths and store importable
import numpy as np
import paths, store
from PIL import Image, ImageFilter


class Stop(Exception):
    """a clear reason in plain words"""


def name(f):
    return f"{f:04d}.png"


def digest(files, base=None):
    """Fingerprint of names and content. files: paths below `base`, or pairs (path, name)"""
    h = hashlib.md5()
    pairs = [(p, p.relative_to(base).as_posix()) for p in files] if base else files
    for p, inside in sorted(pairs, key=lambda x: x[1]):
        h.update(inside.encode())
        with open(p, "rb") as f:
            while block := f.read(1 << 20):
                h.update(block)
    return h.hexdigest()


def pack_code(folder):
    return digest([p for p in Path(folder).rglob("*") if p.is_file()], Path(folder))


def scene_code(rel):
    """Fingerprint of everything that decides the picture: scene, grade, exchanged frames."""
    return hashlib.md5(json.dumps([rel[k] for k in ("code", "pack", "grade", "grade_code", "frames")] + [rel.get("swapped", {})],
                                  sort_keys=True).encode()).hexdigest()


def picture_code(d, frames):
    return digest([d / "graded" / name(f) for f in range(1, frames + 1)], d / "graded")


def file_code(p):
    return digest([p], p.parent)


def good(p, size=None):
    """A complete picture of the right size? A cut or half copied file is found here."""
    try:
        with Image.open(p) as im:
            im.load()
            return im.size == tuple(size or settings.farm()["size"])
    except Exception:
        return False


def to_old(n, p, label):
    """Moves something to finals/old. Nothing is ever deleted."""
    old = paths.finals(n) / "old"
    old.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    goal = old / f"{label}_{stamp}{p.suffix if p.is_file() else ''}"
    i = 1
    while goal.exists():
        i += 1
        goal = old / f"{label}_{stamp}_{i}{p.suffix if p.is_file() else ''}"
    store._replace(p, goal, 10)
    return goal


# ---------------------------------------------------------------- is it final?

def is_final(n, shot, frames=None):
    """-> (True, "final") or (False, reason). `frames`: length in the settings file; read from there if not given."""
    d = paths.finals(n, shot)
    try:
        rel, k = store.load(d / "release.json"), store.load(d / "check.json")
        want = frames or settings.episode(n)[shot]["frames"]
    except (ValueError, KeyError, FileNotFoundError) as e:
        return False, f"cannot be judged: {e}"
    if not rel:
        return False, "not released"
    if rel["frames"] != want:
        return False, f"released with {rel['frames']} frames, the episode wants {want}"
    if not k:
        return False, "no check"
    if not k.get("ok"):
        return False, "the check found something: " + "; ".join(k.get("problems", ["see check.json"]))
    if k.get("scene") != scene_code(rel):
        return False, "the check belongs to another scene, grade or older program"
    have = {p.name for p in (d / "graded").glob("[0-9]*.png")}
    need = {name(f) for f in range(1, want + 1)}
    if have != need:
        return False, f"{len(need - have)} frames missing, {len(have - need)} too many"
    v = d / f"{shot}.mp4"
    if not v.is_file():
        return False, "no video"
    if k.get("pictures") != picture_code(d, want):
        return False, "the pictures were changed after the check"
    if k.get("video_code") != file_code(v):
        return False, "the video was changed after the check"
    return True, "final"


# ---------------------------------------------------------------- release

def built(src, shot):
    """What a scene folder holds -> (built.json-like entry, list of (file, name inside the pack)). Two forms are known:
    built.json + pack/CODE.blend (older builders), or SHOT.json + SHOT.blend + SHOT_faces (pipeline/scenes)."""
    b = store.load(src / "built.json")
    if b:
        files = [(p, p.relative_to(src / "pack").as_posix()) for p in sorted((src / "pack").rglob("*")) if p.is_file()]
        code = b.get("code") or next((p.stem for p, _ in files if p.suffix == ".blend" and re.fullmatch(r"[0-9a-f]{10}", p.stem)), "")
        return dict(b, code=code), files
    b, blend = store.load(src / f"{shot}.json"), src / f"{shot}.blend"
    if not b or "frames" not in b or not blend.is_file():
        raise Stop(f"no built scene of {shot} in {src}")
    if not b.get("ok"):
        raise Stop(f"the scene check of {shot} found something; see {src / (shot + '.json')}")
    faces = sorted(p for p in (src / f"{shot}_faces").rglob("*") if p.is_file())
    code = digest([blend, *faces], src)[:10]
    return dict(b, code=code), [(blend, f"{code}.blend")] + [(p, p.relative_to(src).as_posix()) for p in faces]


def release(n, shot, source, note, target=None):
    """Freezes a copy of the reviewed scene."""
    shots, src = settings.episode(n), Path(source).resolve()
    if shot not in shots:
        raise Stop(f"{shot} is not a shot of {paths.episode_name(n)}")
    if not note.strip():
        raise Stop("write who looked at the shot and when")
    b, files = built(src, shot)
    code = b["code"]
    if not re.fullmatch(r"[0-9a-f]{10}", code) or f"{code}.blend" not in [x for _, x in files]:
        raise Stop("the packed scene is missing (pack/CODE.blend, CODE = 10 letters or digits as in built.json)")
    if b["frames"] != shots[shot]["frames"]:
        raise Stop(f"{shot} was built with {b['frames']} frames, the episode wants {shots[shot]['frames']}: build it again")
    look = b.get("look") or settings.farm()["default_look"]
    grade = b.get("grade") or settings.grade_of(look)
    d = target or paths.finals(n, shot)
    pack = digest(files)
    old = store.load(d / "release.json")
    if old:
        if old["code"] == code and old["pack"] == pack:
            return old
        raise Stop(f"{shot} already has a release of another build. First: farm.py {n} aside {shot}")
    d.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(d / "pack.new", ignore_errors=True)
    for p, inside in files:
        (d / "pack.new" / inside).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, d / "pack.new" / inside)
    if pack_code(d / "pack.new") != pack or digest(files) != pack:
        raise Stop("the scene changed while it was copied; try again")
    if (d / "pack").exists():
        to_old(n, d / "pack", f"{shot}_pack")
    store._replace(d / "pack.new", d / "pack", 10)
    rel = dict(code=code, frames=b["frames"], look=look, grade=grade, grade_code=settings.grader(grade)[1], pack=pack,
               source=str(src), note=note, at=time.strftime("%Y-%m-%d %H:%M"))
    store.save(d / "release.json", rel)
    return rel


def aside(n, shot):
    d = paths.finals(n, shot)
    rel = store.load(d / "release.json") or {}
    return to_old(n, d, f"{shot}_{rel.get('code', 'unknown')}")


# ---------------------------------------------------------------- finish: colour, video, check

def grade_one(job):
    src, dst, frame, spec = job
    part = Path(str(dst) + ".part.png")
    settings.grader(spec)[0](src, part, frame)
    store._replace(part, dst, 10)


def _measure(p):
    """size, brightness, contrast, mean colours of 144 fields, share of magenta (= a missing picture)"""
    with Image.open(p) as im:
        im.load()
        size = im.size
        g = np.asarray(im.convert("RGB"), np.float32)
    h, w = g.shape[0] // 16 * 16, g.shape[1] // 9 * 9
    fields = g[:h, :w].reshape(16, h // 16, 9, w // 9, 3).mean((1, 3))
    magenta = float(((g[..., 0] > 200) & (g[..., 2] > 200) & (g[..., 1] < 60)).mean())
    return size, float(g.mean()), float(g.std()), fields, magenta


def _movement(measured, by):
    """Looks for a foreign or damaged frame, and for a colour step where the computer changes."""
    n, out = len(measured), {}
    field = np.stack([m[3] for m in measured])

    def change(a, b):
        return float(np.median(abs(field[a] - field[b]).max(-1)))
    step = [0.] + [change(i, i - 1) for i in range(1, n)]
    cuts = [i + 1 for i in range(1, n) if step[i] > 6 and step[i] > 5 * np.median(step[max(1, i - 6):i + 7])]
    out["frames unlike both neighbours"] = [i + 1 for i in range(1, n - 1) if min(step[i], step[i + 1]) > 2 + 3 * change(i - 1, i + 1)]
    out["cuts or hard moves"] = cuts
    borders = {}
    for f in (f for f in range(2, n + 1) if by.get(str(f)) != by.get(str(f - 1))):
        i = f - 1
        near = [field[k] - field[k - 1] for k in (i - 2, i - 1, i + 1, i + 2) if 1 <= k < n and k + 1 not in cuts]
        jump = field[i] - field[i - 1] - (np.mean(near, 0) if near else 0)
        borders[str(f)] = "cut" if f in cuts else round(float(abs(np.median(jump.reshape(-1, 3), 0)).max()), 2)
    out["step at computer changes (of 255)"] = borders
    return out


def _call(*a):
    return subprocess.run([str(x) for x in a], capture_output=True, text=True, errors="replace")


def make_video(d, shot, fps):
    v = d / f"{shot}.mp4"
    part = d / f"{shot}.part.mp4"
    p = _call(paths.ffmpeg(), "-v", "error", "-nostdin", "-y", "-framerate", fps, "-i", d / "graded" / "%04d.png",
              "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", 3, "-preset", "medium",
              "-crf", 14, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", part)
    if p.returncode:
        raise Stop(f"ffmpeg ended with code {p.returncode}: {p.stderr[-400:]}")
    store._replace(part, v, 10)
    return v


def finish(n, shot):
    """raw frames -> graded frames -> video -> check.json. Goes on where it was stopped. Returns the check."""
    s, d = settings.farm(), paths.finals(n, shot)
    rel = store.load(d / "release.json")
    if not rel:
        raise Stop(f"{shot} is not released")
    N, raw, out = rel["frames"], d / "final_raw", d / "graded"
    if store.load(d / "raw_code.json") != rel["code"]:
        raise Stop("the raw frames belong to another build")
    if settings.grader(rel["grade"])[1] != rel["grade_code"]:
        raise Stop("the grade program was changed after the release: restore it, or aside and release again")
    F = range(1, N + 1)
    bad = [f for f in F if not good(raw / name(f), s["size"])]
    if bad:
        raise Stop(f"missing or damaged frames: {bad}")
    scene, old = scene_code(rel), store.load(d / "check.json", None, last_good=True)
    touched = old and out.is_dir() and all((out / name(f)).exists() for f in F) and old.get("pictures") != picture_code(d, N)
    if out.is_dir() and (store.load(d / "graded_code.json") != scene or touched):
        to_old(n, out, f"{shot}_graded")
    if old:
        to_old(n, d / "check.json", f"{shot}_check")
    out.mkdir(exist_ok=True)
    store.save(d / "graded_code.json", scene)
    for p in out.glob("[0-9]*.png"):
        if p.name not in {name(f) for f in F}:
            to_old(n, p, f"{shot}_extra_{p.stem}")

    def ready(f):
        g = out / name(f)
        return g.exists() and g.stat().st_mtime >= (raw / name(f)).stat().st_mtime and good(g, s["size"])
    jobs = [(raw / name(f), out / name(f), f, rel["grade"]) for f in F if not ready(f)]
    with ProcessPoolExecutor(3) as ex:
        list(ex.map(grade_one, jobs))
        M = list(ex.map(_measure, [out / name(f) for f in F], chunksize=4))
    v = make_video(d, shot, s["fps"])
    pr = _call(paths.ffprobe(), "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
               "stream=nb_read_frames,width,height,r_frame_rate", "-of", "csv=p=0", v).stdout.strip()
    er = _call(paths.ffmpeg(), "-v", "error", "-nostdin", "-i", v, "-f", "null", "-").stderr.strip()
    W, H = s["size"]
    problems, look_at = [], []
    empty = [f for f, m in zip(F, M) if m[0] != (W, H) or m[1] < 15 or m[2] < 8 or m[4] > .0015]
    if empty:
        problems.append(f"black, empty, magenta or wrong size: frames {empty}")
    if pr != f"{W},{H},{s['fps']}/1,{N}":
        problems.append(f"the video is not {W}x{H}, {N} frames: {pr}")
    if er:
        problems.append("the video cannot be read without errors: " + er[:200])
    k = dict(code=rel["code"], scene=scene, frames=N, video=pr, brightness=[round(min(m[1] for m in M)), round(max(m[1] for m in M))])
    if not empty:
        k.update(_movement(M, store.load(d / "by.json", {}, last_good=True)))
        if k["frames unlike both neighbours"]:
            problems.append(f"frames unlike both neighbours: {k['frames unlike both neighbours']}")
        for f, x in k["step at computer changes (of 255)"].items():
            if x == "cut":
                look_at.append(f"cut or hard move at frame {f}, where the computer changes")
            elif x > 1:
                problems.append(f"colour step {x} at frame {f}, where the computer changes")
    k.update(pictures=picture_code(d, N), video_code=file_code(v), problems=problems, look_at=look_at, ok=not problems,
             at=time.strftime("%Y-%m-%d %H:%M"))
    store.save(d / "check.json", k)
    return k


# ---------------------------------------------------------------- do two computers make the same picture?

def compare(a, b):
    """Two pictures of the same frame -> numbers and yes/no. Limits of 255: mean 1.0, colour shift .25, 17-pixel patch 4"""
    def load(p, r=0):
        with Image.open(p) as im:
            im = im.convert("RGB")
            return np.asarray(im.filter(ImageFilter.BoxBlur(r)) if r else im, np.float32)
    A, B = load(a), load(b)
    r = dict(mean=round(float(abs(A - B).mean()), 3), shift=round(float(abs((A - B).mean((0, 1))).max()), 3),
             patch=round(float(abs(load(a, 8) - load(b, 8)).max()), 2))
    return dict(r, ok=r["mean"] < 1.0 and r["shift"] < .25 and r["patch"] < 4)
