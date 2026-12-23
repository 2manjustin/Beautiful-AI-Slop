"""sculpt.py - DESIGN D: hair and hands as ONE closed smooth mesh each.  Signed-distance field on a grid (base shell + broad swept
waves, blended with a wide smooth-union so grooves stay shallow) -> surface nets. numpy only; results are cached in assets/sculpt."""
import os, math, hashlib, inspect
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE = os.path.join(ROOT, "assets", "sculpt"); os.makedirs(CACHE, exist_ok=True)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def spline(P, n):
    P = np.asarray(P, float); m = len(P) - 1; out = []
    for i in range(n):
        f = min(i / (n - 1) * m, m - 1e-6); k = int(f); u = f - k; a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(m, k + 2)]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)
def seg2(px, py, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1); return np.hypot(px - ax - t * dx, py - ay - t * dy), t
def poly2(px, py, V):   # signed distance to a polygon (negative inside)
    d = np.full(px.shape, 1e9); ins = np.zeros(px.shape, bool); n = len(V)
    for i in range(n):
        a, b = V[i], V[(i + 1) % n]; d = np.minimum(d, seg2(px, py, a, b)[0]); c = (a[1] > py) != (b[1] > py)
        with np.errstate(divide="ignore", invalid="ignore"): ins ^= c & (px < (b[0] - a[0]) * (py - a[1]) / (b[1] - a[1] + 1e-30) + a[0])
    return np.where(ins, -d, d)
class Field:
    def __init__(s, lo, hi, res=.017, cen=(0, .05, .6)):
        s.res = res; s.ax = [np.arange(a, b + res, res) for a, b in zip(lo, hi)]; s.X, s.Y, s.Z = np.meshgrid(*s.ax, indexing="ij"); s.d = np.full(s.X.shape, 9.0); s.cen = np.array(cen, float)
    def add(s, d, k=.06): s.d = smin(s.d, d, k)
    def rbox(s, c, h, r): q = [np.abs(a - o) - (e - r) for a, o, e in zip((s.X, s.Y, s.Z), c, h)]; return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    def ell(s, c, r): p = [(a - o) for a, o in zip((s.X, s.Y, s.Z), c)]; k0 = np.sqrt(sum((a / e) ** 2 for a, e in zip(p, r))) + 1e-9; k1 = np.sqrt(sum((a / e / e) ** 2 for a, e in zip(p, r))) + 1e-9; return k0 * (k0 - 1) / k1
    def side_open(s, V): y, z = np.meshgrid(s.ax[1], s.ax[2], indexing="ij"); return poly2(y, z, V)[None]        # opening in the side view, all x
    def front_open(s, V, y1=-.30): x, z = np.meshgrid(s.ax[0], s.ax[2], indexing="ij"); return np.maximum(poly2(x, z, V)[:, None, :], s.Y - y1)
    def cut(s, d, k=.05): s.d = smax(s.d, -d, k)
    def lock(s, pts, w, h, groove=.012, strands=3, tip=.35, root=.5, k=.055, n=26, flat=1.0):
        """swept wave: elliptical section w (across) x h (out from the skull), shallow cosine grooves along it."""
        P = spline(pts, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); O = P - s.cen; O -= T * (O * T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True); S = np.cross(T, O)
        t = np.linspace(0, 1, n); pr = np.where(t < .5, root + (1 - root) * np.sin(np.minimum(t / .35, 1) * math.pi / 2), 1 - (1 - tip) * np.clip((t - .5) / .5, 0, 1) ** 1.6)
        m = w + .12; lo, hi = P.min(0) - m, P.max(0) + m; I = tuple(slice(max(0, np.searchsorted(a, l) - 1), np.searchsorted(a, u) + 1) for a, l, u in zip(s.ax, lo, hi)); Q = np.stack([s.X[I], s.Y[I], s.Z[I]], -1); sh = Q.shape[:3]
        if 0 in sh: return
        Q = Q.reshape(-1, 3); best = np.full(len(Q), 1e9); idx = np.zeros(len(Q), int)
        for i in range(n): e = ((Q - P[i]) ** 2).sum(1); b = e < best; best[b] = e[b]; idx[b] = i
        R = Q - P[idx]; al = (R * T[idx]).sum(1); ft = np.clip(idx + al / np.maximum(1e-6, np.linalg.norm(P[1:] - P[:-1], axis=1).mean()), 0, n - 1); i0 = np.minimum(ft.astype(int), n - 2); f = (ft - i0)[:, None]
        L = lambda A: A[i0] * (1 - f) + A[i0 + 1] * f; p = L(pr[:, None])[:, 0]; R = Q - L(P); u = (R * L(S)).sum(1); v = (R * L(O)).sum(1); al = (R * L(T)).sum(1); ww, hh = w * p, h * p ** .7
        k0 = np.sqrt((u / ww) ** 2 + (v / hh) ** 2 + (al / hh) ** 2) + 1e-9; k1 = np.sqrt((u / ww ** 2) ** 2 + (v / hh ** 2) ** 2 + (al / hh ** 2) ** 2) + 1e-9; d = k0 * (k0 - 1) / k1
        if groove: d = d + groove * p * np.clip(v / hh + .4, 0, 1) * (.5 - .5 * np.cos(2 * math.pi * strands * np.clip(u / ww * .5 + .5, 0, 1)))
        s.d[I] = smin(s.d[I], d.reshape(sh), k)
    def mesh(s, smooth=2): return nets(s.d, [a[0] for a in s.ax], s.res, smooth)
