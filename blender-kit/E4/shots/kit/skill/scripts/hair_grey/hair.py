"""hair.py - sculpted hair for GRANDPA and GRANDMA.   build(cid, head_dims, parent, mat=None) -> object
Hair space = design D/E's `hp` empty: origin at the chin line centre, face towards -Y, +Z up, +X = viewer's right seen from the front.
head_dims = (width, depth, height) of the head block (D and E: fig.hw, fig.hd, fig.hh).
How: broad lofted lock sheets (guide curves -> surface, flowing ridges, crisp lifted edges, closed solids) laid over a cut base shell,
then one voxel union + light smoothing = ONE closed static mesh, parented to the head. Meshes are cached in cache/*.npz."""
import os, math, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, "cache"); os.makedirs(CACHE, exist_ok=True)
REF = (1.1408, .9384, 1.0856)      # head block the hair is authored on
# ------------------------------------------------------------------ helpers
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def cr(P, n):
    """catmull-rom through the rows of P (m, ...) sampled at n even steps"""
    P = np.asarray(P, float); m = len(P) - 1; f = np.minimum(np.linspace(0, 1, n) * m, m - 1e-6); k = f.astype(int); u = (f - k).reshape((-1,) + (1,) * (P.ndim - 1))
    a, b, c, d = P[np.maximum(0, k - 1)], P[k], P[k + 1], P[np.minimum(m, k + 2)]
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
def arc(P, n):
    """resample a polyline spline to n points of equal arc length"""
    q = cr(P, 160); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, q[:, i]) for i in range(3)], 1)
def grid_faces(nc, nt, flip=False):
    i, j = np.meshgrid(np.arange(nc - 1), np.arange(nt - 1), indexing="ij"); a = i * nt + j; F = np.stack([a, a + nt, a + nt + 1, a + 1], -1).reshape(-1, 4); return F[:, ::-1] if flip else F
def solid(T, B):
    """close a top grid and a bottom grid (nc, nt, 3) into one solid"""
    nc, nt = T.shape[:2]; n = nc * nt; F = [grid_faces(nc, nt), grid_faces(nc, nt, True) + n]; r = np.r_[np.arange(nt) , (np.arange(1, nc) * nt + nt - 1), ((nc - 1) * nt + np.arange(nt - 2, -1, -1)), (np.arange(nc - 2, 0, -1) * nt)]
    q = np.roll(r, -1); F.append(np.stack([r, r + n, q + n, q], 1)[:, ::-1]); return np.concatenate([T.reshape(-1, 3), B.reshape(-1, 3)]), np.concatenate(F)
def normals(P):
    a = np.gradient(P, axis=0); b = np.gradient(P, axis=1); n = np.cross(a, b); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)
def ridge(s, sharp=.55):
    """0 on the crown of a strand, 1 in the crease; s counts strands"""
    return 1 - np.abs(np.sin(math.pi * s)) ** sharp
def rbox(X, Y, Z, c, h, r): q = [np.abs(a - o) - (e - r) for a, o, e in zip((X, Y, Z), c, h)]; return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def poly2(px, py, V):
    d = np.full(px.shape, 1e9); ins = np.zeros(px.shape, bool); n = len(V)
    for i in range(n):
        (ax, ay), (bx, by) = V[i], V[(i + 1) % n]; dx, dy = bx - ax, by - ay; t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1); d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy))
        c = (ay > py) != (by > py)
        with np.errstate(divide="ignore", invalid="ignore"): ins ^= c & (px < dx * (py - ay) / (dy + 1e-30) + ax)
    return np.where(ins, -d, d)
