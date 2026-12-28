"""Camera life for finished shots (user's guide of 2026-12-26, fix 4): no still picture, a fast zoom on a punchline, a short shake on a hit, important things clear of the captions.
At the end of shots.py:  import kinetics; ALL = kinetics.live(ALL, dict(i4=dict(snap="x", hit=("x",), up=.05)))
up = share of the picture height by which everything moves up; wide = .94 shows a little more around the subject; snap = moment of the fast zoom; cuts = ((moment, closer, (x, y, z)), ..) jumps closer inside a long shot and moves the aim, so that no picture stands for more than 2.5 s; hit = moments of a shake: names from the plan's beats or seconds"""
import functools, math
from mathutils import Vector
PUSH, SNAP, SNAP_T, AMP, HIT_T = .035, .13, .18, 12, .15      # least slow zoom of a shot, fast zoom and its seconds, shake in pixels of a 1080 wide picture and its seconds
def height(eye, at, lens): return 36. / lens * (at - eye).length      # how much of the world fits into the picture height where the camera looks
def frame(C, t): a = [k for k in C if k[0] <= t] or C[:1]; return a[-1]
def when(s, x): return s.b.get(x) if isinstance(x, str) else x
def pushed(s):
    """how much closer the shot gets by itself; None = the camera swings away to something else"""
    C = sorted(s.C, key=lambda k: k[0]); a, b = C[0], C[-1]
    if (b[2] - a[2]).length > 1.6: return None
    u = min(1, s.len / b[0]) if b[0] > 0 else 1; return ((b[3] / (b[1] - b[2]).length) / (a[3] / (a[1] - a[2]).length) - 1) * u
def add(s, up=0., wide=1., snap=None, hit=(), push=PUSH, amp=AMP, size=SNAP, cuts=()):
    if wide != 1: s.C = [(t, e, a, l * wide) for t, e, a, l in s.C]
    if up: s.C = [(t, e - Vector((0, 0, up * height(e, a, l))), a - Vector((0, 0, up * height(e, a, l))), l) for t, e, a, l in s.C]
    p = pushed(s); more = 0 if p is None or abs(p) >= push else push - p; T = when(s, snap) if snap is not None else None; H = [h for h in (when(s, x) for x in hit) if h is not None]
    J = [((math.floor(when(s, x) * 30) + .5) / 30, k, V) for x, k, V in cuts if when(s, x) is not None]      # a jump falls between two pictures
    def go(t):
        c, g = s.cam, s.tgt; now = [j for j in J if j[0] <= t]
        if now: c.data.lens *= now[-1][1]; g.location += Vector(now[-1][2])
        z = 1 + more * min(1, max(0, t / s.len))
        if T is not None: u = min(1, max(0, (t - T) / SNAP_T)); z *= 1 + size * (1 - (1 - u) ** 3)
        c.data.lens *= z
        for h in H:
            n = round(t * 30) - math.ceil(h * 30 - 1e-6); e = n / 30      # one place for the whole picture: a filmed picture blends two moments, and a shake between them would double it
            if not 0 <= e < HIT_T + .06: continue
            d = g.location - c.location; w = height(c.location, g.location, c.data.lens) * 9 / 16; r = d.cross(Vector((0, 0, 1))).normalized(); q = r.cross(d).normalized(); k = amp / 1080 * w * (1 - e / (HIT_T + .06)); v = r * (k * (1, -1)[n % 2]) + q * (k * (.8, .8, -.8, -.8)[n % 4]); c.location += v; g.location += v
    s.hooks.append(go); return p
def live(ALL, how=None):
    how = how or {}
    def wrap(k, f):
        @functools.wraps(f)
        def g(s): f(s); s.pushed = add(s, **how.get(k, {}))
        return g
    return {k: wrap(k, f) for k, f in ALL.items()}
