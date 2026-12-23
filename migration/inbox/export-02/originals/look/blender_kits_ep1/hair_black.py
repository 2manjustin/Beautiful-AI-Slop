"""hair.py - sculpted black hair for TEEN (Leo), MOM and GIRL (Mei).  One signed-distance field per hairstyle -> surface nets -> cached mesh.
    import hair; obj = hair.build("TEEN", (hw, hh, hd), parent)      # parent = empty at the chin (z=0), centre of the head, face at -Y
head_dims = full head width, height, depth in the parent's units.  Shapes are drawn on a canonical head (A x B half sizes, H tall) and scaled
to head_dims.  build() returns the hair object; Mei's ties and tails and Mom's bun are its children (bun_x slides the bun sideways).  `python hair.py` rebuilds the cache (no bpy)."""
import os, math, hashlib, inspect
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, "cache")
A, B, H, RC = .566, .50, 1.0856, .19          # canonical head: half width, half depth, height, corner radius
RES = .0115
pi = math.pi

# ------------------------------------------------------------------ field tools
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def sst(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def spline(P, n):
    P = np.asarray(P, float); m = len(P) - 1; out = []
    for i in range(n):
        f = min(i / (n - 1) * m, m - 1e-6); k = int(f); u = f - k; a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(m, k + 2)]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)
def poly2(px, py, V):       # signed distance to a polygon, negative inside
    d = np.full(px.shape, 1e9); ins = np.zeros(px.shape, bool); n = len(V)
    for i in range(n):
        (ax, ay), (bx, by) = V[i], V[(i + 1) % n]; dx, dy = bx - ax, by - ay; t = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(px - ax - t * dx, py - ay - t * dy)); c = (ay > py) != (by > py)
        with np.errstate(divide="ignore", invalid="ignore"): ins ^= c & (px < dx * (py - ay) / (dy + 1e-30) + ax)
    return np.where(ins, -d, d)
def around(x, y):
    """arc length round the head outline from the middle of the face (x>0 side positive).  side centre = .984, back centre = 1.968"""
    fx, fy = A - RC, B - RC; ax = np.abs(x); q1, q2 = ax - fx, np.abs(y) - fy; arc = RC * pi / 2
    side = fx + arc + (y + fy); front = ax; back = fx + arc + 2 * fy + arc + (fx - ax); th = np.arctan2(np.maximum(q1, 0), np.maximum(q2, 1e-9))
    corner = np.where(y < 0, fx + RC * th, fx + arc + 2 * fy + RC * (pi / 2 - th))
    s = np.where((q1 > 0) & (q2 > 0), corner, np.where(q1 > q2, side, np.where(y < 0, front, back))); return s * np.where(x < 0, -1, 1)