def nets(d, org, res):
    """surface nets of a signed field -> verts, quads (outward)"""
    d = np.pad(d, 1, constant_values=1.0); ins = d < 0; nx, ny, nz = d.shape; c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o, A: A[o[0]:nx - 1 + o[0], o[1]:ny - 1 + o[1], o[2]:nz - 1 + o[2]]
    cnt = sum(sl(o, ins).astype(np.int8) for o in c); act = (cnt > 0) & (cnt < 8); A = np.argwhere(act); acc = np.zeros((len(A), 3)); num = np.zeros(len(A))
    for a in c:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; da = d[tuple((A + a).T)]; db = d[tuple((A + b).T)]; m = (da < 0) != (db < 0); t = da[m] / (da[m] - db[m]); p = np.tile(np.array(a, float), (m.sum(), 1)); p[:, ax] = t; acc[m] += p; num[m] += 1
    V = A + acc / num[:, None]; idx = np.full(act.shape, -1); idx[tuple(A.T)] = np.arange(len(A)); F = []; I = np.eye(3, dtype=int)
    for ax in range(3):
        e = I[ax]; hi = tuple(slice(1, None) if k == ax else slice(None) for k in range(3)); lo = tuple(slice(None, -1) if k == ax else slice(None) for k in range(3)); du, dv = I[(ax + 1) % 3], I[(ax + 2) % 3]
        for sg in (1, -1):
            E = np.argwhere(ins[lo] & ~ins[hi] if sg > 0 else ~ins[lo] & ins[hi]); E = E[(E > 0).all(1)]; q = np.stack([idx[tuple((E - o).T)] for o in (du + dv, dv, 0 * du, du)], 1); F.append(q if sg > 0 else q[:, ::-1])
    F = np.concatenate(F); return (V - 1) * res + np.array(org), F[(F >= 0).all(1)]
def loft(G, nc, nt, disp=None, inner=None, thick=.16, warp=None):
    """sheet from guide curves G [guide][point]; c runs over the guides, t along the hair. disp(c, t) pushes out along the normal.
    inner = point the underside shrinks towards, so lifted edges show a real sloping underside."""
    g = np.stack([arc(p, nt) for p in G]); P = cr(g, nc); c, t = np.meshgrid(np.linspace(0, 1, nc), np.linspace(0, 1, nt), indexing="ij"); N = normals(P); I = np.array(inner if inner is not None else (0, .05, .8), float)
    if (N * (P - I)).sum(-1).mean() < 0: N = -N
    T = P + N * disp(c, t)[..., None] if disp else P
    th = thick(c, t)[..., None] if callable(thick) else thick
    B = P + (I - P) * th; return solid(T, B)