def nets(d, org, res, smooth=2):
    """naive surface nets -> verts, quads (outward)."""
    d = np.pad(d, 1, constant_values=1.0); ins = d < 0; nx, ny, nz = d.shape; c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o, A: A[o[0]:nx - 1 + o[0], o[1]:ny - 1 + o[1], o[2]:nz - 1 + o[2]]
    cnt = sum(sl(o, ins).astype(int) for o in c); act = (cnt > 0) & (cnt < 8); A = np.argwhere(act); acc = np.zeros((len(A), 3)); num = np.zeros(len(A))
    for a in c:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; da = d[tuple((A + a).T)]; db = d[tuple((A + b).T)]; m = (da < 0) != (db < 0); t = da[m] / (da[m] - db[m]); p = np.tile(np.array(a, float), (m.sum(), 1)); p[:, ax] = t; acc[m] += p; num[m] += 1
    V = A + acc / num[:, None]; idx = np.full(act.shape, -1); idx[tuple(A.T)] = np.arange(len(A)); F = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; e = np.zeros(3, int); e[ax] = 1; E = np.argwhere(ins); E = E[(E < np.array(d.shape) - 2).all(1) & (E > 0).all(1)]
        for sg in (1, -1):
            N = E + e * sg; m = ~ins[tuple(N.T)]; B = np.where(sg > 0, E[m], N[m]); du = np.eye(3, dtype=int)[u]; dv = np.eye(3, dtype=int)[v]; q = np.stack([idx[tuple((B - o).T)] for o in (du + dv, dv, 0 * du, du)], 1); F.append(q if sg > 0 else q[:, ::-1])
    F = np.concatenate(F); F = F[(F >= 0).all(1)]
    for _ in range(smooth):
        s = np.zeros_like(V); n = np.zeros(len(V))
        for i in range(4): np.add.at(s, F[:, i], V[F[:, (i + 1) % 4]] + V[F[:, i - 1]]); np.add.at(n, F[:, i], 2)
        V = V * .5 + s / np.maximum(n, 1)[:, None] * .5
    return (V - 1) * res + np.array(org), F
def cached(name, fn, *a):
    h = hashlib.md5((open(os.path.abspath(__file__)).read() + repr(a)).encode()).hexdigest()[:10]; p = os.path.join(CACHE, f"{name}_{h}.npz")
    if os.path.exists(p): z = np.load(p); return z["V"], z["F"]
    V, F = fn(*a)
    for q in os.listdir(CACHE):
        if q.startswith(name + "_") and len(q) == len(name) + 15: os.remove(os.path.join(CACHE, q))
    np.savez_compressed(p, V=V, F=F); return V, F
