"""hop11.py : shot i0 of Midnight Rush: Leo jumps from the street on to the hood while the light is still red.
Leo is cut out of his own filmed pictures, the place behind him comes from the Blender scene without him (hop11_masks.py), matched to the filmed colors."""
import sys, os, glob, math; import numpy as np; from PIL import Image, ImageFilter
sys.argv = ["screens11.py"]; import screens11 as S; P = S.P; H = "/tmp/vo/hop/"; NH = 15; OUT = "/tmp/e11/film/i0/graded/"; SRC = "/tmp/e11/film/i1/graded/"
mask = lambda f: Image.open(f"{H}m{f:04d}.png").convert("L"); A = lambda im: np.asarray(im, np.float32)
def box(a, n):
    for ax in (0, 1): q = np.cumsum(np.pad(a, [(n + 1, n) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), ax, dtype=np.float64); a = ((q[2 * n + 1:] - q[:-2 * n - 1]) if ax == 0 else (q[:, 2 * n + 1:] - q[:, :-2 * n - 1])) / (2 * n + 1)
    return a
def blur(a, r):
    """wide soft blur, made at quarter size"""
    n = max(1, r // 4); return np.stack([np.asarray(Image.fromarray(box(box(a[..., c].reshape(480, 4, 270, 4).mean((1, 3)), n), n).astype(np.float32)).resize((1080, 1920), Image.BICUBIC)) for c in range(a.shape[2])], 2)
def aligned(f, plate, im, m):
    """the camera moves in slowly: size and place of the plate for picture f"""
    g = lambda q: A(q.convert("L").crop((150, 700, 960, 1640)).resize((405, 470), Image.BOX)); T = g(im); W = A(m.filter(ImageFilter.MaxFilter(15)).crop((150, 700, 960, 1640)).resize((405, 470))) < 5; best = None
    def tr(z, dx, dy): return plate.transform(plate.size, Image.AFFINE, (1 / z, 0, 540 - 540 / z - dx, 0, 1 / z, 960 - 960 / z - dy), Image.BICUBIC)
    def cost(z, dx, dy): d = g(tr(z, dx, dy)); d = d - T; d = d[W]; return float(np.abs(d - np.median(d)).mean())
    p = (1., 0., 0.); c = cost(*p)
    for st in (.008, 4., 4.), (.004, 2., 2.), (.002, 1., 1.), (.001, .5, .5):
        go = True
        while go:
            go = False
            for i in range(3):
                for s in (-1, 1):
                    q = list(p); q[i] += s * st[i]; k = cost(*q)
                    if k < c - 1e-4: p, c, go = tuple(q), k, True
    print("plate for picture", f, [round(v, 3) for v in p], "difference", round(c, 2), flush=True); return tr(*p)
def empty(f):
    im = S.raw("i1", f); m = mask(f); big = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2)); pl = aligned(f, Image.open(H + "plate.png").convert("RGB"), im, m); a, b = A(im), A(pl); w = (A(m.filter(ImageFilter.MaxFilter(25))) < 3).astype(np.float32)[..., None]
    lum = lambda x: x + 4.; r = np.log(lum(a)) - np.log(lum(b)); r = np.clip(r, -1.2, 1.2); d = blur(r * w, 60) / np.maximum(blur(w, 60), .02); d = np.clip(d, -1., 1.); b = np.clip(np.exp(np.log(lum(b)) + d) - 4., 0, 255); return Image.composite(Image.fromarray(b.astype(np.uint8)), im, big)
def hop(k, E):
    """k = 0 .. NH-1"""
    f = 1 + k // 2; im, m = S.raw("i1", f), mask(f).filter(ImageFilter.MinFilter(3)); O = None; acc = np.zeros((1920, 1080, 3), np.float32)
    for j in range(8):      # eight moments inside one exposure: the jump is soft, not stuttering
        u = min(1, (k + .6 + j * .045) / NH); e = 1 - (1 - u) ** 1.6; dx = -470 * (1 - e); dy = 330 * (1 - e) - 4 * 330 * u * (1 - u); a = math.radians(-16 * (1 - e)); sq = 1 - .07 * max(0, 1 - abs(u - 1) / .12); cx, cy = 585, 1375; c, s = math.cos(a), math.sin(a)
        M = (c, s, cx - c * (cx + dx) - s * (cy + dy), -s / sq, c / sq, cy + s / sq * (cx + dx) - c / sq * (cy + dy)); L = im.transform(im.size, Image.AFFINE, M, Image.BICUBIC); q = m.transform(m.size, Image.AFFINE, M, Image.BICUBIC); acc += A(Image.composite(L, E[f], q))
    return Image.fromarray(np.clip(acc / 8 + .5, 0, 255).astype(np.uint8))
def job(a): k, im, C = a; S.OUT = "/tmp/e11/film/%s/hop/"; S.finish(im, "i1", k, C)
if __name__ == "__main__":
    import shutil
    C = P.curve("i1"); E = {f: empty(f) for f in range(1, 9)}; J = [(k + 1, hop(k, E), C) for k in range(NH)]; [q[1].save(f"/tmp/vo/hop/raw{q[0]}.png") for q in J[::3]]
    os.makedirs("/tmp/e11/film/i1/hop", exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: list(ex.map(job, J))
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); order = [f"/tmp/e11/film/i1/hop/{k:04d}.png" for k in range(1, NH + 1)] + [f"{SRC}{8 + k // 4:04d}.png" for k in range(20)]      # landed, fists up, still red
    [shutil.copy(p, f"{OUT}{i + 1:04d}.png") for i, p in enumerate(order)]; print(len(order), "pictures")