# ------------------------------------------------------------------ strands on a cap (field tools shared with hair_black)
import importlib.util
def _hb():
    s = importlib.util.spec_from_file_location("hb_field", os.path.join(HERE, "..", "hair_black", "hair.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def strand(f, base, pts, off, w, h, k=.02, prof=None, gr=.10, ng=1, n=72, tilt=0., dish=0.):
    """one combed lock lying on the smooth cap `base` (a Field): pts = path near the cap, off = lift along it (0 = centre line on the cap),
    prof = [(t, width scale)], gr / ng = depth and number of soft grooves, tilt = shingle angle (one edge raised over the neighbour),
    dish = scoop above the rounded end, which leaves a raised crescent rim"""
    P = base.snap(cr(pts, n)); N = base.grad(P); t = np.linspace(0, 1, n); P = P + N * np.interp(t, np.linspace(0, 1, len(off)), off)[:, None]
    if tilt: T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = N * math.cos(tilt) + np.cross(T, N) * math.sin(tilt)
    for _ in range(6): P[1:-1] = .25 * P[:-2] + .5 * P[1:-1] + .25 * P[2:]
    J, Q, idx = f._near(P, w + .10); t, u, v, al = f._frame(P, N, Q, idx); pf = prof or CURL; p = np.interp(t, [a for a, _ in pf], [b for _, b in pf]); ww = w * p; hh = h * np.maximum(p, .2) ** .7
    s = np.clip(u / ww, -1.2, 1.2); hh = hh * (1 - gr * np.abs(np.cos(math.pi * (ng * s + ng - 1) / 2)) ** 5 * (np.abs(s) < 1) * (v > 0) * ss(.0, .2, t) * (1 - ss(.75, 1, t))); hh = hh * (1 - dish * (v > 0) * np.clip(1 - 1.15 * s * s, 0, 1) * ss(.38, .60, t) * (1 - ss(.80, .95, t))); m = np.minimum(ww, hh)
    a = np.sqrt((u / ww) ** 2 + (v / hh) ** 2 + (al / m) ** 2) + 1e-9; b = np.sqrt((u / ww ** 2) ** 2 + (v / hh ** 2) ** 2 + (al / m ** 2) ** 2) / a + 1e-9
    f.d[J] = smin(f.d[J], (a - 1) / b, k)
def soft(d, n):
    """tiny blur of the field: closes pin-hole pits between lock roots"""
    for _ in range(n):
        for ax in range(3): d = .5 * d + .25 * (np.roll(d, 1, ax) + np.roll(d, -1, ax))
    return d
CURL = [(0, .40), (.25, .80), (.55, 1.0), (.78, .98), (.90, .80), (1, .46)]
TIP = [(0, .45), (.2, .9), (.5, 1.0), (.75, .80), (.92, .42), (1, .14)]
LONG = [(0, .5), (.15, .85), (.5, 1), (.8, .85), (1, .35)]
# ------------------------------------------------------------------ GRANDPA
def grandpa(res=.0125):
    hb = _hb(); lo, hi = (-.90, -.80, .10), (.90, .84, 1.72); g = hb.Field(lo, hi, res); f = hb.Field(lo, hi, res); w = 1 - .10 * (1 - ss(.15, .60, g.Z)); yc = .05 - .07 * (1 - ss(.15, .60, g.Z))
    g.d = smin(rbox(g.X / w, (g.Y - yc) / w, g.Z, (0, 0, .69), (.600, .520, .660), .44), rbox(g.X / w, (g.Y - yc) / w, g.Z, (0, 0, .60), (.592, .510, .50), .22), .05); f.d = g.d.copy(); P = .29
    S = lambda *a, **k: strand(f, g, *a, **k)
    for s in (-1, 1):       # sides: broad locks combed back and down, each one stepping over the one below
        x = s * .612
        for y0, z0, dz, W in ((-.25, .60, .22, .13), (-.33, .76, .25, .14), (-.36, .92, .27, .145), (-.34, 1.05, .27, .140)): S([(x, y0, z0), (x, y0 + .22, z0 + .015), (x, y0 + .50, z0 - dz * .42), (x * .95, y0 + .80, z0 - dz * 1.15), (x * .6, .60, z0 - dz * 1.75)], (.0, .020, .022, .010, -.01), W, .052, k=.018, prof=LONG, gr=.13, ng=2, tilt=s * .18)
        S([(x, -.20, .92), (x, -.215, .76), (x, -.20, .62), (x, -.19, .50)], (-.02, .0, .0, -.01), .085, .038, k=.04, prof=[(0, .7), (.4, 1), (1, .85)], gr=0)
    for x, z in ((-.42, .92), (.40, .92), (-.22, 1.0), (.20, 1.0), (0, 1.02)): S([(x, .60, z), (x * .98, .62, z - .26), (x * .9, .60, z - .52), (x * .82, .52, z - .78)], (.0, .034, .034, .012), .165, .062, k=.018, prof=LONG, gr=.16, ng=2, tilt=.16 if x > 0 else -.16)
    y, z = np.meshgrid(f.ax[1], f.ax[2], indexing="ij")
    V = [(-2, -1), (-2, 1.13), (-.42, 1.13), (-.40, 1.05), (-.395, .95), (-.385, .87), (-.355, .80), (-.30, .73), (-.285, .62), (-.268, .50), (-.135, .49), (-.108, .54), (-.065, .625), (.0, .66), (.07, .63), (.115, .53), (.165, .28), (.21, .205), (2, .205), (2, -1)]
    f.d = smax(f.d, -poly2(y, z, V)[None], .035)
    S([(P, -.40, 1.25), (P, -.15, 1.36), (P, .15, 1.36), (P, .42, 1.25)], (-.02, .0, .0, -.02), .12, .05, k=.04, gr=0)      # floor of the parting
    # crown: long strands from the part over to his right and back, each lying a little over the one behind it
    for y0, e, W in ((.42, .14, .17), (.25, .19, .175), (.07, .22, .18), (-.10, .24, .18)): S([(P, y0, 1.35), (.10, y0 - .05, 1.42), (-.18, y0 - .03, 1.42), (-.44, y0 + .06, 1.32), (-.64, y0 + e, 1.10), (-.68, min(y0 + e + .22, .52), .90), (-.55, min(y0 + e + .42, .62), .72)], (.0, .050, .065, .050, .035, .015, -.01), W, .080, k=.012, prof=LONG, gr=.15, ng=2, tilt=-.30)
    S([(P, -.28, 1.30), (.10, -.34, 1.40), (-.16, -.31, 1.42), (-.42, -.21, 1.35), (-.60, .0, 1.24), (-.68, .22, 1.10), (-.64, .44, .96)], (.0, .060, .080, .065, .045, .020, .0), .175, .085, k=.018, prof=LONG, gr=.15, ng=2, tilt=-.32)
    S([(P, -.37, 1.24), (.12, -.45, 1.34), (-.10, -.45, 1.36), (-.36, -.40, 1.27), (-.50, -.33, 1.24)], (.0, .055, .075, .065, .03), .14, .080, k=.02, prof=TIP, gr=0)      # fills the slit under the roll
    # front roll: lifts off the forehead, wraps his right corner, ends in one pointed tip above the temple
    S([(P - .01, -.43, 1.15), (.15, -.48, 1.22), (-.05, -.49, 1.26), (-.28, -.48, 1.23), (-.50, -.40, 1.17), (-.62, -.22, 1.15), (-.66, -.03, 1.17), (-.65, .16, 1.21)], (.0, .055, .080, .080, .075, .065, .060, .050), .145, .080, k=.009, prof=[(0, .45), (.15, .95), (.45, 1), (.62, .82), (.80, .45), (1, .07)], gr=.20, ng=2, tilt=-.36)
    # his left of the part: a smooth fuller fan
    for a, W in (([(P + .03, -.43, 1.12), (.42, -.47, 1.18), (.55, -.40, 1.12), (.65, -.20, 1.04), (.67, .08, .97), (.62, .36, .88)], .125), ([(P + .02, -.32, 1.27), (.44, -.32, 1.30), (.58, -.16, 1.20), (.66, .08, 1.08), (.62, .34, .98), (.46, .56, .88)], .145), ([(P + .02, -.12, 1.34), (.42, -.08, 1.36), (.55, .10, 1.26), (.60, .30, 1.12), (.46, .52, .98), (.28, .62, .84)], .15), ([(P + .01, .10, 1.36), (.38, .18, 1.35), (.44, .34, 1.24), (.36, .50, 1.10), (.22, .60, .96), (.10, .64, .78)], .15)): S(a, (.0, .035, .045, .032, .012, -.01), W, .058, k=.016, prof=LONG, gr=.10, ng=2, tilt=.18)
    f.d = smin(f.d, smax(g.d - .050, 1.20 - g.Z - .4 * (g.Y + .3), .1), .05); f.d = smin(f.d, smax(g.d - .018, -poly2(y, z, V)[None] + .03, .04), .03); f.d = soft(f.d, 1); return f.mesh(3)      # raised floor: no pits between lock roots
# ------------------------------------------------------------------ GRANDMA
def grandma(res=.0125):
    hb = _hb(); lo, hi = (-1.06, -.96, .04), (1.06, 1.06, 1.76); g = hb.Field(lo, hi, res); f = hb.Field(lo, hi, res); w = 1 - .06 * (1 - ss(.12, .60, g.Z)); g.d = rbox(g.X / w, (g.Y - .11) / w, g.Z, (0, 0, .78), (.680, .615, .690), .50)
    y, z = np.meshgrid(g.ax[1], g.ax[2], indexing="ij"); V = [(-2, -1), (-2, 1.14), (-.42, 1.14), (-.42, .97), (-.34, .80), (-.21, .65), (-.05, .49), (.04, .34), (.10, .19), (2, .19), (2, -1)]
    f.d = smax(g.d + .01, -poly2(y, z, V)[None], .05); S = lambda *a, **k: strand(f, g, *a, **k); R = np.random.default_rng(8); P = .25
    # rows of overlapping scallops, bottom row first: each lock rises towards a raised crescent rim and hides the root of the row below
    D = np.zeros_like(f.d); B = np.abs(g.d) < .34; ang = np.arctan2(g.X[B] / .78, -(g.Y[B] - .09) / .70); zz = g.Z[B]; h = np.zeros(len(zz)); low = f.d
    rows = ((.27, 88, 30), (.50, 74, 32), (.74, 60, 33), (.98, 54, 34), (1.20, 54, 36))
    for k, (z0, lo_, st) in enumerate(rows):
        n = int((360 - 2 * lo_) / st) + 1; A = np.linspace(lo_, 360 - lo_, n); A = A if k % 2 else np.r_[A[0], (A[:-1] + A[1:]) / 2, A[-1]]
        for a in R.permutation(A):
            side = 1 if a < 180 else -1; a = math.radians(a + R.uniform(-4, 4)); zc = z0 + R.uniform(-.05, .05); w = .265 * R.uniform(.85, 1.15); L = .58; lift = R.uniform(.170, .250); ph = side * math.radians(R.uniform(5, 48)) * (1 if R.random() < .85 else -1)
            u = (np.mod(ang - a + math.pi, 2 * math.pi) - math.pi) * .78; v = zc - zz; m = (np.abs(u) < .5) & (np.abs(v) < .5); u, v = u[m], v[m]
            p = v * math.cos(ph) + u * math.sin(ph); q = u * math.cos(ph) - v * math.sin(ph); q = q + side * .15 * np.sin(np.clip(-p / L, 0, 1) * math.pi)      # flow axis p (tip at +w), S-bent
            rr = np.sqrt(q * q + np.maximum(p, 0) ** 2) / (w * (1 - .25 * ss(.0, L, -p))); e = (1 - rr) * w; c = ss(-.012, .060, e) * ss(-L, -L + .12, p)
            H = (.015 + (lift - .015) * ss(-.85 * L, .55 * w, p)) * (1 - .20 * ss(.20, .85, 1 - rr) * ss(-.9 * w, .1 * w, p)) * np.sqrt(np.clip(1 - np.clip((rr - .34) / .70, 0, 1) ** 2, 0, 1)) * (1 - .16 * np.abs(np.cos(math.pi * q / w)) ** 7 * ss(.95, .55, rr)); h[m] = h[m] * (1 - c) + H * c
    D[B] = h; cut = -poly2(y, z, V)[None] + .022 * np.sin(2 * math.pi * z / .17)[None]; f.d = smax((g.d - .035 - D) * .7, cut, .09)
    S([(P, -.42, 1.25), (P, -.15, 1.44), (P, .15, 1.44), (P, .55, 1.25)], (.0, .02, .02, .0), .14, .06, k=.05, gr=0)
    # crown: S-waved strands from the parting that end in the top row of flicked tips
    U = (.0, .080, .130, .065, .125, .080, .150); pf = [(0, .5), (.15, .9), (.5, 1), (.75, .95), (.90, .75), (1, .35)]
    for y0, zz, W in ((.50, 1.20, .175), (.29, 1.27, .175), (.08, 1.21, .175), (-.13, 1.25, .175)):
        S([(P, y0, 1.42), (.08, y0 - .09, 1.47), (-.16, y0 + .07, 1.46), (-.38, y0 - .08, 1.38), (-.58, y0 + .08, zz + .13), (-.68, y0 + .02, zz + .0), (-.72, y0 - .06, zz - .09)], U, W, .095, k=.014, prof=pf, gr=.17, ng=2, tilt=-.16)
        S([(P + .01, y0, 1.42), (P + .13, y0 - .05, 1.44), (P + .24, y0 + .03, 1.38), (P + .33, y0 - .03, 1.27), (.68, y0 + .06, zz + .02), (.72, y0 + .01, zz - .07), (.74, y0 - .07, zz - .15)], U, W * .95, .090, k=.014, prof=pf, gr=.17, ng=2, tilt=.16)
    # front waves framing the face
    S([(P - .01, -.36, 1.33), (.06, -.42, 1.43), (-.18, -.40, 1.38), (-.38, -.40, 1.28), (-.58, -.28, 1.10), (-.68, -.22, 1.03), (-.72, -.22, .96)], U, .180, .10, k=.014, prof=pf, gr=.20, ng=3, tilt=-.18)
    lob = lambda p, W, e=.150: S(p, (-.01, .075, .115, .080, e), W, .105, k=.016, prof=[(0, .45), (.25, .85), (.55, 1), (.80, 1.02), (.93, .80), (1, .42)], gr=.20, ng=2, tilt=-.14 if p[-1][0] < P else .14)      # hairline lobes: short S-waves from the parting, each ending in a round flick
    lob([(-.10, -.22, 1.46), (-.30, -.36, 1.36), (-.50, -.38, 1.20), (-.58, -.38, 1.03), (-.70, -.26, .93)], .165); lob([(.06, -.30, 1.44), (-.12, -.44, 1.36), (-.32, -.50, 1.24), (-.39, -.52, 1.08), (-.54, -.46, .99)], .160); lob([(.18, -.36, 1.38), (.02, -.50, 1.32), (-.14, -.55, 1.23), (-.18, -.57, 1.10), (-.32, -.55, 1.03)], .145); lob([(P - .01, -.42, 1.28), (.16, -.52, 1.27), (.06, -.57, 1.20), (.04, -.58, 1.12), (-.08, -.58, 1.07)], .115, .125)
    S([(-.40, -.46, 1.13), (-.54, -.42, 1.02), (-.63, -.32, .88), (-.68, -.22, .79), (-.71, -.18, .72)], (-.03, .03, .080, .105, .115), .130, .088, k=.02, gr=0)
    S([(P + .01, -.36, 1.33), (P + .14, -.40, 1.38), (P + .26, -.36, 1.30), (P + .36, -.26, 1.16), (.69, -.18, 1.02), (.74, -.20, .93)], (.0, .080, .09, .08, .120, .160), .165, .095, k=.014, prof=pf, gr=.20, ng=3, tilt=.16)
    lob([(P + .04, -.24, 1.42), (P + .18, -.38, 1.34), (P + .34, -.36, 1.20), (P + .36, -.36, 1.04), (P + .47, -.24, .93)], .160); lob([(P + .02, -.42, 1.28), (P + .12, -.52, 1.25), (P + .24, -.52, 1.14), (P + .24, -.52, 1.02), (P + .36, -.42, .92)], .135)
    f.d = smin(f.d, smax(g.d - .065, 1.16 - g.Z - .4 * (g.Y + .3), .1), .05); f.d = soft(f.d, 2); return f.mesh(4)
STYLES = {"GRANDPA": grandpa, "GRANDMA": grandma}
# ------------------------------------------------------------------ union, cache, build
KEEP = {"GRANDPA": .26, "GRANDMA": .26}     # share of the sculpt's triangles kept: flat strands need few, creases keep theirs
def decimate(V, F, keep):
    """collapse the dense sculpt to `keep` of its triangles (Blender's quadric decimation), triangles out"""
    import bpy
    me = bpy.data.meshes.new("dec"); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new("dec", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = keep; m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = o.evaluated_get(dg).to_mesh(); v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", v); e.calc_loop_triangles(); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t)
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me); return v.reshape(-1, 3), t.reshape(-1, 3)
def biggest(V, F):
    """keep the outer skin only (drops loose crumbs and inner pockets)"""
    p = np.arange(len(V))
    while True:
        q = p.copy(); m = p[F].min(1)
        for i in range(F.shape[1]): np.minimum.at(q, F[:, i], m)
        q = q[q]
        if (q == p).all(): break
        p = q
    keep = p == np.bincount(p).argmax(); F = F[keep[F[:, 0]]]; u, inv = np.unique(F, return_inverse=True); return V[u], inv.reshape(F.shape).astype(np.int32)
def mesh_data(cid):
    key = hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:10]; p = os.path.join(CACHE, f"{cid}_{key}.npz")
    if not os.path.exists(p):
        V, F = decimate(*biggest(*STYLES[cid]()), KEEP[cid])
        for q in os.listdir(CACHE):
            if q.startswith(cid + "_"): os.remove(os.path.join(CACHE, q))
        np.savez_compressed(p, V=V, F=F)
    z = np.load(p); return z["V"], z["F"]
COL = {"GRANDPA": ("#E6E3DE", "#A8A29C", .50, .10), "GRANDMA": ("#A6A8AB", "#55575C", .38, .25)}
def material(cid):
    import bpy
    n = "hair_grey_" + cid; m = bpy.data.materials.get(n)
    if m: return m
    col, dark, rough, coat = COL[cid]; lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)) + (1,)
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .28; b.inputs["Specular IOR Level"].default_value = .4
    a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = .10; a.samples = 6; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .25; e[0].color = lin(dark); e[1].position = .80; e[1].color = lin(col); L.new(a.outputs["AO"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"]); return m
def build(cid, head_dims, parent, mat=None):
    """sculpted hair for cid, scaled to head_dims, parented to `parent` (origin at the chin line). Returns the mesh object."""
    import bpy
    V, F = mesh_data(cid); V = V * np.array([a / b for a, b in zip(head_dims, REF)], np.float32)
    me = bpy.data.meshes.new("hair_" + cid); me.from_pydata(V.tolist(), [], F.tolist()); me.validate(); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(mat or material(cid))
    o = bpy.data.objects.new("hair_" + cid, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