FAR = 2.0
def under(*pts): return [(-FAR, -1), (-FAR, pts[0][1])] + list(pts) + [(FAR, pts[-1][1]), (FAR, -1)]
# ------------------------------------------------------------------ hair. chin z=0, skull 1.13 wide x 1.09 deep x 1.09 tall, face at -Y
LO, HI = (-.95, -.92, -.02), (.95, .98, 1.72)
def comb(c, per): return .5 - .5 * np.cos(2 * math.pi * c / per)
def hair_GRANDPA():
    f = Field(LO, HI); f.d = f.rbox((0, .03, .62), (.645, .62, .59), .27)
    f.lock([(.33, .36, 1.05), (.10, .36, 1.17), (-.20, .37, 1.16), (-.50, .38, .98)], .30, .13, 0, 1, .9, .8, .16); f.lock([(.33, .02, 1.07), (.10, .0, 1.23), (-.20, .0, 1.23), (-.50, .04, 1.03)], .32, .13, 0, 1, .9, .8, .16)
    f.lock([(.30, -.32, 1.08), (.16, -.46, 1.24), (-.08, -.52, 1.32), (-.32, -.48, 1.24), (-.50, -.32, 1.13), (-.55, -.05, 1.09), (-.50, .25, 1.05)], .21, .16, 0, 1, .55, .8, .07)      # one front roll that dies into the side
    for y in (-.30, .10): f.lock([(.36, y, 1.05), (.46, y, 1.14), (.56, y + .03, 1.02), (.60, y + .08, .84)], .26, .10, 0, 1, .7, .7, .10)
    top = np.clip((f.Z - .98) / .16, 0, 1); side = np.clip((np.abs(f.X) - .50) / .10, 0, 1) * (1 - top); back = np.clip((f.Y - .48) / .10, 0, 1) * (1 - top)
    f.d += .017 * top * comb(f.Y * .95 + f.X * .30 + .25 * f.X ** 2, .175) + .015 * side * (1 - back) * comb(f.Z * .85 + f.Y * .50, .165) + .012 * back * comb(f.X, .19)      # shallow combed grooves
    f.d += .05 * np.exp(-((f.X - .335 - .04 * f.Y) / .028) ** 2) * np.clip((f.Z - 1.0) / .08, 0, 1) * np.clip((.42 - f.Y) / .15, 0, 1)                                       # side part
    f.cut(f.side_open(under((-.36, .97), (-.29, .86), (-.265, .54), (-.23, .47), (-.07, .47), (-.035, .55), (.06, .60), (.18, .52), (.28, .33), (.33, .17))), .030); return f.mesh()
def hair_TEEN():
    f = Field(LO, HI); f.d = f.rbox((0, .035, .66), (.625, .60, .54), .10); f.cut(f.side_open(under((-.40, .97), (-.39, .61), (.19, .61), (.20, .31))), .02)
    yy = np.where(np.abs(f.X) > .50, f.Y, f.X); f.d += .011 * np.exp(-(((yy / .15) % 1 - .5) / .10) ** 2) * (f.Z < .98)                       # fine vertical cuts in the block
    f.add(f.rbox((0, -.50, 1.02), (.625, .15, .15), .10), .05)
    for x, z, r in ((-.50, 1.05, .18), (-.27, 1.07, .20), (.0, 1.075, .20), (.27, 1.07, .20), (.50, 1.05, .18)): f.add(f.ell((x, -.50 + .07 * abs(x), z), (r * .93, .185, .19)), .055)
    for x, y, z, r in ((-.02, -.18, 1.24, .27), (-.33, -.16, 1.19, .24), (.32, -.18, 1.20, .24), (-.19, .14, 1.24, .26), (.20, .12, 1.25, .26), (-.50, .06, 1.10, .20), (.50, .04, 1.10, .20), (0, .40, 1.14, .25), (-.34, .40, 1.10, .23), (.36, .38, 1.10, .23), (-.54, .36, 1.05, .17), (.54, .34, 1.05, .17)): f.add(f.ell((x, y, z), (r * 1.04, r * 1.02, r * .88)), .06)
    return f.mesh(1)
def hair_GRANDMA():
    """round cap; overlapping rows of big soft scallops (a field on the cap, so nothing can gap), waves from the part over them."""
    f = Field(LO, HI); base = f.rbox((0, .07, .87), (.70, .68, .67), .50); ang = np.arctan2(f.X, f.Y - .07); out = base.copy(); q = np.random.default_rng(8)
    for i, z0 in enumerate((1.20, .98, .76, .55, .36)):
        n = (9, 11, 11, 10, 9)[i]; sg = np.sign(f.X + 1e-9); u = ang * n / (2 * math.pi) + (.5 if i % 2 else 0) + .30 * sg * (f.Z - z0) / .22; c = np.abs(np.cos(math.pi * u)); lid = np.floor(u + .5).astype(int); jz = q.uniform(-.03, .03, 64)[lid % 64]
        low = z0 - .10 - .075 * c + jz; v = np.clip((f.Z - low) / .30, 0, 1); t = .112 * np.sin(math.pi * np.minimum(v ** .55, 1)) * (.30 + .70 * c ** .7) * (f.Z > low)
        t -= .014 * comb(u + .5 * v, .34) * np.clip(c * 2 - .6, 0, 1) * (t > .03); out = smin(out, base - t + np.maximum(low - f.Z, 0) * .7, .030)
    f.d = out; f.cut(f.side_open(under((-.52, 1.02), (-.46, .80), (-.30, .66), (-.12, .52), (.02, .36), (.12, .22))), .06); px = .10
    for s in (-1, 1):
        for y, up in ((.36, -.05), (.10, .0), (-.14, .02)): f.lock([(px, y, 1.30), (px + s * .16, y - .03, 1.44 + up), (s * .38, y + .03, 1.38 + up), (s * .56, y - .03, 1.22), (s * .68, y + .05, 1.08)], .17, .10, .018, 3, .40, .6, .05)
        f.lock([(px, -.36, 1.24), (px + s * .13, -.52, 1.36), (s * .36, -.60, 1.27), (s * .52, -.56, 1.10), (s * .65, -.50, .99), (s * .70, -.38, .86), (s * .75, -.24, .80)], .165, .11, .018, 3, .30, .5, .05)
        f.lock([(px + s * .04, -.50, 1.14), (px + s * .20, -.60, 1.17), (s * .44, -.60, 1.05), (s * .58, -.54, .90), (s * .64, -.46, .76)], .085, .075, .008, 2, .3, .4, .05)
    return f.mesh()
