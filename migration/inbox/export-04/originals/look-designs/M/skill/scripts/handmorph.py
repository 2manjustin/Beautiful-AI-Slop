"""handmorph.py - in-between hand shapes, so a hand opens and closes over several frames instead of popping between stickers.
ensure(fig, side, a, b) adds kinds "a>b:0..N" to fig.hands[side]; fig.set_hand(side, name) then shows one.  Same SDF as sculpt.hand."""
import os, math, hashlib
import numpy as np
import sculpt as SC
from figure_b import mesh
N = 8
def ctrl(kind, dp):
    kind = {"mitt": "flat", "claw": "pinch"}.get(kind, kind)
    th = .235; top = dp / 2 - th / 2
    if kind == "flat": return [(top - .01, .0), (top, -.18), (top - .01, -.36), (top - .08, -.47), (top - .17, -.50)], [(top - .16, .0), (top - .18, -.16), (top - .17, -.30)], .20
    if kind == "grip": return [(top - .02, .0), (top + .01, -.17), (top - .02, -.34), (top - .11, -.45), (top - .23, -.485), (top - .34, -.46)], [(top - .26, .0), (top - .31, -.08), (top - .35, -.15)], .18
    if kind == "open": return [(top - .02, .0), (top + .02, -.18), (top + .02, -.36), (top - .03, -.50), (top - .10, -.58)], [(top - .26, .0), (top - .37, -.13), (top - .40, -.30)], .19      # talking hand: relaxed open C
    return [(top - .02, .0), (top, -.15), (top - .04, -.30), (top - .13, -.37), (top - .21, -.36)], [(top - .26, .0), (top - .28, -.12), (top - .25, -.21)], .16
def shape(a, b, u, w, dp):
    A, B = ctrl(a, dp), ctrl(b, dp); P = SC.spline(A[0], 22) * (1 - u) + SC.spline(B[0], 22) * u; T = SC.spline(A[1], 9) * (1 - u) + SC.spline(B[1], 9) * u; tt = A[2] * (1 - u) + B[2] * u; th = .235
    f = SC.Field((-w / 2 - .06, -.86, -1.0), (w / 2 + .06, dp / 2 + .12, .10), .013); y, z = np.meshgrid(f.ax[1], f.ax[2], indexing="ij"); d = np.full(y.shape, 9.0); e = d.copy()
    for p, q in zip(P, P[1:]): d = np.minimum(d, SC.seg2(y, z, p, q)[0])
    for p, q in zip(T, T[1:]): e = np.minimum(e, SC.seg2(y, z, p, q)[0])
    d = SC.smin(d - th / 2, e - tt / 2, .07); d = SC.smin(d, np.maximum(np.maximum(np.abs(y) - dp / 2 * .92, -.10 - z), z - .06), .10); r = .085; q0 = d[None] + r; q1 = np.abs(f.X) - (w / 2 - r) + .03 * np.clip(-f.Z - .35, 0, 1)
    f.d = np.sqrt(np.maximum(q0, 0) ** 2 + np.maximum(q1, 0) ** 2) + np.minimum(np.maximum(q0, q1), 0) - r; return f.mesh(2)
def _get(a, b, i, w, dp):
    h = hashlib.md5((open(os.path.abspath(__file__)).read() + repr((a, b, i, w, dp))).encode()).hexdigest()[:12]; p = os.path.join(SC.CACHE, f"morph_{a}_{b}_{i}_{h}.npz")
    if not os.path.exists(p): V, F = shape(a, b, i / N, w, dp); np.savez_compressed(p, V=V, F=F)
    z = np.load(p); return z["V"], z["F"]
def ensure(fig, side, a, b):
    if f"{a}>{b}:0" in fig.hands[side]: return
    n = fig.name; wb = fig.S["aw"][0]; ad = fig.S["ad"]; w = round(wb * (.80 if n != "GIRL" else .66), 3); dp = round(ad * .56, 3)
    for i in range(N + 1):
        V, F = _get(a, b, i, w, dp); V = V * np.array([-1, -1, 1]) * np.array([1, .88, {"GRANDPA": .98, "TEEN": .95}.get(n, .78)]) - np.array([0, (ad * .8 - dp) / 2 * .8, 0])
        o = mesh(f"{n}_{a}2{b}{i}{side}", V, F.tolist(), fig.skin, fig.props["hand" + side]); o.hide_render = o.hide_viewport = True; fig.hands[side][f"{a}>{b}:{i}"] = o
