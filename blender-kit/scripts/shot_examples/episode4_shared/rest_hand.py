"""rest_hand.py : one clean resting pose of a hand on the table, for every builder (made for c9_r2, Leo's right hand).
A hand breaks through the cuff when it is bent or twisted against the forearm. This turns the forearm and the hand towards each other until the band runs whole; the hand keeps resting on the table.

    import sys; sys.path.append("D:/AI slop for claude/render_work/swarm/look4/E4_v3/shared"); import rest_hand as RH
    a = RH.rest(A, f, "R", z)                    # A = act_kit, f = figure already posed with the hand resting, z = height of the table top
    a = RH.rest(A, f, "R", z, x_min=.81)         # the same, but the hand stays to the right of x = .81 (book, cup, bowl ...); x_max likewise
    RH.put(A, f, "R", a)                         # the same pose again in every frame of the hold (after the body has moved)
    RH.cuff_out(f, "R")                          # how far the hand reaches out of the cuff: below 0 = whole band. Usable at any frame

CUFF = half width, half depth, corner, height of the opening in the space of the elbow. Values are Leo's (TEEN); pass cuff=(...) for other figures.
f.elbows / f.arms / f.props / f.torso / f.set_hand / f.reach are the normal ones of the figure kit. The search takes about 1/2 to 1 minute; keep the result (json) if you build often."""
import math, numpy as np
from mathutils import Matrix, Vector as V
CUFF = (.340, .410, .07, -.70); rad = math.radians
def sample(A, f, s):
    """hand as it is now: wrist, turn, direction of the elbow (body space), kind"""
    A.upd(); h = f.props["hand" + s]; W = h.matrix_world.translation.copy(); sh = f.arms[s].matrix_world.translation; e = f.elbows[s].matrix_world.translation; d = (W - sh).normalized(); p = (e - sh) - d * (e - sh).dot(d); I = f.torso.matrix_world.to_3x3().normalized().inverted()
    return dict(W=W, Q=h.matrix_world.to_3x3().normalized().to_quaternion(), p=(I @ p).normalized() if p.length > .02 else V((0, .1, -1)), k=next(k for k, o in f.hands[s].items() if not o.hide_render))
def put(A, f, s, a):
    f.set_hand(s, a["k"]); f.reach(s, a["W"], f.torso.matrix_world.to_3x3() @ a["p"]); h = f.props["hand" + s]; h.rotation_euler = (h.parent.matrix_world.to_3x3().normalized().inverted() @ a["Q"].to_matrix()).to_euler(); A.upd()
def cuff_out(f, s, cuff=CUFF):
    hx, hy, r, z0 = cuff; m = np.array(f.elbows[s].matrix_world.inverted()); o = next(o for o in f.props["hand" + s].children_recursive if o.type == "MESH" and not o.hide_render); T = np.array(o.matrix_world); w = np.array([v.co for v in o.data.vertices]); e = np.array([x.vertices for x in o.data.edges]); w = np.vstack([w[e[:, 0]] + (w[e[:, 1]] - w[e[:, 0]]) * u for u in np.linspace(0, 1, 9)])
    p = w @ T[:3, :3].T + T[:3, 3]; p = p @ m[:3, :3].T + m[:3, 3]; p = p[p[:, 2] > z0]
    if not len(p): return -1.
    d = np.abs(p[:, :2]) - [hx - r, hy - r]; return float((np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0)) + np.minimum(d.max(1), 0) - r).max())
def rest(A, f, s, z, x_min=None, x_max=None, cuff=CUFF, block=None, goal=-.012, out=1):
    """searches the smallest change that gives a whole band. out = +1 when the elbow points to +x, -1 when it points to -x. block() may return a depth (contact with other things), 0 = free"""
    a0 = sample(A, f, s); e0 = f.elbows[s].matrix_world.translation.copy(); L = []
    def lay(tk, ya, pi):
        a = dict(a0, Q=(Matrix.Rotation(rad(ya), 3, "Z") @ Matrix.Rotation(rad(pi), 3, "X") @ a0["Q"].to_matrix()).to_quaternion(), p=(a0["p"] + V((-a0["p"].x * tk, 0, -.5 * tk))).normalized())
        for _ in range(3):
            put(A, f, s, a); h = np.array(A.hand_pts(f, s)); dx = max(0, x_min - h[:, 0].min()) if x_min is not None else min(0, x_max - h[:, 0].max()) if x_max is not None else 0
            a = dict(a, W=a["W"] + V((dx, 0, z + .002 - h[:, 2].min())))
        put(A, f, s, a); return a
    for tk in (0, -.3, -.6, .3):
        for ya in (0, 12, 24, -12, -24):
            for pi in (0, 8, 16, 24, 32): a = lay(tk, ya * out, pi); L.append((cuff_out(f, s, cuff), (f.elbows[s].matrix_world.translation - e0).length, block() if block else 0, tk, ya * out, pi, a))
    b = min(L, key=lambda q: 4 * max(q[0], goal) + .05 * q[1] + .0008 * abs(q[4]) + .0015 * abs(q[5]) + 5 * q[2]); put(A, f, s, b[6]); print("REST HAND", s, "cuff", round(b[0], 3), "elbow moved", round(b[1], 3), "contact", round(b[2], 3), "elbow/yaw/pitch", b[3:6]); return b[6]
