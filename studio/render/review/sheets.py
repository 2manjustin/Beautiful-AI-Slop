"""Build character reference sheets from the lineup sheets + Higgsfield video frames (ffmpeg only).
usage: python sheets.py SPEC.json ID [ID...]
Spec per character: {"hero": [sheet, x, y, w, h],
  "turnaround": [ITEM...], "expressions": [ITEM...], "actions": [ITEM...], "details": [ITEM...]}
ITEM = ["sheet", file, x, y, w, h]            crop of a lineup sheet (pixels)
     | [video, idx, x0, y0, x1, y1]            crop of a video frame, box in 320x180 strip-cell coords (idx = 2 fps index)
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HF, OUT, FR = ROOT / "hf", ROOT / "sheets", ROOT / "sheets" / "_frames"
BEIGE = "0xD9C7AE"


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def frame(v, idx):
    p = FR / f"{v}_{idx}.png"
    if not p.exists():
        FR.mkdir(parents=True, exist_ok=True)
        ff("-ss", f"{idx / 2 + 0.25:.2f}", "-i", HF / f"{v}.mp4", "-frames:v", 1, p)
    return p


def crop(item, out):
    if item[0] == "hero":
        ff("-i", OUT / CUR / "hero.png", out); return out
    if item[0] == "sheet":
        src, (x, y, w, h) = HF / item[1], item[2:6]
    else:
        v, idx, x0, y0, x1, y1 = item
        src = frame(v, idx)
        W = 848 if v.startswith("142946") else 854
        kx, ky = W / 320, 480 / 180
        x, y = round(x0 * kx), round(y0 * ky)
        w, h = round((x1 - x0) * kx), round((y1 - y0) * ky)
        w, h = min(w, W - x), min(h, 480 - y)
    ff("-i", src, "-vf", f"crop={w}:{h}:{x}:{y}", out)
    return out


def fit(src, out, W, H):
    ff("-i", src, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos,"
       f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={BEIGE},pad={W + 16}:{H + 16}:8:8:color={BEIGE}", out)
    return out


def stack(paths, out, cols):
    n = len(paths)
    if n == 1:
        ff("-i", paths[0], "-vf", f"pad=iw+16:ih+16:8:8:color={BEIGE}", out); return
    args = []
    for p in paths:
        args += ["-i", p]
    if cols >= n:   # one row of mixed widths
        ff(*args, "-filter_complex", f"hstack=inputs={n},pad=iw+16:ih+16:8:8:color={BEIGE}", out); return
    lay = []
    for i in range(n):
        r, c = divmod(i, cols)
        lay.append(f"{'+'.join(['w0'] * c) or '0'}_{'+'.join(['h0'] * r) or '0'}")
    ff(*args, "-filter_complex", f"xstack=inputs={n}:layout={'|'.join(lay)}:fill={BEIGE},pad=iw+16:ih+16:8:8:color={BEIGE}", out)


SIZES = {"turnaround": (None, 600), "expressions": (420, 420), "actions": (None, 520), "details": (600, 400)}
COLS = {"turnaround": 99, "expressions": 3, "actions": 99, "details": 3}


def build(cid, spec):
    global CUR; CUR = cid
    d = OUT / cid; d.mkdir(parents=True, exist_ok=True)
    tmp = d / "_tmp"; tmp.mkdir(exist_ok=True)
    hero = crop(["sheet", *spec["hero"]], d / "hero.png")
    if "hero_mask" in spec:   # paint out a neighbour that leaks into the lineup crop
        y, mw = spec["hero_mask"]   # mirror clean background over the right edge below row y
        m = tmp / "hero_masked.png"
        ff("-i", hero, "-filter_complex", f"[0]split[a][b];[a]crop=iw:{y}:0:0[t];[b]crop=iw:ih-{y}:0:{y},"
           f"fillborders=right={mw}:mode=mirror[u];[t][u]vstack", m)
        m.replace(hero)
    for stage in ("turnaround", "expressions", "actions", "details"):
        items = spec.get(stage, [])
        if stage == "turnaround":
            items = [["hero"]] + items
        if not items:
            continue
        W, H = SIZES[stage]
        cells = []
        for i, it in enumerate(items):
            c = crop(it, tmp / f"{stage}_{i}_raw.png")
            if W is None:   # keep aspect, fixed height
                o = tmp / f"{stage}_{i}.png"
                ff("-i", c, "-vf", f"scale=-2:{H}:flags=lanczos,pad=iw+16:ih+16:8:8:color={BEIGE}", o)
            else:
                o = fit(c, tmp / f"{stage}_{i}.png", W, H)
            cells.append(o)
        stack(cells, d / f"{stage}.png", COLS[stage])
    print(cid, "->", d)


if __name__ == "__main__":
    specs = json.loads(Path(sys.argv[1]).read_text())
    for cid in sys.argv[2:]:
        build(cid, specs[cid])
