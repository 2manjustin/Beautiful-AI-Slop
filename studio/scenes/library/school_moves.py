"""school_moves.py: classroom people, props and moves of What Page Are We On? and Question One (Episodes 17 and 18). `from school_moves import *` also gives everything of moves.py. Room kinds: "class" (back of the room, behind the students) and "front" (whiteboard, behind the teacher)."""
from moves import *
import base, cast_new, places_school as PS
_place = base.place
base.place = lambda kind: PS.classroom() if kind == "class" else PS.classroom(True) if kind == "front" else _place(kind)
class Shot(base.Shot):
    def light(s, eye, at, faces=(), keep=()):
        if s.kind in ("class", "front"): s.wake(); SK.light(s.S, eye, at)
        else: super().light(eye, at, faces, keep)
DT = PS.DESK_TOP; Y0 = PS.DESK_Y      # height and distance of a school desk


# ---------------------------------------------------------------- props and people
class Tape:
    """the register tape: hangs down from the zero point, 3.2 long, text to -y, the lower end curls up. unroll(k) 0 = a small roll .. 1 = open"""
    def __init__(s, pics=("rec",), k=1., w=.62, L=3.19, id="tape"):
        s.g = SK.empty(id, (0, 0, 0)); s.g["prop"] = "tape"; N = 48; s.O = {}
        def pt(v): d = v * L; c = max(0, d - (L - .55)); return (-.035 * math.sin(d * 3.1) - .20 * (1 - math.cos(c * 4.6)), -(min(d, L - .55) + .20 * math.sin(min(c, .55) * 4.6)))
        for n in pics: s.O[n] = SK._mesh(id + n, [(x, *pt(i / N)) for i in range(N + 1) for x in (-w / 2, w / 2)], [(2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i) for i in range(N)], K.pic(SCR % n, .82, .7), s.g, None, [(x, 1 - i / N) for i in range(N + 1) for x in (0, 1)])
        s.r = E.cyl(id + "_r", .13, w, (0, -.10, 0), FS.pmat("pg_pap", "#F6F3EA", .8, 0), s.g, rot=(0, rad(90), 0), seg=24); s.g.scale = (k,) * 3; s.L = L; s.set(pics[0]); s.unroll(1)
    def set(s, n): [setattr(o, "hide_render", k != n) for k, o in s.O.items()]; s.now = n
    def unroll(s, k):
        for o in s.O.values(): o.scale.z = max(.02, k)
        s.r.hide_render = k > .97; s.r.location.z = -s.L * k * .86
def leo(s, stand=False, pos=(0, 0), rot=0, table=True):
    f = CK.make("leo"); A.place(f, dict(pos=(*pos, 0), rot=rot, seated=False) if stand else PS.mark(*pos, rot)); table and PS.desk("dk_leo", *pos, rot=rot, w=1.6 if stand else 2.0, chair=not stand); return f
def mates(s, L_, mood="grin"):
    """classmates at desks: (number, x, y, turn of the head)"""
    G = []
    for i, x, y, h in L_: PS.desk(f"dk{i}{x}", x, y); f = kid(i, (x, y, 0), 0, mood, True, 1.31); A.place(f, PS.mark(x, y)); f.head.rotation_euler.z = rad(h); [hand(f, q, V(x + q_ * .70, y - .72, DT + .20), (-q_ * .5, -.8, 0), (0, 0, 1)) for q, q_ in (("R", 1), ("L", -1))]; G.append(f)
    return G
def teach(pos, rot): m = CK.make("hallteacher", name="TEACHER"); A.place(m, dict(pos=(*pos, 0), rot=rot, seated=False)); return m
def clapping(s, m, T0=0., per=.42, lean=4, wipe=None):
    """slow clap in front of her chest; wipe = second at which one hand goes to the eye"""
    for i in range(16):
        t = T0 + i * per / 2; u = i % 2; w = wipe is not None and wipe <= t < wipe + .5; A.zero(m); m.torso.rotation_euler = RD(lean + 2 * u, 0, 0); m.head.rotation_euler = RD(3 - 3 * u, 5, 0); A.upd()
        hand(m, "L", m.torso.matrix_world @ V(-.27 - .34 * u, -1.05, 1.02), (.10, -.35, .9), (-1, 0, 0), "flat"); hand(m, "R", (m.head.matrix_world @ V(.62, -.72, .30)) if w else m.torso.matrix_world @ V(.27 + .34 * u, -1.05, 1.02), (-.10, -.35, .9), (1, 0, 0), "flat"); s.pose(m, t)
