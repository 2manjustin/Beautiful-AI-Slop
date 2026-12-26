"""same.py: after a shot was exported again, which of its pictures are still right?

Compares two exports of a shot, not their pictures. A picture is kept only when everything Roblox Studio would show in it is the same: every mesh, colour picture,
material and lamp, and for that moment the camera, all positions, hidden parts, faces and moving shapes. Anything unknown or different counts as changed."""
import base64
import numpy as np
from PIL import Image
NEAR = 2e-4      # studs. Moving shapes are stored rounded, so the same shape can differ by less than this (under a tenth of a picture point)
MOMENT = {"hidden", "imgseq", "cf", "df", "dframes", "dscale", "half", "center", "v", "n", "uv", "t", "img", "nv"}      # looked at one by one below
TOP = {"key", "key_kept", "stretched", "frames", "tm", "vfov", "focus", "cam", "parts", "images", "deform", "pal"}


class Export:
    def __init__(self, S, J, R): self.S, self.J, self.R, self.N, self.seen = S, J, R, J["frames"], {}
    def raw(self, n):
        import zstandard
        return zstandard.ZstdDecompressor().decompress(base64.b64decode(self.S.get(self.R[n])), max_output_size=2 ** 31) if n in self.R else b""
    def rows(self, n):      # 12 numbers per moment
        if n not in self.seen: self.seen[n] = np.frombuffer(self.raw(n), "<f4").reshape(-1, 12)
        return self.seen[n]
    def picture(self, i): return self.R.get(f"i{i}")
    def shapes(self, f):
        """moving shapes of one moment: {part number: (points in the shot, directions)}"""
        b = self.raw(f"f{f}"); o = 0; out = {}
        while o < len(b):
            k = int(np.frombuffer(b, "<u4", 1, o)[0]); o += 4; p = self.J["parts"][k]; n = p["nv"]; P = np.frombuffer(b, "<i2", n * 3, o).reshape(-1, 3) * p["dscale"] + np.array(p["center"]); o += n * 6; out[k] = (P, np.frombuffer(b, "i1", n * 3, o).reshape(-1, 3).astype(int)); o += n * 3; o += -o % 4
        return out


def moving(p): return bool(p.get("dframes") or p.get("df"))


def scene_same(a, b):
    """everything that does not change from moment to moment"""
    A, B = a.J, b.J; rest = lambda J: {k: v for k, v in J.items() if k not in TOP}
    if rest(A) != rest(B) or len(A["parts"]) != len(B["parts"]) or [a.picture(i) for i in A["pal"]] != [b.picture(i) for i in B["pal"]]: return False
    for k, (p, q) in enumerate(zip(A["parts"], B["parts"])):
        if {x: v for x, v in p.items() if x not in MOMENT} != {x: v for x, v in q.items() if x not in MOMENT} or moving(p) != moving(q) or p["nv"] != q["nv"] or (f"c{k}" in a.R) != (f"c{k}" in b.R): return False
        if ("img" in p) != ("img" in q) or ("img" in p and a.picture(p["img"]) != b.picture(q["img"])) or ("imgseq" in p) != ("imgseq" in q): return False
        if a.R[f"m{k}"] == b.R[f"m{k}"] and p["center"] == q["center"]: continue
        if not moving(p): return False
        n = p["nv"] * 12; x, y = a.raw(f"m{k}"), b.raw(f"m{k}")      # points, directions, then picture places and triangles
        if x[2 * n:] != y[2 * n:]: return False
    return True


def signs(e):
    """per moment one text of everything but the moving shapes; None when shapes are not stored for every moment"""
    J = e.J
    if any(moving(p) and not all(p.get("dframes") or [0]) for p in J["parts"]): return None
    at = lambda v, f: v[f] if isinstance(v, list) else v; C = [k for k in range(len(J["parts"])) if f"c{k}" in e.R]; out = []
    for f in range(e.N):
        q = [e.rows("cam")[f].tobytes(), at(J["vfov"], f), at(J["focus"], f)] + [e.rows(f"c{k}")[f].tobytes() for k in C]
        for p in J["parts"]:
            if "hidden" in p: q.append(at(p["hidden"], f))
            if "imgseq" in p: q.append(e.picture(p["imgseq"][f]))
        out.append(repr(q))
    return out


def pairs(a, b):
    """{moment of the new export b: moment of the old export a that shows exactly the same}, both counted from 0. None = another scene, nothing can be kept"""
    if not scene_same(a, b): return None
    x, y = signs(a), signs(b)
    if x is None or y is None: return {}
    where = {}; out = {}
    for f, t in enumerate(x): where.setdefault(t, []).append(f)
    for f, t in enumerate(y):
        G = sorted(where.get(t, []), key=lambda g: abs(g - f))[:4]
        if not G: continue
        if a.J.get("deform") is None and not any(n[0] == "f" and n[1:].isdigit() for n in b.R): out[f] = G[0]; continue
        new = b.shapes(f)
        for g in G:
            old = a.shapes(g)
            if old.keys() == new.keys() and all(np.abs(old[k][0] - new[k][0]).max() <= NEAR and np.abs(old[k][1] - new[k][1]).max() <= 1 for k in new): out[f] = g; break
    return out


def light_same(old, new):
    """is the Blender light picture lit as before? Somebody may stand differently, but most of it must be equal (rendering again changes a picture point by 1 of 255 at most)"""
    L = lambda p: np.asarray(Image.open(p).convert("RGB").resize((135, 240), Image.BOX)).astype(int)
    return bool((np.abs(L(old) - L(new)).max(2) > 2).mean() < .4)