def hair_MOM():
    f = Field((-1.05, -.92, -.02), (.95, 1.42, 1.62)); f.d = f.rbox((0, .04, .72), (.60, .585, .60), .34); f.cut(f.side_open(under((-.52, 1.0), (-.47, .88), (-.37, .80), (-.30, .56), (-.25, .52), (-.14, .70), (.02, .62), (.18, .40), (.30, .26))), .045); px = .27
    for y, up in ((.42, -.06), (.18, .0), (-.06, .02)): f.lock([(px, y, 1.20), (.06, y - .02, 1.36 + up), (-.26, y + .02, 1.32 + up), (-.52, y + .12, 1.10), (-.655, y + .24, .78)], .20, .085, .014, 4, .65, .6, .07); f.lock([(px, y, 1.20), (.42, y, 1.27 + up), (.58, y + .06, 1.05), (.635, y + .16, .74)], .18, .075, .013, 3, .6, .6, .06)
    f.lock([(px, -.34, 1.20), (.10, -.52, 1.30), (-.18, -.60, 1.21), (-.42, -.58, 1.04), (-.60, -.42, .90), (-.665, -.12, .78), (-.645, .25, .64)], .205, .085, .014, 4, .55, .5, .05)     # big side-swept sheet
    f.lock([(px, -.40, 1.17), (.12, -.57, 1.19), (-.06, -.625, 1.06), (-.20, -.62, .93), (-.28, -.60, .86)], .125, .055, .009, 3, .10, .5, .045)
    f.lock([(px, -.38, 1.17), (.40, -.55, 1.14), (.52, -.58, .98), (.585, -.53, .84), (.615, -.46, .72)], .115, .065, .010, 3, .15, .5, .05)
    for s in (-1, 1):
        for a in range(3): f.lock([(s * .625, -.20 + .12 * a, .84 - .12 * a), (s * .65, .14 + .08 * a, .72 - .10 * a), (s * .54, .50, .58 - .07 * a), (-.10 + s * .10, .70, .50 - .03 * a)], .12, .055, .009, 3, .7, .5, .06)
    c = np.array((-.36, .98, .44)); f.add(f.ell((-.18, .70, .48), (.30, .24, .22)), .10); f.add(f.ell(c, (.30, .29, .33)), .05)
    for i in range(5): a = i / 5 * 2 * math.pi; e = lambda b, r, y: tuple(c + np.array((r * math.cos(b) - y * .25, y, r * 1.12 * math.sin(b)))); f.cen = c; f.lock([e(a - .6, .16, .20), e(a, .27, .13), e(a + .7, .33, -.02), e(a + 1.3, .28, -.14)], .15, .07, .010, 3, .5, .5, .045)
    return f.mesh()
def hair_GIRL():
    f = Field((-.95, -.92, -.02), (.95, .98, 1.45)); f.d = f.rbox((0, .03, .62), (.625, .60, .585), .24); f.cut(f.side_open(under((-.50, .97), (-.47, .60), (-.42, .15))), .04); px = .08
    for a, z, w in ((-.10, .84, .18), (-.38, .78, .20), (-.55, .70, .11), (.30, .85, .17), (.52, .74, .12)): f.lock([(px + (a - px) * .15, -.34, 1.17), (px + (a - px) * .5, -.54, 1.13), (px + (a - px) * .85, -.60, .99), (a, -.595 + .10 * max(0, abs(a) - .3), z)], w, .055, .009, 2, .12, .6, .05)
    for y in (-.22, .04, .30):
        for s in (-1, 1): f.lock([(px, y, 1.17), (px + s * .22, y, 1.225), (s * .48, y + .02, 1.14), (s * .625, y + .05, .86), (s * .635, y + .06, .5)], .17, .055, .012, 4, .8, .6, .06)
    for s in (-1, 1): f.lock([(s * .56, -.46, .98), (s * .625, -.45, .70), (s * .63, -.42, .40), (s * .60, -.40, .16)], .10, .05, .008, 2, .35, .5, .05)
    f.d = np.maximum(f.d, .13 - f.Z); return f.mesh()
