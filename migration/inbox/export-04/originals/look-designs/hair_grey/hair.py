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
# ------------------------------------------------------------------ GRANDPA
def grandpa(res=.012):
    out = []; ax = [np.arange(a, b, res) for a, b in ((-.80, .80), (-.62, .72), (.10, 1.36))]; X, Y, Z = np.meshgrid(*ax, indexing="ij")
    # side + back shell: combed back from the temple, stepped locks, then cut to the hairline (wing, square sideburn, ear arch, nape)
    d = rbox(X, Y, Z, (0, .045, .66), (.640, .560, .50), .24); yb = np.maximum(Y + .16, 0); side = ss(.44, .56, np.abs(X)) * (1 - ss(.36, .52, Y)); back = ss(.40, .54, Y)
    s = (Z + .60 * (Y + .35) + .55 * np.maximum(Y - .02, 0) ** 2 + .035 * np.sin(6 * Y + 1) + .02 * np.sin(11 * Z)) / .235 + .70; f = s - np.floor(s); saw = ss(0, .75, f) * (1 - ss(.84, 1.0, f)); up = ss(.52, .68, Z + .30 * yb)
    calm = np.where(X > 0, .55, .85); d -= side * up * .038 * calm * saw; d += side * up * .005 * calm * ridge(s * 2 + .35 + .25 * np.sin(5 * Y), .9) * ss(.1, .3, f) * ss(.98, .8, f)
    d += side * (1 - up) * .007 * ridge((Y + .16 * Z) / .10, .7) + back * .013 * ridge(X / .16 + .5 + .25 * np.sin(3 * Z), .6)
    y, z = np.meshgrid(ax[1], ax[2], indexing="ij")
    V = [(-2, -1), (-2, 1.055), (-.435, 1.055), (-.40, 1.02), (-.345, .97), (-.335, .86), (-.372, .775), (-.36, .74), (-.292, .645), (-.272, .475), (-.255, .455), (-.115, .455), (-.098, .475), (-.055, .585), (.01, .625), (.075, .605), (.115, .53), (.165, .235), (.19, .215), (2, .215), (2, -1)]
    d = smax(d, -poly2(y, z, V)[None], .028); V, F = nets(d, [a[0] for a in ax], res); out.append((V, F))
    # top: strands leave the part, rise over the crown to his right and run to the back; the front edge is the lifted roll with its pointed tip
    G = [[(.27, -.455, 1.055), (.15, -.535, 1.165), (-.02, -.570, 1.205), (-.22, -.580, 1.165), (-.42, -.565, 1.095), (-.585, -.485, 1.060), (-.672, -.36, 1.070), (-.712, -.22, 1.095), (-.722, -.05, 1.150)],
         [(.31, -.455, 1.10), (.19, -.515, 1.30), (-.01, -.545, 1.385), (-.25, -.545, 1.345), (-.47, -.480, 1.250), (-.64, -.31, 1.180), (-.700, -.06, 1.170), (-.690, .16, 1.120), (-.590, .38, 1.03)],
         [(.345, -.37, 1.17), (.22, -.39, 1.40), (.0, -.41, 1.475), (-.26, -.39, 1.440), (-.49, -.29, 1.350), (-.655, -.08, 1.260), (-.705, .18, 1.160), (-.665, .38, 1.04), (-.52, .50, .90)],
         [(.365, -.18, 1.24), (.22, -.19, 1.455), (-.02, -.19, 1.52), (-.28, -.15, 1.475), (-.50, -.03, 1.38), (-.65, .16, 1.24), (-.665, .39, 1.07), (-.59, .55, .88), (-.46, .56, .72)],
         [(.375, .02, 1.26), (.22, .04, 1.455), (-.02, .06, 1.51), (-.26, .12, 1.465), (-.45, .25, 1.36), (-.56, .42, 1.20), (-.545, .565, 1.00), (-.46, .63, .80), (-.38, .58, .60)],
         [(.375, .20, 1.25), (.23, .26, 1.40), (.0, .31, 1.45), (-.20, .39, 1.40), (-.34, .50, 1.27), (-.40, .595, 1.08), (-.38, .645, .87), (-.33, .63, .65), (-.28, .57, .50)],
         [(.37, .34, 1.20), (.24, .43, 1.30), (.06, .49, 1.33), (-.08, .56, 1.26), (-.18, .62, 1.12), (-.20, .655, .94), (-.19, .655, .75), (-.17, .625, .55), (-.15, .56, .42)]]
    def top(c, t):
        s = c * 11.5 + .20 * np.sin(5 * t + 9 * c); f = ss(.0, .10, t) * (1 - .55 * ss(.7, 1, t)); a = .55 + .45 * np.sin(c * 31 + 1) ** 2
        f = f * (1 - ss(.55, .8, t) * (1 - ss(.12, .26, c))); return -(.034 * a * ridge(s, .55) + .007 * ridge(s * 3 + .2, .8) * ss(.25, .6, t)) * f * ss(.015, .06, c) + .012 * ss(.95, 1.0, 1 - c * 6) * 0
    out.append(loft(G, 220, 200, top, (-.05, .06, .62), lambda c, t: .25 + 0 * c))
    # his left of the part: a smooth fan from one pointed tip at the hairline
    G = [[(.285, -.485, 1.080), (.42, -.500, 1.085), (.54, -.455, 1.050), (.635, -.34, .985), (.690, -.13, .925), (.695, .12, .895), (.665, .34, .885), (.58, .50, .90)],
         [(.29, -.480, 1.095), (.43, -.455, 1.185), (.56, -.375, 1.170), (.665, -.20, 1.085), (.705, .02, 1.015), (.690, .25, .975), (.60, .47, .95), (.47, .58, .93)],
         [(.305, -.445, 1.125), (.44, -.375, 1.280), (.565, -.25, 1.260), (.665, -.06, 1.175), (.685, .17, 1.095), (.62, .38, 1.04), (.50, .54, .99), (.34, .61, .94)],
         [(.325, -.36, 1.165), (.44, -.25, 1.330), (.555, -.10, 1.310), (.625, .09, 1.220), (.605, .30, 1.145), (.50, .46, 1.075), (.34, .57, .99), (.16, .62, .90)],
         [(.345, -.20, 1.21), (.43, -.08, 1.345), (.505, .06, 1.310), (.53, .24, 1.250), (.475, .41, 1.175), (.35, .54, 1.09), (.18, .625, .98), (.0, .655, .87)],
         [(.36, .0, 1.24), (.41, .11, 1.32), (.43, .22, 1.275), (.40, .35, 1.24), (.32, .47, 1.17), (.20, .57, 1.08), (.06, .635, .96), (-.08, .655, .84)]]
    def right(c, t):
        s = c * 6.5 + .12 * np.sin(4 * t); return -.06 * ss(.85, 1, t) - .020 * ridge(s, .6) * ss(.04, .35, t) * ss(.02, .08, c)
    out.append(loft(G, 150, 150, right, (.10, .06, .80), .20)); return out, .0085, 3