class Field:
    def __init__(s, lo, hi, res=RES):
        s.res = res; s.ax = [np.arange(a, b + res, res) for a, b in zip(lo, hi)]; s.X, s.Y, s.Z = np.meshgrid(*s.ax, indexing="ij"); s.d = np.full(s.X.shape, 9.0)
    def add(s, d, k=.05): s.d = smin(s.d, d, k)
    def rbox(s, c, h, r, X=None):
        q = [np.abs(a - o) - (e - r) for a, o, e in zip((s.X if X is None else X, s.Y, s.Z), c, h)]
        return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    def ell(s, c, r, rot=0.0, k=None):
        """add an ellipsoid (rot = radians about Y in the front view); only touches its own box"""
        m = max(r) + .12; I = s.box(np.array(c) - m, np.array(c) + m); x, y, z = s.X[I] - c[0], s.Y[I] - c[1], s.Z[I] - c[2]; co, si = math.cos(rot), math.sin(rot); x, z = x * co + z * si, -x * si + z * co
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-9; k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-9
        s.d[I] = smin(s.d[I], k0 * (k0 - 1) / k1, k or .04)
    def box(s, lo, hi): return tuple(slice(max(0, np.searchsorted(a, l) - 1), np.searchsorted(a, u) + 1) for a, l, u in zip(s.ax, lo, hi))
    def sample(s, P):
        q = [np.clip((P[:, i] - s.ax[i][0]) / s.res, 0, len(s.ax[i]) - 1.001) for i in range(3)]; i0 = [a.astype(int) for a in q]; f = [a - b for a, b in zip(q, i0)]; r = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): r = r + s.d[i0[0] + a, i0[1] + b, i0[2] + c] * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if c else 1 - f[2])
        return r
    def grad(s, P, e=.02):
        g = np.stack([s.sample(P + np.eye(3)[i] * e) - s.sample(P - np.eye(3)[i] * e) for i in range(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
    def snap(s, P, off=0.0):
        """pull points onto the current surface"""
        P = np.array(P, float)
        for _ in range(14): P = P - np.clip(s.sample(P) - off, -.15, .15)[:, None] * s.grad(P) * .8
        return P
    def _near(s, P, m, band=None):
        I = s.box(P.min(0) - m, P.max(0) + m); D = s.d[I]; M = (np.abs(D) < band) if band else (D < 9e9); Q = np.stack([s.X[I][M], s.Y[I][M], s.Z[I][M]], 1); n = len(P); best = np.full(len(Q), 1e9); idx = np.zeros(len(Q), int)
        for i in range(n): e = ((Q - P[i]) ** 2).sum(1); b = e < best; best[b] = e[b]; idx[b] = i
        k = best < (m * 1.05) ** 2; J = np.argwhere(M)[k] + np.array([a.start for a in I]); return tuple(J.T), Q[k], idx[k]
    def _frame(s, P, N, Q, idx):
        n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = N - T * (N * T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; S = np.cross(T, N)
        al = ((Q - P[idx]) * T[idx]).sum(1); step = np.linalg.norm(P[1:] - P[:-1], axis=1).mean(); ft = np.clip(idx + al / step, 0, n - 1); i0 = np.minimum(ft.astype(int), n - 2); f = (ft - i0)[:, None]; L = lambda M: M[i0] * (1 - f) + M[i0 + 1] * f
        R = Q - L(P); return ft / (n - 1), (R * L(S)).sum(1), (R * L(N)).sum(1), (R * L(T)).sum(1)
    def crease(s, pts, depth=.02, w=.02, lift=0.0, W=.12, side=1, fade=(.15, .25), n=44):
        """a soft groove drawn on the surface through pts.  lift raises the hair on one side of it, so locks read as overlapping"""
        P = s.snap(spline(pts, n)); N = s.grad(P); J, Q, idx = s._near(P, max(3 * w, 2.4 * W if lift else 0), .14); t, u, v, al = s._frame(P, N, Q, idx); u = u * side
        tp = sst(0, max(fade[0], 1e-3), t) * (1 - sst(1 - max(fade[1], 1e-3), 1, t)) * np.exp(-(al / .05) ** 2); D = depth * np.exp(-(u / w) ** 2)
        if lift: D = D - lift * sst(-w * .3, w * 1.6, u) * np.exp(-(np.maximum(u, 0) / W) ** 2)
        s.d[J] += D * tp
    def lock(s, pts, w, h, k=.03, prof=None, n=44, snap=None, sink=0.0, twist=0.0):
        """a swept lock: elliptical section w (half width on the surface) x h (half height); prof = [(t, scale)..] tapers it to a tip"""
        P = spline(pts, n)
        if snap is not None: P = s.snap(P, snap)
        N = s.grad(P) if snap is not None else np.tile(np.array([0, -1.0, 0]), (n, 1))
        if twist is not None and not isinstance(twist, float): N = np.tile(np.array(twist, float), (n, 1))
        J, Q, idx = s._near(P, w + .10); t, u, v, al = s._frame(P, N, Q, idx); pf = prof or [(0, .5), (.25, 1), (.6, .9), (1, .12)]; p = np.interp(t, [a for a, _ in pf], [b for _, b in pf]); ww = w * p; hh = h * np.maximum(p, .25) ** .6
        a = np.sqrt(u * u / ww ** 2 + v * v / hh ** 2 + al * al / np.minimum(ww, hh) ** 2) + 1e-9; b = np.sqrt((u / ww ** 2) ** 2 + (v / hh ** 2) ** 2 + (al / np.minimum(ww, hh) ** 2) ** 2) + 1e-9
        s.d[J] = smin(s.d[J], a * (a - 1) / b, k)
    def hairline(s, V, k=.045):
        """V = [(around, z)..] left to right: everything under this line is skin"""
        Sg = around(s.X[:, :, 0], s.Y[:, :, 0])[:, :, None] + 0 * s.Z; V = [(-3, -1), (-3, V[0][1])] + list(V) + [(3, V[-1][1]), (3, -1)]; s.d = smax(s.d, -poly2(Sg, s.Z, V), k)
    def mesh(s, smooth=2): return nets(s.d, [a[0] for a in s.ax], s.res, smooth)
def nets(d, org, res, smooth=2):
    """naive surface nets -> verts, quads (outward)."""
    d = np.pad(d, 1, constant_values=1.0); ins = d < 0; nx, ny, nz = d.shape; c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda o, M: M[o[0]:nx - 1 + o[0], o[1]:ny - 1 + o[1], o[2]:nz - 1 + o[2]]
    cnt = sum(sl(o, ins).astype(np.int8) for o in c); act = (cnt > 0) & (cnt < 8); C = np.argwhere(act); acc = np.zeros((len(C), 3)); num = np.zeros(len(C))
    for a in c:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; da = d[tuple((C + a).T)]; db = d[tuple((C + b).T)]; m = (da < 0) != (db < 0); t = da[m] / (da[m] - db[m]); p = np.tile(np.array(a, float), (m.sum(), 1)); p[:, ax] = t; acc[m] += p; num[m] += 1
    V = C + acc / num[:, None]; idx = np.full(act.shape, -1); idx[tuple(C.T)] = np.arange(len(C)); F = []; E0 = np.argwhere(ins); E0 = E0[(E0 < np.array(d.shape) - 2).all(1) & (E0 > 0).all(1)]
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; e = np.zeros(3, int); e[ax] = 1; du = np.eye(3, dtype=int)[u]; dv = np.eye(3, dtype=int)[v]
        for sg in (1, -1):
            N = E0 + e * sg; m = ~ins[tuple(N.T)]; Bq = np.where(sg > 0, E0[m], N[m]); q = np.stack([idx[tuple((Bq - o).T)] for o in (du + dv, dv, 0 * du, du)], 1); F.append(q if sg > 0 else q[:, ::-1])
    F = np.concatenate(F); F = F[(F >= 0).all(1)]
    for _ in range(smooth):
        s = np.zeros_like(V); n = np.zeros(len(V))
        for i in range(4): np.add.at(s, F[:, i], V[F[:, (i + 1) % 4]] + V[F[:, i - 1]]); np.add.at(n, F[:, i], 2)
        V = V * .5 + s / np.maximum(n, 1)[:, None] * .5
    return (V - 1) * res + np.array(org), F

# ------------------------------------------------------------------ hairstyles (chin z=0, face at -Y, x<0 = left of the picture)
def TEEN():
    f = Field((-.84, -.80, .08), (.84, .82, 1.62))
    f.d = f.rbox((0, .02, 1.00), (.590, .545, .29), .22)                                                  # scalp cap
    # back block, side panels (squared, stepped: corner by the ear at z .55, nape at z .22)
    f.add(f.rbox((0, .40, .735), (.612, .195, .495), .080), .035)
    for s in (-1, 1): f.add(f.rbox((s * .555, .085, .84), (.100, .260, .300), .045), .03)
    # front roll: one broad band across the forehead that wraps on to the sides; four uneven, overlapping swells, no row of equal lobes
    f.add(f.rbox((0, -.32, 1.035), (.632, .305, .185), .15), .05)
    for x, z, r, h, y, t in ((-.42, 1.035, .235, .205, -.475, -.10), (-.03, 1.075, .270, .225, -.515, .06), (.315, 1.045, .185, .200, -.510, .16), (.515, 1.015, .145, .175, -.455, .10)): f.ell((x, y - .012, z), (r, .165, h), t, .055)
    for s in (-1, 1):
        f.ell((s * .560, -.20, 1.050), (.125, .25, .185), 0, .055)
        f.ell((s * .575, .17, 1.04), (.130, .22, .165), 0, .05); f.ell((s * .50, .43, 1.04), (.17, .19, .19), 0, .09)     # lobes that overhang the side panel
    # top: three big domes in front of two flatter ones, sizes clearly different
    for x, y, z, rx, ry, rz in ((-.10, -.10, 1.215, .345, .28, .235), (-.42, -.06, 1.165, .185, .25, .200), (.335, -.07, 1.180, .255, .26, .205), (-.24, .24, 1.19, .28, .25, .215), (.20, .27, 1.185, .29, .24, .205), (-.45, .24, 1.09, .18, .23, .18), (.46, .24, 1.09, .18, .23, .18), (0, .46, 1.09, .30, .19, .19)): f.ell((x, y, z + .006), (rx, ry, rz), 0, .036)
    f.hairline([(-1.24, .25), (-1.215, .575), (-1.03, .592), (-.835, .575), (-.805, .872), (-.60, .885), (-.30, .872), (-.14, .835), (-.02, .812), (.12, .84), (.30, .872), (.60, .885), (.805, .872), (.835, .575), (1.03, .592), (1.215, .575), (1.24, .25)], .022)
    # strand cuts: short, uneven, from the lower edge up; a few long soft ones run over the roll
    for x, lean, a, dp, w in ((-.545, .02, .97, .012, .013), (-.445, -.015, .93, .009, .011), (-.345, .025, 1.00, .013, .014), (-.250, .01, .92, .008, .010), (-.165, -.02, .96, .010, .012), (-.055, .03, 1.02, .012, .014), (.045, .0, .925, .008, .010), (.130, .025, .98, .013, .013), (.235, -.01, .93, .009, .011), (.320, .02, .99, .012, .014), (.420, .0, .92, .008, .010), (.505, .02, .97, .011, .012)): f.crease([(x + lean, -.70, a), (x + lean * .3, -.71, (a + .81) / 2), (x, -.70, .81)], dp * 1.9, w * 1.15, fade=(.65, .02))
    for x0, x1, a in ((-.27, -.20, 1.20), (.155, .19, 1.20), (.40, .43, 1.13)): f.crease([(x0, -.45, a), ((x0 + x1) / 2, -.68, 1.06), (x1, -.70, .86)], .010, .022, fade=(.35, .25))
    for s in (-1, 1):
        for y, dp in ((.0, .007), (.15, .009)): f.crease([(s * .68, y, .90), (s * .68, y + .006, .72), (s * .68, y - .004, .54)], dp, .028, fade=(.7, .02))
    for x in (-.33, .02, .30): f.crease([(x, .66, .92), (x, .66, .55), (x, .66, .20)], .006, .035, fade=(.6, .02))
    return f.mesh(3)

def MOM():
    f = Field((-.90, -.80, -.02), (.92, 1.05, 1.68)); w = 1 - .16 * (1 - sst(.10, .75, f.Z))
    f.d = f.rbox((0, .03, .815), (.705, .630, .725), .54, f.X / w); P = .20
    f.ell((-.05, .60, .56), (.36, .26, .27), 0, .16)                                                      # hair gathered towards the bun
    f.crease([(P - .01, -.60, 1.12), (P, -.42, 1.38), (P + .01, -.10, 1.53), (P, .20, 1.52)], .030, .034, fade=(.35, .6))
    # the big sweep: a few broad overlapping steps from the parting, over the crown and down to the bun
    for p, lf in (([(P - .05, -.56, 1.17), (-.08, -.60, 1.07), (-.36, -.54, .93), (-.60, -.38, .81), (-.70, -.05, .70)], .026),
                  ([(P - .03, -.50, 1.28), (-.10, -.56, 1.22), (-.40, -.48, 1.05), (-.66, -.22, .88), (-.70, .15, .75), (-.55, .55, .64)], .042),
                  ([(P - .02, -.36, 1.41), (-.14, -.40, 1.38), (-.46, -.30, 1.20), (-.68, .0, 1.0), (-.66, .36, .83), (-.42, .64, .68)], .044),
                  ([(P - .02, -.16, 1.50), (-.20, -.14, 1.46), (-.52, .04, 1.25), (-.62, .30, 1.04), (-.42, .60, .84)], .038)): f.crease(p, .003, .034, lf, .16, -1, fade=(.26, .28))
    for p, lf in (([(P + .03, -.52, 1.20), (.36, -.56, 1.05), (.52, -.48, .88), (.64, -.28, .70), (.68, -.10, .54)], .030), ([(P + .05, -.38, 1.36), (.44, -.40, 1.19), (.64, -.22, .95), (.70, .04, .68)], .040), ([(P + .05, -.14, 1.49), (.48, -.10, 1.31), (.69, .12, 1.02), (.64, .42, .74)], .038)): f.crease(p, .003, .034, lf, .16, 1, fade=(.24, .28))
    for p, lf in (([(P - .04, -.53, 1.22), (-.08, -.58, 1.15), (-.38, -.51, 1.00), (-.63, -.30, .84), (-.70, .05, .72)], .020), ([(P - .03, -.43, 1.35), (-.10, -.49, 1.31), (-.42, -.40, 1.14), (-.66, -.12, .95), (-.69, .25, .79), (-.50, .60, .66)], .030)): f.crease(p, .002, .040, lf * .55, .13, -1, fade=(.22, .28))      # softer waves between the steps
    # back of the head: broad locks swept from the crown and the sides down into the bun
    for p, lf, sd in (([(-.42, .30, 1.42), (-.50, .56, 1.12), (-.42, .66, .84), (-.22, .66, .62)], .040, -1), ([(-.10, .38, 1.50), (-.20, .62, 1.24), (-.22, .68, .95), (-.14, .66, .70)], .036, -1), ([(.24, .40, 1.48), (.20, .63, 1.20), (.08, .68, .92), (-.02, .66, .70)], .036, 1),
                      ([(.50, .34, 1.34), (.46, .58, 1.05), (.28, .66, .82), (.08, .66, .64)], .040, 1), ([(.66, .20, .98), (.56, .52, .78), (.34, .64, .62), (.10, .66, .52)], .034, 1)): f.crease(p, .004, .032, lf, .15, sd, fade=(.30, .15))
    f.hairline([(-1.50, .04), (-1.40, .30), (-1.27, .55), (-1.18, .655), (-1.10, .60), (-1.02, .475), (-.96, .45), (-.90, .50), (-.82, .66), (-.76, .735), (-.55, .745), (-.38, .765), (-.22, .80), (-.175, .815), (-.045, .945), (-.05, .925), (-.135, .81), (-.10, .80), (.02, .86), (.13, .965), (.19, 1.06),
                (.27, .94), (.40, .80), (.52, .69), (.62, .60), (.76, .53), (.86, .42), (.95, .37), (1.03, .43), (1.12, .52), (1.27, .45), (1.40, .25), (1.50, .04)], .03)
    f.lock([(P - .01, -.40, 1.36), (.17, -.53, 1.17), (.08, -.60, 1.00), (-.10, -.62, .845)], .100, .026, .03, [(0, .35), (.35, 1), (.7, .75), (1, .14)], snap=-.012)
    return f.mesh(3)

def BUN():
    """low round bun, origin at its centre, coiled; the hair runs into it along -Y"""
    f = Field((-.60, -.66, -.52), (.60, .54, .56)); f.ell((0, 0, 0), (.415, .355, .375)); f.ell((0, -.30, .19), (.36, .27, .27), 0, .08); g = lambda r, a, y: (r * math.cos(a), y, r * .95 * math.sin(a))
    for i in range(5):
        a = i / 5 * 2 * pi; f.crease([g(.10, a - .9, .35), g(.27, a - .1, .28), g(.40, a + .65, .08), g(.42, a + 1.2, -.17)], .008, .034, .036, .19, 1, fade=(.25, .25))
    return f.mesh(3)

def GIRL():
    f = Field((-.86, -.78, .02), (.86, .78, 1.42)); w = 1 - .12 * (1 - sst(.10, .70, f.Z)); P = .19
    f.d = f.rbox((0, .02, .70), (.678, .600, .615), .42, f.X / w)
    f.crease([(P + .01, -.58, 1.08), (P, -.36, 1.27), (P - .03, .0, 1.31), (P - .06, .3, 1.25)], .032, .032, fade=(.35, .5))
    for p, lf in (([(P - .03, -.50, 1.20), (-.06, -.54, 1.12), (-.32, -.52, .97), (-.56, -.40, .80)], .032), ([(P - .04, -.34, 1.28), (-.14, -.38, 1.23), (-.46, -.30, 1.05), (-.65, -.10, .80), (-.67, .04, .55)], .032)): f.crease(p, .004, .022, lf * 1.35, .13, -1, fade=(.24, .28))
    for p, lf in (([(P + .03, -.42, 1.24), (.40, -.44, 1.10), (.58, -.34, .88), (.66, -.16, .60)], .030),): f.crease(p, .004, .022, lf * 1.3, .13, 1, fade=(.24, .28))
    # back of the head: a soft parting, then locks combed up and out to the two ties
    f.crease([(P - .06, .30, 1.25), (.04, .50, 1.18), (0, .62, .92), (0, .62, .55), (0, .60, .20)], .018, .034, fade=(.25, .3))
    for s in (-1, 1):
        for p, lf in (([(s * .06, .60, 1.00), (s * .28, .60, 1.04), (s * .50, .42, 1.08), (s * .60, .16, 1.08)], .030), ([(s * .05, .62, .70), (s * .30, .62, .80), (s * .56, .46, .93), (s * .66, .18, .98)], .034), ([(s * .06, .62, .40), (s * .34, .60, .52), (s * .60, .42, .72), (s * .67, .16, .86)], .032)): f.crease(p, .004, .030, lf, .14, s, fade=(.18, .22))
    f.hairline([(-1.30, .12), (-1.12, .22), (-1.0, .42), (-.90, .56), (-.83, .585), (-.77, .50), (-.72, .39), (-.66, .375), (-.62, .45), (-.585, .62), (-.52, .69), (-.40, .735), (-.24, .795), (-.185, .82), (-.075, .92), (-.08, .90), (-.145, .785), (-.115, .77), (.05, .84), (.15, .925), (.205, 1.03),
                (.27, .93), (.36, .86), (.40, .785), (.43, .775), (.45, .845), (.465, .845), (.52, .715), (.585, .62), (.62, .45), (.66, .375), (.72, .39), (.77, .50), (.83, .585), (.90, .56), (1.0, .42), (1.12, .22), (1.30, .12)], .03)
    f.lock([(P - .01, -.36, 1.27), (.16, -.50, 1.12), (.06, -.58, .96), (-.115, -.60, .81)], .110, .026, .03, [(0, .35), (.35, 1), (.7, .75), (1, .15)], snap=-.010)
    f.lock([(P + .02, -.36, 1.27), (.28, -.53, 1.05), (.36, -.57, .92), (.415, -.56, .80)], .085, .024, .03, [(0, .35), (.35, 1), (.7, .8), (1, .15)], snap=-.010)
    return f.mesh(3)

def TAIL():
    """pigtail in the picture plane: tie at the origin, tail goes to +X, arcs up and hooks down, ending in four curved flicks."""
    f = Field((-.10, -.34, -.54), (.90, .34, .50), .0095)
    f.ell((.07, 0, .05), (.13, .11, .11), 0, .04); Q = (0, -1.0, 0); pr = [(0, .42), (.3, 1), (.65, 1), (.86, .68), (1, .13)]
    for pts, w, y, h in (([(.02, .05), (.13, .23), (.32, .33), (.52, .33), (.68, .26)], .120, .0, .17), ([(.02, .04), (.17, .18), (.39, .22), (.61, .10), (.76, -.12)], .140, .03, .20),
                         ([(.02, .02), (.17, .12), (.37, .10), (.55, -.08), (.66, -.36)], .145, -.04, .20), ([(.02, .0), (.15, .06), (.31, .01), (.42, -.14), (.45, -.40)], .120, .02, .17)): f.lock([(x, y * min(1, x * 4), z) for x, z in pts], w, h, .018, pr, twist=Q)
    return f.mesh(2)

SHRINK = None      # optional (function(V, F, keep), keep): decimates the sculpt before it is cached
def sculpt(name):
    """(verts, quads) of one shape, cached on disk; the cache key covers this whole file's sculpting code"""
    src = "".join(inspect.getsource(o) for o in (Field, nets, globals()[name], around, poly2)) + repr((A, B, H, RC, RES, SHRINK and SHRINK[1])); h = hashlib.md5(src.encode()).hexdigest()[:10]; os.makedirs(CACHE, exist_ok=True); p = os.path.join(CACHE, f"{name}_{h}.npz")
    if os.path.exists(p): z = np.load(p); return z["V"], z["F"]
    V, F = globals()[name]()
    if SHRINK: V, F = SHRINK[0](V, F, SHRINK[1])
    for q in os.listdir(CACHE):
        if q.startswith(name + "_"): os.remove(os.path.join(CACHE, q))
    np.savez_compressed(p, V=V.astype(np.float32), F=F.astype(np.int32)); return V, F

# ------------------------------------------------------------------ blender
def material(name="hair_black", col=(.0200, .0238, .0255), rough=.48):
    import bpy
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .5
    b.inputs["Specular Tint"].default_value = (.82, .94, 1, 1); b.inputs["Coat Weight"].default_value = 0; return m
def _obj(name, key, mat, parent, scale=(1, 1, 1), flip=False):
    import bpy
    V, F = sculpt(key); V = V * np.array(scale)
    if flip: V = V * np.array([-1, 1, 1]); F = F[:, ::-1]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def _tie(name, parent, loc, d, k):
    import bpy
    from mathutils import Vector
    m = bpy.data.materials.get("hair_tie") or bpy.data.materials.new("hair_tie"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.72, .42, .055, 1); b.inputs["Roughness"].default_value = .5
    P = [(.07, -.045), (.125, -.045), (.150, -.028), (.158, 0), (.150, .028), (.125, .045), (.07, .045)]; n = 40; V = [(r * math.cos(a) * k, r * math.sin(a) * k, z * k) for r, z in P for a in [i / n * 2 * pi for i in range(n)]]; q = len(P)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) % q * n + (i + 1) % n, (j + 1) % q * n + i) for j in range(q) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler(); return o
TIE = dict(at=(.565, .02, 1.10), out=(.80, 0, .60))
BUN_AT = (-.10, .92, .39)
def build(cid, head_dims, parent, mat=None, name=None, bun_x=BUN_AT[0]):
    hw, hh, hd = head_dims; k = (hw / 2 / A, hd / 2 / B, hh / H); mat = mat or material(); name = name or cid + "_hair"; o = _obj(name, cid, mat, parent, k)
    if cid == "MOM": _obj(name + "_bun", "BUN", mat, o).location = (bun_x * k[0], BUN_AT[1] * k[1] + .10, BUN_AT[2] * k[2])
    if cid == "GIRL":
        from mathutils import Vector
        for s in (-1, 1):
            p = Vector((s * TIE["at"][0] * k[0], TIE["at"][1] * k[1], TIE["at"][2] * k[2])); d = Vector((s * TIE["out"][0], 0, TIE["out"][2])).normalized(); _tie(f"{name}_tie{s}", o, p + d * .035, d, .92)
            t = _obj(f"{name}_tail{s}", "TAIL", mat, o, (1, 1, 1), s < 0); t.location = p + d * .06
    return o
if __name__ == "__main__":
    import sys, time
    for n in sys.argv[1:] or ("TEEN", "MOM", "BUN", "GIRL", "TAIL"): t = time.time(); V, F = sculpt(n); print(n, len(V), len(F), V.min(0).round(2), V.max(0).round(2), "%.1fs" % (time.time() - t))
