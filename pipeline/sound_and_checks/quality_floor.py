"""quality_floor.py : is a finished picture at least as good as the benchmark pictures? Measured on every graded picture of every shot.

quality_floor.py FOLDER_OR_PICTURE [--mood evening|night|screen]    checks it
quality_floor.py --measure FOLDER [FOLDER ..]                       only prints the numbers, to calibrate again

It finds pictures that are plain, too dark, too bright, pale, too strong, too cold, soft, noisy, black, burnt or broken.
It cannot see if a face looks right or a hand goes through a table. Look at the film yourself."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import common
from common import Stop, paths
import numpy as np

GREY = np.array([.3, .59, .11], np.float32)


class NoBenchmark(Stop):
    """the pictures we compare with are missing or broken: this is a FAIL, never a pass"""


def burnt_square(hot):
    """side of the largest square that is burnt all over, as a share of the picture width. A burnt face is solid; small bright letters are not"""
    total = np.pad(hot.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    side = 0
    while side + 4 <= min(hot.shape):
        n = side + 4
        if (total[n:, n:] - total[:-n, n:] - total[n:, :-n] + total[:-n, :-n]).max() < .97 * n * n:
            break
        side = n
    return side / hot.shape[1]


def measure(path):
    """the numbers of one picture, or {"error"}"""
    try:
        s, x = common.drawing().stats(str(path))
    except Exception as e:
        return dict(error=f"{type(e).__name__}: {e}")
    light = x @ GREY
    out = {k: s[k] for k in ("mean", "p99", "sat", "warm", "sharp", "noise", "black", "magenta")}
    out.update(spread=float(light.std()), burnt=burnt_square(light > 245 / 255), size=list(s["size"]))
    return out


def benchmark(folder=None):
    """range of the benchmark pictures. Stops when one is missing, unreadable or plain"""
    folder, F = Path(folder or paths.kit("quality_benchmark")), common.template("floor.json")
    lost = [n for n in F["benchmark"] if not (folder / n).is_file()]
    if lost:
        raise NoBenchmark(f"benchmark pictures are missing in {folder}: {', '.join(lost)}")
    M = {n: measure(folder / n) for n in F["benchmark"]}
    bad = [n for n, m in M.items() if "error" in m or m["spread"] < F["plain"]]
    if bad:
        raise NoBenchmark(f"benchmark pictures are unreadable or plain: {', '.join(bad)}")
    use = [m for n, m in M.items() if not n.startswith("user_")]      # user_benchmark.jpg is a collage: looked at, not used for the range
    return {k: (min(m[k] for m in use), max(m[k] for m in use)) for k in ("mean", "p99", "sat", "warm", "sharp", "noise")}


def limits(mood="evening", folder=None):
    """[(name of the fault, number, limit, True = must not be below)]"""
    F, B = common.template("floor.json"), benchmark(folder)
    if mood not in F["moods"]:
        raise Stop(f"unknown mood '{mood}'. Use one of: {', '.join(F['moods'])}")
    m = F["moods"][mood]
    return [("plain picture, almost one colour", "spread", F["plain"], True), ("too dark", "mean", B["mean"][0] * m["mean"][0], True),
            ("too bright", "mean", B["mean"][1] * m["mean"][1], False), ("colours too weak", "sat", B["sat"][0] * m["sat"][0], True),
            ("colours too strong", "sat", B["sat"][1] * m["sat"][1], False), ("too cold", "warm", B["warm"][0] * m["warm"][0], True),
            ("too warm", "warm", B["warm"][1] * m["warm"][1], False), ("no real highlights", "p99", B["p99"][0] * F["p99_low"], True),
            ("soft picture", "sharp", B["sharp"][0] * F["sharp_low"], True), ("noise", "noise", B["noise"][1] * F["noise_high"], False),
            ("black area", "black", F["black"], False), ("pink area, a picture is missing in the scene", "magenta", F["magenta"], False),
            ("burnt area", "burnt", m["burnt"], False)]


def faults(m, L):
    """what is wrong with one measured picture"""
    if "error" in m:
        return ["cannot be read: " + m["error"]]
    return [f"{what} ({m[k]:.3f}, limit {lim:.3f})" for what, k, lim, low in L if (m[k] < lim if low else m[k] > lim)]


def check(files, mood="evening", folder=None, pool=None, size=None):
    """-> {"ok", "count", "faults": {fault: [pictures]}}"""
    L, files = limits(mood, folder), list(files)
    if not files:
        raise Stop("no pictures to measure")
    M = list((pool.map if pool else map)(measure, files))
    found = {}
    for p, m in zip(files, M):
        for f in faults(m, L):
            found.setdefault(f.split(" (")[0], []).append((Path(p).stem, f))
        if size and "size" in m and tuple(m["size"]) != tuple(size):
            found.setdefault("wrong size", []).append((Path(p).stem, "wrong size " + "x".join(map(str, m["size"]))))
    return dict(ok=not found, count=len(files), faults=found)


def words(result):
    """the faults in short plain lines"""
    return [f"{len(v)} of {result['count']} pictures: {v[0][1]}, first in {v[0][0]}" for v in result["faults"].values()]


def pictures_in(p):
    p = Path(p)
    if not p.exists():
        raise Stop(f"{p} does not exist")
    return [p] if p.is_file() else sorted(q for q in p.iterdir() if q.suffix.lower() in (".png", ".jpg"))


def run(a):
    if not a or a[0] in ("-h", "--help"):
        raise Stop("write for example: quality_floor.py FOLDER --mood night")
    mood = a[a.index("--mood") + 1] if "--mood" in a else "evening"
    with ProcessPoolExecutor(3) as pool:
        if a[0] == "--measure":
            for d in a[1:]:
                M = [m for m in pool.map(measure, pictures_in(d)) if "error" not in m]
                keys = ("mean", "p99", "sat", "warm", "sharp", "noise", "spread", "burnt")
                print(d, len(M), "pictures:", ", ".join(f"{k} {min(m[k] for m in M):.4f} to {max(m[k] for m in M):.4f}" for k in keys))
            return 0
        r = check(pictures_in(a[0]), mood, pool=pool)
    print("PASS" if r["ok"] else "FAIL", f"{r['count']} pictures, mood {mood}", *words(r), sep="\n  ")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    common.main(run)
