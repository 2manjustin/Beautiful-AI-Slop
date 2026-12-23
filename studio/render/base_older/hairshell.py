"""hairshell.py - hair as ONE continuous sculpted mass. A dense sphere of directions is pushed out to a rounded skull offset;
a drawn hairline (exact 2D signed distance on the unrolled head) sinks the surface under the skin outside the hair, so the
hairline is a clean curve and there can never be gaps. Locks only add shallow relief to that surface. Static mesh, parented to
the head, so it is animation safe. Results are cached in E/cache."""
import math, os, hashlib
import numpy as np
import bpy, bmesh
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.abspath(os.path.join(HERE, "..", "..", "cache")); os.makedirs(CACHE, exist_ok=True)
VER = 7


def _ico(n):
    f = os.path.join(CACHE, f"ico{n}.npz")
    if os.path.exists(f): z = np.load(f); return z["v"], z["f"]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1.0); v = np.array([q.co[:] for q in bm.verts], np.float32); t = np.array([[q.index for q in p.verts] for p in bm.faces], np.int32); bm.free()
    np.savez(f, v=v, f=t); return v, t


def ray_box(C, D, cen, half, r):
    """distance along D from inside point C to a rounded box"""
    t = np.zeros(len(D), np.float32); cen, half = np.array(cen, np.float32), np.array(half, np.float32) - r
    for _ in range(70):
        q = np.abs(C + D * t[:, None] - cen) - half; d = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r; t += -d * .98
        if np.abs(d).max() < 1e-4: break
    return t


def cr(P, n):
    P = np.array(P, np.float32); m = len(P) - 1; out = []
    for i in range(n):
        f = min(i / (n - 1) * m, m - 1e-5); k = int(f); u = f - k; a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(m, k + 2)]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out, np.float32)


def smax(a, b, k): h = np.clip(k - np.abs(a - b), 0, None) / k; return np.maximum(a, b) + h * h * k * .25