# ------------------------------------------------------------------ GRANDMA
def gm_base(X, Y, Z): return rbox(X, Y, Z, (0, .085, .74), (.725, .640, .66), .42)
def on_base(P, off=0.):
    """push points out from the core to the base cap surface + off; returns points, outward normals"""
    C = np.array((0, .085, .80)); D = P - C; D = D / np.linalg.norm(D, axis=-1, keepdims=True); t = np.zeros(D.shape[:-1])
    for _ in range(60): q = C + D * t[..., None]; t -= gm_base(q[..., 0], q[..., 1], q[..., 2]) * .95
    q = C + D * t[..., None]; e = 2e-3; n = np.stack([gm_base(*(q + e * np.eye(3)[i])[..., :].transpose(-1, *range(q.ndim - 1))) - gm_base(*(q - e * np.eye(3)[i]).transpose(-1, *range(q.ndim - 1))) for i in range(3)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    return q + n * (off if np.isscalar(off) else np.asarray(off)[..., None]), n
def cup(d, D, G, a, zt, w, L, lift, dip, tilt=0., bend=0., round_=0.):
    """one overlapping curl end, solid down to the cap: a lock flowing down the cap that lifts into a rounded U-shaped raised rim (tip at
    azimuth a deg / height zt). dip = depth of the scoop behind the rim, round_ = extra belly. d = field, D = cap distance, G = grids."""
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); lo, hi = .1, 1.6
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if gm_base(np.float64(m * sa), np.float64(.085 - m * ca), np.float64(zt)) < 0 else (lo, m)
    p = np.array((lo * sa, .085 - lo * ca, zt)); e = 2e-3; n = np.array([gm_base(*(p + e * v)) - gm_base(*(p - e * v)) for v in np.eye(3)]); n /= np.linalg.norm(n); T = np.array((0, 0, -1.)); T -= n * (T @ n); T /= np.linalg.norm(T); S = np.cross(n, T); c, q = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); T, S = T * c + S * q, S * c - T * q
    I = tuple(slice(max(0, int((v - L - .12 - g[0]) / (g[1] - g[0]))), int((v + L + .12 - g[0]) / (g[1] - g[0])) + 2) for v, g in zip(p, G)); X, Y, Z = np.meshgrid(*[g[i] for g, i in zip(G, I)], indexing="ij"); h = D[I]
    if h.size == 0: return
    C = np.array((0, .085, .72)); R = np.linalg.norm(p - C); Q = np.stack([X, Y, Z], -1) - C; Q = Q * (R / (np.linalg.norm(Q, axis=-1, keepdims=True) + 1e-9)) + C - p; v = Q @ T; u = Q @ S - bend * np.sin(np.clip(-v / L, 0, 1) * math.pi) * w
    W = w * (.80 + .20 * ss(-L, -.35 * L, v)); vc = -w * .72; rr = np.sqrt(u * u + (np.maximum(v - vc, 0) * (W / (w * .72))) ** 2); d2 = np.maximum(rr - W, -L - v); r_ = np.clip(rr / W, 0, 1); up = ss(-L, -.25 * w, v)
    H = lift * up ** 1.7 + (.022 + round_) * (1 - r_ ** 2) * ss(-L, -.5 * L, v) - (dip + round_) * (1 - r_ ** 2.2) * ss(-1.15 * w, -.45 * w, v) - .010 * ridge(u / w * 1.4 + .5, .7) * (1 - ss(-1.3 * w, -.7 * w, v)) * ss(-L, -.7 * L, v) - .014 * ridge(r_ * 1.9 + .12, .8) * ss(-1.0 * w, -.5 * w, v) * (r_ < .97)
    t = smax(h - H, d2 + .35 * np.maximum(H - h, -.02) - .012, .045); t = np.where((h > -.12) & (Q @ n > -.6 * R), t, 9.); d[I] = smin(d[I], t, .014)
