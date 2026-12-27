"""gestures.py: whole-body poses to act with, for sitting and standing figures.
play(s, f, [(second, "gesture"), (second, "gesture", dict(turn=10)), ...]) strikes each pose at its second; between them the figure holds, and acting.py adds wind-up, settle and breathing.
A pose sets body, head and both hands together, because a face change alone reads as a stiff figure. Two or three clear poses in a shot are better than many."""
from moves import *
#        body(x forward, y sideways, z turn)  head(x down, y sideways, z turn)  hands: place for the right hand from the figure's feet, direction, palm side, kind  lift
G = dict(
    table=((4, 0, 0), (0, 0, 0), ((.95, -.85, None), (-.2, -1, 0), (0, 0, 1), "flat"), 0),
    lean=((17, 0, 0), (-12, 0, 0), ((1.05, -.95, None), (-.1, -1, 0), (0, 0, 1), "flat"), 0),
    slam=((20, 0, 0), (-14, 0, 0), ((.80, -1.25, None), (-.1, -1, 0), (0, 0, 1), "flat"), 0),
    slump=((22, 0, 0), (17, 0, 0), ((1.0, -.75, None), (-.2, -1, 0), (0, 0, 1), "flat"), -.05),
    recoil=((-13, 0, 0), (9, 0, 0), ((.95, -.95, 3.25), (.15, -.25, 1), (0, 1, .2), "slab"), .05),
    throw=((-10, 0, 0), (-9, 0, 0), ((1.42, -.35, 4.25), (.28, -.15, 1), (0, 1, 0), "slab"), .12),
    shrug=((-3, 0, 0), (3, 0, 0), ((1.34, -.90, 3.02), (.62, -.65, .45), (0, 0, 1), "slab"), .06),
    fists=((-5, 0, 0), (-4, 0, 0), ((.98, -.80, 3.35), (0, -.25, 1), (0, 1, 0), "mitt"), .08),
    chest=((3, 0, 0), (2, 0, 0), ((.38, -.86, 2.80), (-.9, -.15, .3), (0, -1, 0), "flat"), 0),
    point=((9, 0, 0), (-5, 0, 0), ((.55, -1.65, 3.05), (-.15, -1, .1), (0, 0, 1), "mitt"), 0),
    stand=((2, 0, 0), (2, 0, 0), ((1.12, -.22, 1.74), (0, -.2, -1), (0, 0, 1), "mitt"), 0),
    attention=((-9, 0, 0), (4, 0, 0), ((1.10, -.05, 1.76), (0, -.1, -1), (0, 0, 1), "mitt"), .06),
    salute=((-9, 0, 0), (4, 0, 0), "brow", .06),
    grip=((9, 0, 0), (-9, 0, 0), "cheeks", 0), hair=((-6, 0, 0), (-12, 0, 0), "hair", .05), hide=((14, 0, 0), (12, 0, 0), "eyes", -.04))
DESK = {"room": TZ + .20}


def _hands(s, f, place, only="RL"):
    for q, x in (("R", 1), ("L", -1)):
        if q not in only: continue
        if isinstance(place, str):
            M = f.head.matrix_world; hw, hd = f.hw / 2, f.hd / 2
            p, fw, up, el = dict(cheeks=((hw + .17, -.42, f.CH + f.hh * .12), (-.12, -.05, 1), (1, -.1, 0), (1.4, -.2, -.9)), hair=((hw + .40, -.12, f.CH + f.hh * .80), (-.55, .05, .85), (.85, 0, .5), (2.6, .1, -.5)), brow=((hw + .34, -.62, f.CH + f.hh * .74), (-.85, .05, .45), (.45, 0, .85), (1.6, -.3, .1)), eyes=((hw * .52, -hd - .22, f.CH + f.hh * .46), (-.35, 0, 1), (0, -1, 0), (1.2, -.5, -1)))[place]
            f.set_hand(q, "flat"); f.reach(q, M @ V(x * p[0], *p[1:]), V(x * el[0], *el[1:])); f.orient_hand(q, V(x * fw[0], *fw[1:]), V(x * up[0], *up[1:])); continue
        p, fw, up, kind = place; z = p[2]; R = f.root.matrix_world.to_3x3(); w = loc(f, x * p[0], p[1], 0 if z is None else z)
        if z is None: w.z = DESK.get(s.kind, TZ + .20)
        hand(f, q, w, tuple(R @ V(x * fw[0], *fw[1:])), tuple(R @ V(x * up[0], *up[1:])), kind)


def strike(s, f, name, turn=0., tilt=0., nod=0., look=0., dx=0., dy=0., amount=1., R=None, L=None):
    """the pose right now. turn / tilt: body; nod / look: head; R, L: another gesture for that hand only, e.g. L="table"; amount: how far the body goes"""
    body, head, hands, lift = G[name]; A.zero(f); home = f.__dict__.setdefault("home", f.root.location.copy()); f.root.location = home + V(dx, dy, lift * amount)
    f.torso.rotation_euler = RD(body[0] * amount, body[1] + tilt, body[2] + turn); f.head.rotation_euler = RD(head[0] * amount + nod, head[1] - tilt * .5, head[2] + look); A.upd()
    _hands(s, f, G[R][2] if R else hands, "R"); _hands(s, f, G[L][2] if L else hands, "L")


def play(s, f, beats, quick=.15):
    """beats: (second at which the pose is reached, gesture, options). quick = seconds a move takes; options may hold their own quick"""
    last = None
    for t, name, *o in beats:
        o = dict(o[0]) if o else {}; d = o.pop("quick", quick)
        if last is not None and t - d > last[0] + .02: strike(s, f, last[1], **last[2]); s.pose(f, t - d)
        strike(s, f, name, **o); s.pose(f, t); last = (t, name, o)