def shell(name, head, outer, line, locks, C=(0, .04, .62), edge=.075, sub=7, smooth=3, k=.022, lift=None, sink=.045):
    """head=(a, b, h, r) half width, half depth, height, corner radius (chin z=0). outer=(cen, half, r). line=[(q, z)..] hairline over
    the unrolled head (q=0 front centre, +-a corners, +-(a+2b) back corners, +-(2a+2b) back centre); one side given = mirrored.
    locks=[dict(p=pts, w, h, skew, tip, root, gr, st, cut, lift)]; cut=True lets the lock extend the hairline (points of a fringe)."""
    key = hashlib.md5(repr((VER, head, outer, line, locks, C, edge, sub, smooth, k, sink)).encode()).hexdigest()[:16]; fn = os.path.join(CACHE, key + ".npz")
    if os.path.exists(fn): z = np.load(fn); return z["v"], z["f"]
    D, F = _ico(sub); C = np.array(C, np.float32); a, b, h, r = head
    ri = ray_box(C, D, (0, 0, h / 2), (a, b, h / 2), r); ro = ray_box(C, D, *outer); S = C + D * ri[:, None]
    ang = np.arctan2(S[:, 0] / a, -S[:, 1] / b); aa = np.abs(ang); q = np.where(aa < math.pi / 4, a * np.tan(np.minimum(aa, .8)), np.where(aa < 3 * math.pi / 4, a + b + b * np.tan(np.clip(aa - math.pi / 2, -.8, .8)), 2 * a + 2 * b - a * np.tan(np.clip(math.pi - aa, -.8, .8)))) * np.sign(ang)
    if line[0][0] >= 0: line = [(-x, z) for x, z in line[::-1] if x > 0] + list(line)
    L = np.array(line, np.float32); L[0, 0] -= .3; L[-1, 0] += .3; Q = np.stack([q, S[:, 2]], 1); dm = np.full(len(Q), 9., np.float32)
    for p0, p1 in zip(L[:-1], L[1:]): e = p1 - p0; t = np.clip(((Q - p0) @ e) / max(1e-9, e @ e), 0, 1); dm = np.minimum(dm, np.linalg.norm(Q - p0 - t[:, None] * e, axis=1))
    m = dm * np.where(S[:, 2] > np.interp(q, L[:, 0], L[:, 1]), 1, -1)
    rel = np.zeros(len(D), np.float32)
    for l in locks:
        P = cr(l["p"], 30); d = P - C; d /= np.linalg.norm(d, axis=1)[:, None]; P = C + d * ray_box(C, d, (0, 0, h / 2), (a, b, h / 2), r)[:, None]
        w, H = l["w"], l["h"]; idx = np.where(np.min(np.linalg.norm(S[:, None, :] - P[None, ::5], axis=2), axis=1) < w * 1.3 + .20)[0]; X = S[idx]
        T = np.gradient(P, axis=0); seg = np.linalg.norm(T, axis=1); T /= seg[:, None] + 1e-9; dd = np.linalg.norm(X[:, None] - P[None], axis=2); j = dd.argmin(1); v = X - P[j]
        al = (v * T[j]).sum(1); lat = (v * np.cross(T[j], D[idx])).sum(1); t = np.clip((j + np.clip(al / (seg[j] + 1e-9), -.6, .6)) / 29, 0, 1); over = np.where(((j == 0) & (al < 0)) | ((j == 29) & (al > 0)), np.abs(al), 0)
        rt, tp = l.get("root", .7), l.get("tip", .35); W = w * np.where(t < .3, rt + (1 - rt) * np.sin(t / .3 * math.pi / 2), 1 - (1 - tp) * ((np.maximum(t, .3) - .3) / .7) ** 1.7); W = np.maximum(W, .004)
        s = np.sqrt(lat ** 2 + over ** 2) / W; sg = lat / W; pr = np.clip(1 - s ** 2, 0, None) ** .62 * (1 + l.get("skew", 0) * np.clip(sg, -1, 1)); hh = H * (W / w) ** .5
        lf = l.get("lift", 0) * (1 - np.clip((t - .35) / .35, 0, 1) ** 2 * (3 - 2 * np.clip((t - .35) / .35, 0, 1)) if l.get("fade") else 1)
        st = l.get("st", 0); g = l.get("gr", .007) * (.5 + .5 * np.cos(sg * math.pi * st)) * np.clip(1 - s ** 2, 0, 1) if st else 0
        val = hh * pr + (l.get("lift", 0) - g) * np.clip((1 - s) * 5, 0, 1); 
        if l.get("over"):    # overlap like shingles: later locks lie on top of earlier ones, one crisp raised edge each
            cov = np.clip((1 - s) / l.get("soft", .16), 0, 1); cov = cov * cov * (3 - 2 * cov); full = hh * (l.get("base", .12) + (1 - l.get("base", .12)) * pr) + lf - g; rel[idx] = rel[idx] * (1 - cov) + full * cov
        else: rel[idx] = smax(rel[idx], np.where(s < 1.0, val, 0), k)
        if l.get("cut"): m[idx] = np.maximum(m[idx], np.where(over > 0, W * (1 - s), W - np.abs(lat)))
    s = np.sin(np.clip((m + .03) / (edge + .03), 0, 1) * math.pi / 2); R = ri - sink + (ro + rel - ri + sink) * s
    # light smoothing of the radius over the mesh neighbours keeps creases soft
    E_ = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); cnt = np.bincount(E_[:, 0], minlength=len(D)).astype(np.float32)
    for _ in range(smooth): R = .4 * R + .6 * np.bincount(E_[:, 0], weights=R[E_[:, 1]], minlength=len(D)) / cnt
    V = (C + D * R[:, None]).astype(np.float32); near = (np.abs(m) < edge * 1.3)[:, None]
    for _ in range(10):      # relax positions along the hairline only, so the cut edge has no saw teeth
        A = np.stack([np.bincount(E_[:, 0], weights=V[E_[:, 1], c], minlength=len(D)) / cnt for c in range(3)], 1); V = np.where(near, .45 * V + .55 * A, V).astype(np.float32)
    keep = (s[F] > 0).any(1); F = F[keep]; u, inv = np.unique(F, return_inverse=True); V, F = V[u], inv.reshape(-1, 3).astype(np.int32)
    np.savez(fn, v=V, f=F); return V, F


def to_mesh(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); return me