def grandma(res=.0105):
    out = []; ax = [np.arange(a, b, res) for a, b in ((-.90, .90), (-.80, .85), (.06, 1.60))]; X, Y, Z = np.meshgrid(*ax, indexing="ij"); D = gm_base(X, Y, Z); d = D + .010
    y, z = np.meshgrid(ax[1], ax[2], indexing="ij"); V = [(-2, -1), (-2, 1.055), (-.44, 1.055), (-.40, .88), (-.26, .72), (-.10, .58), (.03, .42), (.11, .28), (.15, .18), (2, .18), (2, -1)]
    d = smax(d, -poly2(y, z, V)[None], .05); C0 = (-.02, .08, .64); R = np.random.default_rng(5)
    for k, (z0, n, w, lift, dip, lo, rnd) in enumerate(((1.13, 9, .175, .125, .075, 62, 0), (.98, 11, .165, .145, .085, 47, 0), (.82, 12, .155, .145, .085, 49, 0), (.66, 12, .150, .135, .075, 56, .01), (.50, 11, .145, .120, .055, 68, .02), (.34, 10, .135, .100, .035, 81, .03), (.21, 9, .115, .065, .02, 92, .03))):      # rows of overlapping curl ends
        for i in range(n):
            a = lo + (360 - 2 * lo) * ((i + (.5 if k % 2 else 0)) / (n - (0 if k % 2 else 1))); a += R.uniform(-4, 4); sd = 1 if a < 180 else -1; j = R.uniform(.82, 1.2)
            cup(d, D, ax, a, z0 + R.uniform(-.045, .045), w * j, .42 * j, lift * R.uniform(.85, 1.15), dip, sd * R.uniform(-30, 8), R.uniform(-.5, .5), rnd)
    out.append(nets(d, [a[0] for a in ax], res))
    # crown, her right of the part: strands sweep over and fall in soft S waves
    G = [[(.21, -.455, 1.055), (.13, -.550, 1.165), (.0, -.595, 1.205), (-.105, -.610, 1.105), (-.23, -.605, .965), (-.40, -.580, .865), (-.56, -.490, .815), (-.68, -.35, .815)],
         [(.245, -.455, 1.12), (.14, -.54, 1.33), (-.04, -.59, 1.385), (-.23, -.61, 1.28), (-.40, -.585, 1.125), (-.565, -.50, 1.01), (-.695, -.36, .935), (-.77, -.18, .91)],
         [(.27, -.36, 1.25), (.14, -.42, 1.475), (-.07, -.46, 1.54), (-.29, -.46, 1.455), (-.48, -.42, 1.31), (-.65, -.30, 1.165), (-.745, -.14, 1.055), (-.785, .05, .99)],
         [(.285, -.16, 1.36), (.14, -.20, 1.555), (-.08, -.22, 1.61), (-.32, -.20, 1.535), (-.53, -.13, 1.385), (-.69, .0, 1.205), (-.77, .14, 1.065), (-.775, .30, .955)],
         [(.285, .06, 1.40), (.14, .06, 1.57), (-.08, .06, 1.61), (-.32, .10, 1.525), (-.53, .18, 1.365), (-.67, .30, 1.185), (-.715, .43, 1.02), (-.68, .55, .90)],
         [(.275, .28, 1.36), (.15, .32, 1.49), (-.05, .36, 1.51), (-.25, .42, 1.415), (-.42, .50, 1.265), (-.52, .60, 1.085), (-.52, .67, .92), (-.48, .71, .78)],
         [(.26, .46, 1.22), (.15, .53, 1.31), (.0, .58, 1.31), (-.14, .64, 1.205), (-.24, .69, 1.06), (-.28, .725, .90), (-.28, .735, .75), (-.27, .73, .60)]]
    def crown(c, t): s = c * 9.5 + .35 * np.sin(6.5 * t + 1) * ss(.1, .4, t); return (-.024 * ridge(s, .6) - .006 * ridge(s * 2.6, .8) + .020 * np.sin(12 * t + 6 * c) * ss(.25, .6, t)) * ss(0, .12, t) * ss(.01, .06, c)
    out.append(loft(G, 190, 190, crown, C0, .22))
    G = [[(.20, -.460, 1.055), (.29, -.550, 1.150), (.40, -.585, 1.125), (.49, -.570, 1.000), (.565, -.505, .880), (.645, -.400, .800), (.73, -.25, .77)],
         [(.235, -.455, 1.12), (.34, -.525, 1.285), (.47, -.535, 1.245), (.585, -.480, 1.110), (.675, -.37, .990), (.745, -.22, .910), (.785, -.05, .87)],
         [(.265, -.34, 1.26), (.37, -.36, 1.420), (.51, -.34, 1.385), (.635, -.26, 1.240), (.725, -.13, 1.110), (.775, .03, 1.015), (.785, .20, .95)],
         [(.285, -.12, 1.36), (.38, -.11, 1.485), (.51, -.07, 1.440), (.63, .02, 1.300), (.715, .15, 1.150), (.745, .30, 1.030), (.72, .45, .93)],
         [(.285, .12, 1.38), (.37, .16, 1.460), (.47, .23, 1.400), (.565, .33, 1.255), (.61, .45, 1.100), (.60, .56, .960), (.55, .66, .84)],
         [(.27, .36, 1.31), (.33, .43, 1.350), (.39, .51, 1.260), (.42, .60, 1.110), (.41, .67, .960), (.38, .71, .800), (.35, .73, .64)],
         [(.25, .47, 1.21), (.27, .55, 1.23), (.26, .63, 1.130), (.23, .69, .990), (.20, .725, .840), (.17, .735, .690), (.15, .73, .54)]]
    out.append(loft(G, 170, 160, lambda c, t: crown(c * .85 + .06, t), (.05, .08, .64), .22))
    return out, .0095, 3