def tear(f, x=.30, n=2):
    """tears run down from one eye"""
    m = own("s16_sweat", "#7CC8F2", .25, "#9ED8F8"); O = [E.sphere("tear", .06, (0, 0, 0), m, f.head, seg=12) for _ in range(n)]; [setattr(o, "scale", (.8, .5, 1.3)) for o in O]
    return lambda t: [setattr(o, "location", V(x, -f.hd / 2 - .03, f.CH + f.hh * (.40 - .34 * ((t * .7 + i / n) % 1)))) for i, o in enumerate(O)]
def hang(s, f, tp, q="R", off=(0, -.46, .16), rot=lambda t: (0, 0, 0)): s.hooks.append(lambda t: (A.upd(), setattr(tp.g, "location", f.props["hand" + q].matrix_world.translation + V(*off)), setattr(tp.g, "rotation_euler", RD(*rot(t)))))
def sway(t): return (4 * math.sin(t * 2.3), 3 * math.sin(t * 2.9), 0)
def pad(k=1., pics=("full",), id="pad"):
    """open notebook page: lies in x/y, middle at the zero point; returns (group, set picture)"""
    g = SK.empty(id, (0, 0, 0)); SK.block(id + "_b", (1.06, 1.36, .07), (0, 0, -.04), FS.pmat("pg_cover", "#1E56C8", .5, .2), g, .03); SK.block(id + "_p", (1.0, 1.30, .04), (0, 0, .01), FS.pmat("pg_pap", "#F6F3EA", .8, 0), g, .01); O = {}
    for n in pics: c = card(id + n, 1.0, 1.30, n, g, .82); c.rotation_euler.x = rad(-90); c.location = (0, -.65, .034); O[n] = c
    [E.cyl(id + "_r", .035, .10, (-.44 + i * .11, .64, .03), FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), g, rot=(rad(90), 0, 0), seg=12) for i in range(9)]; g.scale = (k,) * 3; st = lambda n: [setattr(o, "hide_render", q != n) for q, o in O.items()]; st(pics[0]); return g, st
def pen(k=1., col="#1B3FA8", id="pen"):
    """tip at the zero point, body up"""
    g = SK.empty(id, (0, 0, 0)); m = FS.pmat("pg_" + id, col, .3, .4); K.lathe(id + "_b", [(0, 0), (.03, .05), (.085, .22), (.09, 1.25), (.07, 1.32), (0, 1.33)], m, g); SK.block(id + "_c", (.035, .05, .5), (0, -.10, 1.02), FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), g, .015); g.scale = (k,) * 3; return g
def fist(k=1., sleeve="#1E56C8", id="fist", skin=SKINC):
    """a big fist around a pen that stands in the zero point; the arm goes away to the lower right"""
    g = SK.empty(id, (0, 0, 0)); m = FS.pmat("vn_skin" + skin, skin, .42, .15, sss=.1); SK.block(id + "_a", (.62, .56, .60), (.12, 0, .52), m, g, .16, 6); SK.block(id + "_t", (.24, .60, .24), (-.16, -.06, .70), m, g, .10, 5); a = SK.empty(id + "_arm", (.36, .02, .46), g); a.rotation_euler = RD(0, 118, -18); SK.block(id + "_w", (.52, .50, .40), (0, 0, .20), m, a, .12, 5); SK.block(id + "_c", (.80, .74, .26), (0, 0, .50), FS.pmat("vn_cuffw", "#F3EFE4", .6, .1), a, .08); SK.block(id + "_s", (.86, .80, 2.4), (0, 0, 1.75), FS.pmat("sleeve" + sleeve, sleeve, .6, .1), a, .14); g.scale = (k,) * 3; return g
def deskhands(f, x=.75, y=-.78, z=.22, b=0.): [hand(f, q, loc(f, q_ * x, y, DT + z - f.root.location.z + (.06 * b if q_ > 0 else -.06 * b)), (-q_ * .3, -.9, 0), (0, 0, 1)) for q, q_ in (("R", 1), ("L", -1))]
def eyeline(s, a, b, T, eye, at, lens=38, faces=()): s.light(V(*eye), at, faces); s.camk(0, a, at, lens); s.camk(T, b, at, lens)
def door(s, T): d = s.S["doors_room"]; s.hooks.append(lambda t: setattr(d.rotation_euler, "z", rad(180 - 104 * sm((t - T) / .10) + 7 * math.sin(max(0, t - T - .1) * 34) * math.exp(-max(0, t - T - .1) * 9))))