def hair_TAIL():
    """one short chunky pigtail, root at the origin leaving along +X, drooping."""
    f = Field((-.12, -.42, -.62), (.86, .42, .42), .015, (.30, 0, -.30)); f.d = f.ell((.12, 0, .01), (.16, .125, .125))
    for y, L, dz in ((-.14, .92, -.03), (.0, 1.10, .05), (.14, .96, -.02), (-.05, .78, -.10), (.08, .72, -.12)): f.lock([(.02, y * .3, .0), (.20, y * .8, .12 + dz), (.42 * L, y * 1.2, .10 + dz), (.56 * L, y * 1.4, -.08 + dz), (.54 * L, y * 1.35, -.36 * L)], .13, .085, .013, 2, .06, .55, .045)
    return f.mesh()
# ------------------------------------------------------------------ hands: rounded mitt, fingers along -Z, back of the hand towards +Y
def hand(kind, w, dp):
    """w = width across the knuckles (X), dp = wrist thickness (Y).  flat: fingers rest and curl down short; grip: closed C round an edge; pinch: tight."""
    R = .013; f = Field((-w / 2 - .06, -.72, -1.0), (w / 2 + .06, dp / 2 + .10, .10), R); y, z = np.meshgrid(f.ax[1], f.ax[2], indexing="ij"); th = .235; top = dp / 2 - th / 2
    if kind == "flat": C = [(top - .01, .0), (top, -.18), (top - .01, -.36), (top - .08, -.47), (top - .17, -.50)]; T = [(top - .16, .0), (top - .18, -.16), (top - .17, -.30)]; tt = .20
    elif kind == "grip": C = [(top - .02, .0), (top + .01, -.17), (top - .02, -.34), (top - .11, -.45), (top - .23, -.485), (top - .34, -.46)]; T = [(top - .26, .0), (top - .31, -.08), (top - .35, -.15)]; tt = .18
    else: C = [(top - .02, .0), (top, -.15), (top - .04, -.30), (top - .13, -.37), (top - .21, -.36)]; T = [(top - .26, .0), (top - .28, -.12), (top - .25, -.21)]; tt = .16
    P = spline(C, 22); d = np.full(y.shape, 9.0)
    for a, b in zip(P, P[1:]): d = np.minimum(d, seg2(y, z, a, b)[0])
    d -= th / 2; e = np.full(y.shape, 9.0)
    for a, b in zip(T, T[1:]): e = np.minimum(e, seg2(y, z, a, b)[0])
    d = smin(d, e - tt / 2, .07); d = smin(d, np.maximum(np.maximum(np.abs(y) - dp / 2 * .92, -.10 - z), z - .06), .10); r = .085; q0 = d[None] + r; q1 = np.abs(f.X) - (w / 2 - r) + .03 * np.clip(-f.Z - .35, 0, 1)
    f.d = np.sqrt(np.maximum(q0, 0) ** 2 + np.maximum(q1, 0) ** 2) + np.minimum(np.maximum(q0, q1), 0) - r; return f.mesh(2)
def tash():
    f = Field((-.42, -.16, -.16), (.42, .12, .14), .0095, (0, .25, 0))
    for s in (-1, 1): f.lock([(-s * .03, -.035, .045), (s * .10, -.045, .035), (s * .22, -.03, -.03), (s * .335, .0, -.055)], .072, .045, .014, 3, .12, .75, .02)
    return f.mesh(1)
def brow():
    f = Field((-.20, -.08, -.10), (.20, .08, .10), .008, (0, .3, 0)); f.lock([(-.13, 0, -.012), (-.04, 0, .018), (.05, 0, .016), (.14, .0, -.022)], .036, .024, .007, 3, .5, .8, .02); return f.mesh(1)
if __name__ == "__main__":
    import time
    for n in ("GRANDPA", "TEEN", "GRANDMA", "MOM", "GIRL", "TAIL"): t = time.time(); V, F = cached("hair_" + n, globals()["hair_" + n]); print(n, len(V), len(F), V.min(0).round(2), V.max(0).round(2), "%.1fs" % (time.time() - t))