STYLES = {"GRANDPA": grandpa, "GRANDMA": grandma}
# ------------------------------------------------------------------ union, cache, build
def _union(parts, voxel, smooth):
    import bpy
    V, F, k = [], [], 0
    for v, f in parts: V.append(v); F.append(f + k); k += len(v)
    V, F = np.concatenate(V), np.concatenate(F); me = bpy.data.meshes.new("hair_src"); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); o = bpy.data.objects.new("hair_src", me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = smooth
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", v); v = v.reshape(-1, 3); e.calc_loop_triangles()
    n = len(e.polygons); st = np.empty(n, np.int32); tot = np.empty(n, np.int32); lv = np.empty(len(e.loops), np.int32); e.polygons.foreach_get("loop_start", st); e.polygons.foreach_get("loop_total", tot); e.loops.foreach_get("vertex_index", lv); f = np.stack([lv[st + np.minimum(i, tot - 1)] for i in range(4)], 1)
    bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
    # keep the outer skin only: drop closed inner pockets (small components)
    p = np.arange(len(v))
    while True:
        q = p.copy(); m = p[f].min(1)
        for i in range(4): np.minimum.at(q, f[:, i], m)
        q = q[q]
        if (q == p).all(): break
        p = q
    c = np.bincount(p); keep = p == c.argmax(); f = f[keep[f[:, 0]]]; u, inv = np.unique(f, return_inverse=True); return v[u], inv.reshape(-1, 4).astype(np.int32)
def mesh_data(cid):
    key = hashlib.md5(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:10]; p = os.path.join(CACHE, f"{cid}_{key}.npz")
    if not os.path.exists(p):
        V, F = _union(*STYLES[cid]())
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
