"""acting.py: turns the key poses of a shot into acted movement. On when the episode's plan.py says `LIFE = True`; older episodes keep their movement.
The poses of shots.py stay the plan of the shot. Between them this adds what an animator adds: movement flows through a pose instead of stopping in it, a small wind-up before a fast move,
a settle after it (body first, head a little later), breathing and weight shifts in every hold, a nod on every spoken word, a start when the mood changes, blinking.
The figures stay rigid plastic: nothing is stretched."""
import math, random, zlib
import numpy as np
from mathutils import Euler, Quaternion
ROOT, HIPS, TORSO, HEAD = 0, 1, 2, 3      # order of act_kit.handles; 4 and 5 are the legs, then arms, elbows, hands
FAST, WIND, SETTLE_K, SETTLE_W = .36, .14, 8.5, 16.
SHOCK = ("terrified", "shock", "uhoh", "disbelief", "unhinged", "joy")
SHUT = ("laugh", "closed", "squint", "dead", "satisfied", "serene")      # eyes are shut or nearly shut already
rad = math.radians


def _arr(st):
    a = np.array([[*l, *q] for l, q in st["T"]], float); return a


class Actor:
    def __init__(s, f, keys, faces):
        K = {}
        for t, st in sorted(keys, key=lambda k: k[0]): K[t] = st      # the last pose given for a moment counts
        s.T = list(K); s.S = [K[t] for t in s.T]; P = [_arr(x) for x in s.S]
        for a, b in zip(P, P[1:]): b[:, 3:] *= np.where((a[:, 3:] * b[:, 3:]).sum(1) < 0, -1, 1)[:, None]
        s.P = P; n = len(P); s.D = [b - a for a, b in zip(P, P[1:])]; s.d = [max(1e-3, b - a) for a, b in zip(s.T, s.T[1:])]
        size = [np.abs(d).max() for d in s.D]; g = P[0].shape[0]; w = np.full((g, 1), .75); w[ROOT] = .45; w[HIPS] = .45; w[TORSO] = 1.; w[HEAD] = 1.15; w[4:6] = 0; s.w = w
        s.V = [np.zeros_like(P[0]) for _ in P]; s.settle = [None] * n; s.wind = [None] * n
        for i in range(n):
            into = i > 0; out = i < n - 1; a = size[i - 1] if into else 0; b = size[i] if out else 0
            rests = not out or b < .30 * a or s.d[i] > 2.5 * s.d[i - 1] if into else False
            if into and a > .03 and s.d[i - 1] <= FAST and rests: s.settle[i] = s.D[i - 1] * min(.9 / s.d[i - 1], 3.6) * w
            elif into and out and a > 1e-3 and b > 1e-3:      # flow through the pose; a turning point still stops by itself
                m = (s.P[i + 1] - s.P[i - 1]) / (s.d[i] + s.d[i - 1]); top = 1.5 * np.minimum(np.abs(s.D[i - 1]) / s.d[i - 1], np.abs(s.D[i]) / s.d[i]); same = np.sign(s.D[i - 1]) == np.sign(s.D[i]); s.V[i] = np.where(same, np.clip(m, -top, top), 0)
            if out and b > .10 and s.d[i] <= .30 and (not into or (a < .25 * b and s.d[i - 1] >= .18)) and s.T[i] > .10: s.wind[i] = -s.D[i] * .10 * w
        r = random.Random(zlib.crc32(f"{f.name}{n}{s.T[-1]:.2f}".encode())); s.ph = [r.uniform(0, 6.28) for _ in range(6)]; s.r = r
        F = sorted(faces, key=lambda k: k[0]); s.mood = [(b[0], any(x in b[1] for x in SHOCK)) for a, b in zip(F, F[1:]) if a[1] != b[1] and b[0] > .06]
        s.words = []; open_ = False
        for t, m, v, *_ in F:
            if v and not open_: s.words.append([t, t])
            if v: s.words[-1][1] = t
            open_ = bool(v)
        s.blinks = [t for t, _ in s.mood]; t = r.uniform(.45, 1.3)
        while t < 12:
            if all(abs(t - q) > .30 for q in s.blinks): s.blinks.append(t)
            t += r.uniform(1.5, 2.7)

    def pose(s, t):
        """every joint at second t, as rows of place + turn"""
        T, P = s.T, s.P
        if len(P) == 1 or t <= T[0]: q = P[0].copy(); i = 0; last = len(P) == 1
        elif t >= T[-1]: q = P[-1].copy(); i = len(P) - 1; last = True
        else:
            i = next(k for k in range(len(T) - 1, -1, -1) if T[k] <= t); d = s.d[i]; u = (t - T[i]) / d; v0 = s.V[i]; v1 = s.settle[i + 1] if s.settle[i + 1] is not None else s.V[i + 1]; last = False
            q = P[i] * (2 * u ** 3 - 3 * u * u + 1) + v0 * d * (u ** 3 - 2 * u * u + u) + P[i + 1] * (3 * u * u - 2 * u ** 3) + v1 * d * (u ** 3 - u * u)
        x = t - T[i]
        if s.settle[i] is not None and x > 0:
            q = q + s.settle[i] * math.exp(-SETTLE_K * x) * math.sin(SETTLE_W * x) / SETTLE_W * (1 if last else max(0., 1 - x / s.d[i]) ** .5)
        if not last and i + 1 < len(T):
            k = i + 1; y = T[k] - t if t > T[i] else 9
            if s.wind[k] is not None and 0 < y < WIND: q = q + s.wind[k] * math.sin(math.pi * (1 - y / WIND)) ** 2
        return q

    def extra(s, t):
        """small turns on top, in degrees: (body x y z), (head x y z), lift"""
        a, b, c, d, e, g = s.ph; S = math.sin
        B = [.55 * S(2.1 * t + a), 1.0 * S(1.25 * t + b), .8 * S(.9 * t + c)]; H = [.7 * S(2.1 * t + a - .9) + .8 * S(1.1 * t + d), 1.2 * S(1.0 * t + e), 1.8 * S(.8 * t + g)]; up = 0.
        for n, (w0, w1) in enumerate(s.words):      # a nod on each word, bigger on long ones, and the head leans the other way each time
            x = t - w0 + .05; L = min(1., .45 + (w1 - w0) * 2.2)
            if 0 < x < .45: k = S(math.pi * min(1, x / .45) ** .6) * L; H[0] += 4.2 * k; H[1] += 2.2 * k * (-1) ** n; B[0] += 1.8 * k; up += .015 * k
        for w0, shock in s.mood:
            x = t - w0 + .03
            if 0 < x < .7:
                k = math.exp(-6.5 * x) * S(12 * x) * 1.9
                if shock: H[0] -= 5.5 * k; B[0] -= 4.0 * k; up += .06 * max(0, k)
                else: H[0] += 3.5 * k; B[0] += 1.6 * k
        return B, H, up

    def state(s, t):
        q = s.pose(t); late = s.pose(max(s.T[0], t - .045)); early = s.pose(t + .03); q[HEAD] = late[HEAD]; q[TORSO] = early[TORSO] if t > .02 else q[TORSO]
        B, H, up = s.extra(t); Q = q[:, 3:]; Q /= np.linalg.norm(Q, axis=1)[:, None]; q[ROOT, 2] += up; T = [(tuple(r[:3]), tuple(r[3:])) for r in q]
        for j, turn in ((TORSO, B), (HEAD, H)): T[j] = (T[j][0], tuple(Quaternion(T[j][1]) @ Euler([rad(v) for v in turn]).to_quaternion()))
        t = round(t * 30) / 30; i = max([k for k in range(len(s.T)) if s.T[k] <= t + 1e-6] or [0]); j = i + 1 if i + 1 < len(s.T) and t - s.T[i] >= s.d[i] / 2 else i
        return dict(T=T, hand=s.S[j]["hand"])

    def lid(s, t, mood, lid):
        """eyelids: shut for about three pictures at every blink"""
        if any(x in mood for x in SHUT): return lid
        return max([lid] + [1. if abs(t - q) < .034 else .55 if abs(t - q) < .068 else 0. for q in s.blinks])
