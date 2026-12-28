"""No Phones Allowed (Episode 25): the shots. Run studio/scenes/look.py in this folder to check them.
The teacher is Ms. Parker (the user's sheet): the approved teacher of Episodes 16 to 18."""
import os, sys
sys.path.insert(0, os.environ.get("SCENE_LIBRARY") or os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
from gestures import play
import stage; stage.ROOM_NO[0] = "ROOM 212"
DT, Y0 = PS.DESK_TOP, PS.DESK_Y
CLS = V(-1.55, 6.15, 5.35)      # loudspeaker on the back wall of the classroom
HALL = V(0, 1.2, 6.25)      # loudspeaker under the ceiling of the hallway
def pc(s, a, b, at, lens=40, end=None, at2=None, eye=(.3, -7, 4.4)): cam(s, [(0, a, at, lens), (end or s.len, b, at2 or at, lens)], (), eye=eye)
def pupil(s, who, x, y, name=None, rot=0): f = CK.make(who, name=name) if isinstance(who, str) else kid(who, (x, y, 0), 0, "smile", True, 1.31); PS.desk(f"dk_{who}", x, y, rot=rot); A.place(f, PS.mark(x, y, rot)); return f
def flatd(f, x=.80, z=.24): return dict(R=("l", x, -.80, DT + z - f.root.location.z, (-.3, -.9, 0)), L=("l", -x, -.80, DT + z - f.root.location.z, (.3, -.9, 0)))
def mates(s, P, mood="smile", up=0, turn=0):
    G = []
    for i, x, y, h in P: f = pupil(s, i, x, y); act(s, f, [(0, dict(yaw=h, nod=-up)), (s.len, dict(roll=3 * (-1) ** i))], **flatd(f)); feel(s, f, (-9, mood)); G.append(f)
    return G
def speaker(s, at, k=1.0, T=0., amp=1., rings=.95, rot=(0, 0, 0)): g, c = loud(k); boom(s, g, c, at, T, amp, rot); waves(s, V(*at) + V(0, -.3, 0), T, 3, rings * k); return g
def hang(at, k=1.): SK.block("hg", (.12, .12, 1.6), (at[0], at[1] - .25, at[2] + .95 * k + .7), FS.pmat("sc_steel", "#C9C2B4", .28, .3, metallic=.7), None, .02)


# ---------------------------------------------------------------- 1 hook
def a1(s):
    """Leo under the shouting loudspeaker, hands on his head; both are in the first picture"""
    at = V(.55, 2.2, 6.35); hang(at, 1.); speaker(s, at, 1.0, s.b["on"], 1.4); mates(s, ((5, -2.35, 1.5, 24), (2, 2.45, 1.6, -24)), "huge_joy", 0); f = pupil(s, "leo", .1, 0); play(s, f, [(0, "hair"), (.42, "recoil"), (.80, "hair"), (s.len + .3, "hair", dict(tilt=-5))]); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 6); pc(s, (.45, -9.0, 4.0), (.3, -8.0, 4.0), (.15, .1, 4.35), 37)
def a2(s):
    G = mates(s, ((5, -2.5, 2.2, 0), (2, 2.5, 2.3, 0), (0, -.2, 4.4, 0)), "shock", 14); f = pupil(s, "leo", 0, 0); T = s.b["sink"]; h = flatd(f); act(s, f, [(0, dict(nod=-8)), (T, dict(nod=-3)), (T + .45, dict(dz=-1.05, nod=3, R=("w", .88, Y0 - .10, DT + .24, (-.3, -.9, 0)), L=("w", -.88, Y0 - .10, DT + .24, (.3, -.9, 0)))), (T + .9, dict(dz=-1.12, yaw=-10)), (s.len, dict(yaw=9))], **h); feel(s, f, (-9, "terrified"), (T + .5, "uhoh", None, (0, 3))); pc(s, (.4, -8.2, 4.6), (.25, -6.8, 4.3), (.0, .4, 3.35), 37)


# ---------------------------------------------------------------- 2 the new law
def b1(s): PS.desk("dk", 0, 0, w=2.6, chair=False); g, l = pouch("missed", 1.40); T = s.b["buzz"]; s.hooks.append(lambda t: (setattr(g, "location", V(0, Y0 + .1, DT + 1.45)), setattr(g, "rotation_euler", RD(-7, 2.4 * math.sin(t * 72) * (0 < (t - T) % .75 < .38 and t > T), 0)))); pc(s, (.4, -6.8, 3.9), (.2, -5.9, 3.8), (0, Y0, DT + 1.42), 42)
def b2(s): G = [pupil(s, i, x, y) for i, x, y in ((8, -1.35, 0), (6, 1.4, .1), (1, -2.7, 2.7), (9, 2.8, 2.8), (3, .1, 3.0))]; [act(s, f, [(0, dict(lean=-8, nod=-4, tilt=4 * (-1) ** i)), (s.len, dict(lean=-11, roll=5 * (-1) ** i))], **flatd(f)) for i, f in enumerate(G) if i > 1]; play(s, G[0], [(0, "stand"), (.12, "hair", dict(amount=1.8)), (s.len + .3, "hair", dict(amount=2.2, tilt=5))]); play(s, G[1], [(0, "stand"), (.18, "throw", dict(amount=.9)), (.75, "shrug", dict(amount=1.5)), (s.len + .3, "shrug", dict(amount=1.8, tilt=5))]); [feel(s, f, (-9, "smile")) for f in G]; pc(s, (.4, -9.8, 4.6), (.3, -9.1, 4.5), (.05, .3, 3.75), 45)
def rush(s, sx=-1.55, wide=2.2): kitchen_free(s); m = stand("mom", 0, .9); printer((-1.55, -.5, 2.0), 1.1, 14); SK.block("cnt", (6, 1.3, .16), (0, -.5, 1.92), FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75), None, .04); slips(s, (sx, -.6, 2.8), 18, -.4, wide, up=3.2, k=.80, to=-.6); return m
def b3(s): m = rush(s); T = s.b["fly"]; play(s, m, [(0, "recoil"), (T + .20, "throw"), (.62, "throw"), (.78, "slam", dict(amount=.6, turn=-10, R="recoil", L="recoil")), (1.20, "hair"), (s.len + .3, "hair", dict(tilt=4))]); feel(s, m, (-9, "terrified_shout")); cam(s, [(0, (.5, -8.6, 5.0), (.0, .3, 3.6), 38), (s.len, (.35, -7.9, 4.8), (.0, .3, 3.65), 38)], eye=(.5, -6.5, 5))


# ---------------------------------------------------------------- 3 smuggled
def loot(k=1.):
    """the open lunchbox: phone across, cold dumplings beside it"""
    g, l = lunchbox(); p, a = cordless(1.02); p.parent = g; p.rotation_euler = Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_euler(); p.location = (-.86, .20, .25); [setattr(d, "parent", g) or setattr(d, "location", V(x, y, .27)) or setattr(d, "scale", (1.35,) * 3) for d, x, y in ((K.get("dumpling", id=f"dp{i}"), -.62 + i * .41, -.30) for i in range(4))]; g.scale = (k,) * 3; return g, l, p, a
def c1(s): mates(s, ((5, -2.7, 2.0, 0), (2, 2.7, 2.1, 0)), "smile"); f = pupil(s, "leo", 0, 0); g, l = lunchbox(); D = .45; at = lambda t: V(.05, Y0 - .02, DT + .05).lerp(V(1.5, Y0 + .3, DT - .7), 1 - sm(t / D)); s.hooks.append(lambda t: setattr(g, "location", at(t))); act(s, f, [(i * .15, dict(lean=8, nod=2, yaw=(0 if i < 3 else 22 * (-1) ** (i // 2)), R=("w", at(i * .15).x + 1.38, at(i * .15).y - .1, at(i * .15).z + .35, (-.6, -.8, 0)), L=("w", at(i * .15).x - 1.38, at(i * .15).y - .1, at(i * .15).z + .35, (.6, -.8, 0)))) for i in range(int(s.len / .15) + 3)]); sweat(s, f, 3); feel(s, f, (-9, "smirk"), (.5, "frantic", None, (-3, 0)), (.9, "smirk", None, (3, 0))); pc(s, (.4, -7.0, 5.0), (.25, -6.6, 4.8), (0, 0, 2.15), 38)
def c2(s): PS.desk("dk", 0, 0, w=3.2, chair=False); g, l, p, a = loot(1.12); a.scale.z = .12; g.location = (0, Y0, DT + .02); T = s.b["open"]; s.hooks.append(lambda t: setattr(l.rotation_euler, "x", rad(-100 * sm((t - T) / .22) + 6 * math.sin(max(0, t - T - .2) * 24) * math.exp(-max(0, t - T - .2) * 7)))); pc(s, (.4, -5.0, 6.4), (.25, -4.3, 5.9), (0, Y0 + .15, DT + .42), 40, eye=(.3, -5, 6.5))
def c3(s): mates(s, ((5, -2.8, 2.2, 0),), "smile"); f = pupil(s, "leo", 0, 0); p, a = cordless(1.05); T = s.b["pull"]; act(s, f, [(0, dict(lean=5)), (T + .5, dict(lean=1, nod=-3)), (s.len, dict(lean=3, roll=6))], R=("t", .62, -1.02, .30, (-.3, -.5, .8), (0, -1, 0)), L=("t", -.34, -1.02, .22, (.5, -.6, .4))); hold(s, f, p, "R", (-.50, -.20, -.55), (-5, 0, -6)); s.hooks.append(lambda t: setattr(a.scale, "z", max(.12, sm((t - T) / .5)))); feel(s, f, (-9, "smirk"), (T + .3, "manic"), (s.len - .5, "smirk")); pc(s, (.35, -5.9, 4.4), (.25, -5.0, 4.3), (.10, -.2, 3.55), 40)


# ---------------------------------------------------------------- 4 it rings
def d1(s):
    mates(s, ((5, -2.4, 1.9, 24), (2, 2.4, 2.0, -24)), "shock"); f = pupil(s, "leo", 0, 0); p, a = cordless(1.05); T = s.b["ring"]; s.hooks.append(lambda t: (setattr(p, "location", V(-.72 + .05 * math.sin(t * 60) * (t > T), Y0 - .15, DT + .05 + .10 * abs(math.sin(t * 34)) * (t > T))), setattr(p, "rotation_euler", RD(0, -14 + 7 * math.sin(t * 52) * (t > T), 6)))); waves(s, (-.66, Y0 + .25, DT + .95), T, 2, .5, "#FF3B30", .22)
    act(s, f, [(0, dict(lean=8, nod=3)), (T, dict()), (T + .14, dict(lean=-13, nod=-4, H=("l", 1.12, -.60, 2.95, (0, -.4, .9), (0, 0, 1), "flat"))), (T + .52, dict()), (T + .66, dict(lean=6, nod=8, H=("h", .72, -.45, .55, (-.3, -.2, .9), (1, 0, 0), "flat"))), (s.len + .3, dict())], **flatd(f)); feel(s, f, (-9, "smirk"), (T + .06, "terrified_shout"), (T + .6, "terrified")); sweat(s, f, 4); pc(s, (.35, -8.0, 4.7), (.2, -7.0, 4.4), (0, -.1, 3.2), 38)
def parker(s, x, y, rot): m = CK.make("hallteacher", name="PARKER"); A.place(m, dict(pos=(x, y, 0), rot=rot, seated=False)); return m
def d2(s):
    mates(s, ((5, -2.9, 2.3, 24), (9, 3.0, 2.6, -24)), "shock"); f = pupil(s, "leo", -1.15, 0); m = parker(s, 1.50, -.45, -24); p, a = cordless(1.05); T = s.b["grab"]; Q = V(.12, Y0 - .20, DT + .98); act(s, m, [(0, dict(lean=13, nod=0, tilt=-8, L=("w", *Q, (-.7, -.5, .2)))), (T, dict()), (T + .16, dict(lean=-8, nod=-4, tilt=4, L=("l", -1.05, -.85, 3.95, (0, -.4, .9)))), (T + .62, dict()), (T + .78, dict(lean=6, nod=5, roll=6, tilt=3, L=("l", -1.12, -.95, 3.30, (0, -.4, .9)))), (s.len + .3, dict())], R=("l", 1.02, -.55, 2.0, (-.2, -.4, .5))); hold(s, m, p, "L", (.0, -.22, -.88), lambda t: (0, 5 * math.sin(t * 52) * (t < T), 8))
    act(s, f, [(0, dict(lean=-6, nod=-3, yaw=18, H=("l", 1.04, -.50, 2.25, (0, -.7, .4), (0, 0, 1), "flat"))), (T, dict()), (T + .16, dict(lean=-12, nod=-6, yaw=24)), (s.len + .3, dict(roll=4))]); feel(s, m, (-9, "furious"), (.9, "deadpan"), chat=(.02, s.len)); feel(s, f, (-9, "terrified")); sweat(s, f, 4); pc(s, (.5, -10.2, 4.8), (.4, -9.2, 4.6), (.22, -.1, 3.45), 38)
def d3(s):
    mates(s, ((5, -2.1, 3.2, 14), (2, 2.3, 3.3, -14), (9, .1, 4.8, 0)), "huge_grin"); m = parker(s, .10, 0, 0); p, a = cordless(1.0); act(s, m, [(0, dict(lean=-8, nod=-5, yaw=-14)), (.14, dict(lean=15, nod=-8, L=("l", -1.25, -.95, 2.9, (-.3, -.6, .5), (0, 0, 1), "flat"))), (.55, dict()), (.69, dict(lean=2, roll=8)), (.85, dict(lean=20, nod=-9, roll=-3, L=("l", -.95, -1.30, 3.2, (0, -.8, .4), (0, 0, 1), "flat"))), (s.len + .3, dict())], R=("h", .86, -.80, -.42, (-.3, -.4, .9), (0, -1, 0)), L=("l", -1.0, -.6, 2.2, (0, -.5, .4))); hold(s, m, p, "R", (-.10, -.20, -.32), (-10, 14, 30)); feel(s, m, (-9, "furious")); [s.face(m, .04 + i * .12, "terrified_shout" if i % 5 in (0, 1, 3) else "furious", ("AH", "OH", "EH", "AH", "MBP")[i % 5]) for i in range(int((s.len - .05) / .12))]; pc(s, (.4, -8.6, 4.4), (.3, -7.5, 4.3), (.12, 0, 3.75), 40)
def d4(s):
    mates(s, ((5, -2.9, 2.3, 24), (9, 3.0, 2.6, -24)), "shock"); f = pupil(s, "leo", -.95, 0); m = parker(s, 1.66, -.45, -24); p, a = cordless(1.05); a.scale.z = .12; T = s.b["slam"]; act(s, m, [(0, dict(lean=2, L=("l", -1.30, -.85, 3.3, (0, -.4, .9)))), (T - .16, dict(lean=-10, nod=-4, L=("l", -1.25, -.60, 4.1, (0, -.3, 1)))), (T, dict(lean=23, nod=-6, tilt=-13, L=("w", -.28, Y0 - .10, DT + .64, (-.8, -.4, -.1)))), (s.len + .3, dict())], R=("l", 1.02, -.55, 2.0, (-.2, -.4, .5)))
    s.hooks.append(lambda t: (A.upd(), setattr(p, "location", m.props["handL"].matrix_world.translation + V(0, -.20, -.80) if t < T - .05 else V(-1.45, Y0 - .30, DT + .20 + .16 * abs(math.sin(max(0, t - T) * 22)) * math.exp(-max(0, t - T) * 14))), setattr(p, "rotation_euler", RD(0, 6, 8) if t < T - .05 else (Matrix.Rotation(rad(-8), 4, "Z") @ Matrix(((0, 0, 1), (-1, 0, 0), (0, -1, 0))).to_4x4()).to_euler())))
    act(s, f, [(0, dict(lean=-4, nod=-4, yaw=16)), (T - .02, dict()), (T + .10, dict(lean=-16, nod=-6, dz=.14, H=("l", 1.12, -.35, 3.05, (0, -.4, .9), (0, 0, 1), "flat"))), (s.len + .3, dict(dz=0))], H=("l", 1.12, -.30, 2.4, (0, -.5, .5))); feel(s, m, (-9, "furious"), chat=(.02, s.len - .15)); feel(s, f, (-9, "uhoh"), (T, "terrified", "OH")); sweat(s, f, 4); pc(s, (.5, -10.2, 4.9), (.4, -9.5, 4.8), (.22, -.1, 3.35), 38)


# ---------------------------------------------------------------- 5 Mom has the loudspeaker
def e1(s): speaker(s, CLS, 1.2, s.b["on"], 1.4); mates(s, ((9, -2.5, 4.2, 0), (4, -.6, 4.4, 0)), "shock", 14); s.light((-1.2, -1, 5), CLS); s.camk(0, (-.9, -1.9, 4.6), CLS + V(0, 0, -.12), 40); s.camk(s.len, (-1.2, -1.0, 4.7), CLS + V(0, 0, -.12), 40)
def e2(s):
    T = s.b["turn"]; f = pupil(s, "leo", 0, .6); act(s, f, [(0, dict(lean=4)), (T + .3, dict(lean=8, nod=4)), (s.len, dict(lean=10, nod=8, yaw=6))], **flatd(f)); feel(s, f, (-9, "terrified"), (T + .3, "weak_smile")); sweat(s, f, 6)
    for j, (i, x, y, h) in enumerate(((5, -2.0, -.6, 62), (2, 2.05, -.5, -62), (0, -2.6, 3.4, 34), (7, 2.7, 3.5, -34), (3, .2, 4.2, 0))): k = pupil(s, i, x, y); act(s, k, [(0, dict(yaw=0)), (T + .04 * j, dict(yaw=0)), (T + .16 + .04 * j, dict(yaw=h, turn=h * .25)), (s.len, dict())], **flatd(k)); feel(s, k, (-9, "smile"), (T + .1, "shock"))
    pc(s, (.4, -9.4, 5.0), (.3, -8.3, 4.8), (.05, .4, 3.35), 37)
def e3(s): m = rush(s, -1.62, 1.0); p = K.get("phone", picture=SCR % "missed", id="mph"); act(s, m, beat(int(s.len / .18) + 3, .18, lambda i, q: dict(lean=6 + 2 * q, nod=3 * q, roll=-6, L=("l", -1.05, -.9, 2.9 + .16 * q, (0, -.6, .7), (0, 0, 1), "flat"))), R=("h", .84, -.32, .16, (-.1, -.2, 1), (1, 0, 0))); hold(s, m, p, "R", (.02, -.16, -.12), (0, -12, 96)); feel(s, m, (-9, "furious"), chat=(.02, s.len)); cam(s, [(0, (.5, -7.0, 4.8), (.05, .5, 3.5), 38), (s.len, (.3, -5.9, 4.6), (.05, .5, 3.6), 38)], eye=(.5, -6.5, 5))
def hallkids(s, P, mood="shock"): G = [kid(i, (x, y, 0), r, mood) for i, x, y, r in P]; return G
def e4(s):
    hang(HALL, .9); speaker(s, HALL, .9, 0, 1.2); G = hallkids(s, ((4, -1.7, -1.6, 16), (5, .15, -2.1, 0), (0, 1.9, -1.5, -16), (7, -2.4, 1.8, 14), (8, 2.6, 2.0, -14), (9, -.8, 3.6, 6), (1, .95, 3.7, -6))); T = s.b["stop"]
    for i, k in enumerate(G): act(s, k, [(j * .08, dict(step=(20 * (-1) ** (i + j) if j * .08 < T else 20 * (-1) ** i), nod=(0 if j * .08 < T else -24))) for j in range(int(s.len / .08) + 3)] + ([(T + .22, dict(nod=-24, step=20 * (-1) ** i, R=("l", .95, -.75, 4.45, (0, -.2, 1), (0, -1, 0), "flat"))), (s.len + .4, dict())] if i == 1 else []), R=("l", .98, -.62 if i % 2 else .10, 2.0, (0, -.6, .3)), L=("l", -.98, .10 if i % 2 else -.62, 2.0, (0, -.6, .3))); feel(s, k, (-9, "smile"), (T, "shock"))
    pc(s, (.4, -10.6, 4.0), (.3, -9.8, 3.9), (.05, -.5, 4.25), 37)


# ---------------------------------------------------------------- 6 lunch rush from English class
def f1(s):
    mates(s, ((5, -2.6, 2.6, 0), (2, 2.6, 2.7, 0)), "confused"); f = pupil(s, "leo", 0, .25); g, st = leaf(tuple(f"tk{i}" for i in range(6)), 1.0, 1.3, "tk"); g.location = (-.15, Y0 - .02, DT + .52); g.rotation_euler = RD(-40, 0, 3); D = s.len - .1; flip_ = lambda t: st("tk%d" % min(5, int(max(0, t) / D * 6))); s.hooks.append(flip_); p = pen_()
    act(s, f, beat(int(s.len / .07) + 3, .07, lambda i, q: dict(lean=11, nod=6, roll=1.5 * q, R=("w", .82 + .10 * q, Y0 - .16, DT + 1.12 - .5 * min(1, i * .07 / D), (-.6, -.7, .1)))), L=("w", -1.02, Y0 + .10, DT + .30, (.4, -.9, 0))); hold(s, f, p, "R", (-.18, -.22, -.30), (20, 26, 0)); feel(s, f, (-9, "manic")); sweat(s, f, 4); pc(s, (.45, -6.4, 5.7), (.3, -5.9, 5.0), (0, -.2, 2.72), 38, eye=(.3, -6, 5.6))
def pen_(): import school_moves as SM; base.place = _rooms_keep; return SM.pen(.85, "#C01019")
_rooms_keep = base.place
def f2(s):
    f = pupil(s, "leo", 0, .3); G = mates(s, ((5, -2.3, 2.2, 0), (2, 2.35, 2.3, 0)), "huge_grin"); slips(s, (0, 1.5, DT + 1.7), 22, -.5, 3.0, up=3.6, k=.95, to=-.25); act(s, f, beat(int(s.len / .14) + 3, .14, lambda i, q: dict(lean=3, yaw=10 * q, roll=3 * q, R=("l", 1.0 + .2 * q, -.95, 2.7 + .35 * q, (.4, -.6, .7), (0, 0, 1), "flat"), L=("l", -1.0 + .2 * q, -.95, 2.7 - .35 * q, (-.4, -.6, .7), (0, 0, 1), "flat")))); feel(s, f, (-9, "manic")); pc(s, (.4, -8.2, 4.8), (.25, -7.2, 4.6), (0, 0, 3.55), 38)
def f3(s):
    f = kid(4, (.1, 6.5, 0), 0, "huge_joy"); D = max(.9, s.len - .05); act(s, f, [(i * .11, dict(dy=-9.0 * min(1, i * .11 / D), dz=.14 * (i % 2), step=34 * (-1) ** i, lean=12, nod=-8, L=("l", -1.0, -.60 - .18 * (-1) ** i, 2.35, (0, -.7, .6)))) for i in range(int(s.len / .11) + 3)], R=("l", .95, -.85, 3.75, (0, -.3, 1))); L_ = []
    for i in range(5): g, _ = leaf(("slip%d" % (i % 3),), .52, .80, f"rs{i}"); g.scale = (.9,) * 3; L_.append(g)
    s.hooks.append(lambda t: (A.upd(), [(setattr(g, "location", f.props["handR"].matrix_world.translation + V((i - 2) * .20, -.10 - i * .02, .50 - .05 * abs(i - 2))), setattr(g, "rotation_euler", RD(-6, (i - 2) * 13 + 4 * math.sin(t * 20 + i), 0))) for i, g in enumerate(L_)])); G = hallkids(s, ((8, -2.6, 1.0, 60), (9, 2.7, 3.2, -60), (6, -2.7, 7.0, 50)), "huge_grin"); [act(s, k, [(0, dict(yaw=-10)), (s.len, dict(yaw=20 * (1 if i % 2 else -1)))], H=DOWN) for i, k in enumerate(G)]
    T0 = lambda t: V(.05, 6.0 - 8.6 * min(1, t / D), 3.6); s.light((.3, -9, 4.4), (0, -1, 3.4)); [s.camk(t, (.4, -9.8, 3.9), T0(t), 34) for t in (0, D * .5, D)]
def f4(s): c = pupil(s, "crush", 0, 0, "CRUSH"); mates(s, ((9, -2.6, 2.3, 0), (3, 2.7, 2.4, 0)), "huge_grin"); act(s, c, [(0, dict(lean=4)), (.14, dict(lean=-12, nod=-10, roll=5)), (.44, dict()), (.60, dict(lean=9, nod=6, roll=-6)), (s.len + .3, dict())], R=("w", .80, Y0, DT + .24, (-.3, -.9, 0)), L=("w", -.80, Y0, DT + .24, (.3, -.9, 0))); feel(s, c, (-9, "huge_joy")); pc(s, (.35, -6.8, 4.5), (.2, -5.9, 4.3), (0, 0, 3.6), 39)


# ---------------------------------------------------------------- 7 iconic
def g1(s):
    f = stand("leo", 1.22, 0, -6); c = stand("crush", -1.12, 0, 8, name="CRUSH"); D = s.len; W_ = lambda i, k: dict(dy=2.0 - 2.6 * min(1, i * .16 / D), dz=.05 * (i % 2), step=20 * (-1) ** (i + k)); act(s, c, [(i * .16, dict(W_(i, 0), yaw=(24 if i > 1 else 8), roll=4 * (-1) ** (i // 2))) for i in range(int(D / .16) + 3)], L=DOWN and mir(DOWN), R=("l", .62, -.98, 2.75, (-.1, -.6, .8), (0, 0, 1), "flat")); act(s, f, [(i * .16, dict(W_(i, 1), yaw=-14, lean=-4, roll=5 * (-1) ** (i // 2), R=("l", 1.05, -.95 if i % 2 else .45, 2.25, (0, -.7, .5)), L=("l", -1.02, .45 if i % 2 else -.95, 2.25, (0, -.7, .5)))) for i in range(int(D / .16) + 3)], ); feel(s, c, (-9, "huge_grin"), chat=(.02, s.len)); feel(s, f, (-9, "weak_smile"), (.7, "proud")); hallkids(s, ((8, -2.7, 6.0, 40), (4, 2.7, 7.2, -40)), "smile"); pc(s, (.35, -10.6, 4.3), (.25, -9.9, 4.2), (.05, -.3, 3.35), 38)
def g2(s): f = stand("leo", 0, -1.8, 0); g, l = pouch("clean", 1.0); T = s.b["unlock"]; act(s, f, [(0, dict(lean=6, nod=9)), (T, dict(lean=7, nod=10)), (T + .15, dict(lean=-2, nod=0)), (s.len, dict(lean=-4, roll=5))], H=("t", .82, -.98, .30, (-.3, -.6, .7), (0, -1, 0))); hold(s, f, g, "B", (0, -.22, .36), (-8, 0, 0)); L0 = l.location.copy(); s.hooks.append(lambda t: (setattr(l, "location", L0 + V(2.4, -.6, 3.2 - 4.5 * max(0, t - T)) * max(0, t - T) * 5), setattr(l, "rotation_euler", RD(0, 600 * max(0, t - T), 0)))); feel(s, f, (-9, "locked_in"), (T + .05, "huge_grin")); hallkids(s, ((8, -2.7, 6.0, 40), (4, 2.7, 7.2, -40)), "smile"); pc(s, (.35, -8.2, 4.3), (.2, -7.3, 4.2), (0, -1.8, 2.95), 40)
def g3(s):
    f = stand("leo", .98, -1.7, -6); c = stand("crush", -1.28, -1.7, 14, name="CRUSH"); T = s.b["cool"]; act(s, f, [(0, dict(lean=2, H=("l", 1.0, -.55, 2.1, (0, -.6, .4)))), (T, dict()), (T + .16, dict(lean=-9, nod=-9, dz=.06, H=("t", .60, -1.0, .52, (-.3, -.4, .8), (0, -1, 0)))), (T + .50, dict(yaw=10, roll=6)), (T + .85, dict(yaw=-12, roll=-5)), (s.len + .3, dict(roll=4))]); act(s, c, [(i * .2, dict(roll=4 * (-1) ** i, yaw=10, nod=-3 * (i % 2))) for i in range(int(s.len / .2) + 3)], L=mir(DOWN), R=("t", .30, -1.0, .62, (-.7, -.3, .5), (0, -1, 0), "flat")); feel(s, f, (-9, "proud"), (T + .2, "smirk")); feel(s, c, (-9, "huge_joy"), (.3, "huge_grin"), chat=(.02, s.len - .4)); pc(s, (.4, -8.6, 4.3), (.25, -8.8, 4.2), (.0, -1.5, 3.5), 39)


# ---------------------------------------------------------------- 8 three o'clock
def h1(s):
    f = stand("leo", -.40, -1.8, 0); b = K.get("backpack", id="bpk"); T, F = s.b["toss"], s.b["freeze"]; act(s, f, [(0, dict(lean=4, R=("l", 1.05, -.7, 2.0, (0, -.5, .5)))), (T, dict()), (T + .22, dict(lean=-5, nod=-4, R=("h", .82, -.35, -.30, (-.2, .3, .9)))), (F, dict(roll=5)), (F + .10, dict(lean=2, roll=0, nod=-9)), (s.len, dict(lean=4, nod=-10))], L=mir(DOWN)); s.hooks.append(lambda t: (A.upd(), setattr(b, "location", f.props["handR"].matrix_world.translation + V(.42, .05 + .25 * sm((t - T) / .2), -1.15)), setattr(b, "rotation_euler", RD(0, 0, 30 + 120 * sm((t - T) / .2))))); feel(s, f, (-9, "smirk"), (F, "terrified", None, (0, 3)), chat=(.02, s.b["cut"])); hang(HALL, .9); speaker(s, HALL, .9, F, 1.4); hallkids(s, ((8, -2.7, 6.0, 40), (4, 2.7, 7.2, -40)), "smile"); pc(s, (.4, -9.0, 3.9), (.25, -7.6, 3.8), (0, -1.6, 4.05), 38)


# ---------------------------------------------------------------- 9 one more thing
def i1(s): hang(HALL, 1.1); speaker(s, HALL, 1.1, s.b["on"], 1.5); hallkids(s, ((9, -1.5, 5.8, 0), (1, 1.6, 6.0, 0)), "shock"); s.light((.3, -6, 5), HALL); s.camk(0, (.5, -5.4, 4.6), HALL + V(0, 0, -.35), 42); s.camk(s.len, (.3, -4.6, 4.7), HALL + V(0, 0, -.35), 42)
def i2(s): f = stand("leo", 0, -1.8, 0); T = s.b["see"]; act(s, f, [(0, dict(lean=4, nod=2, H=("l", 1.0, -.5, 2.0, (0, -.6, .3)))), (T, dict()), (T + .16, dict(lean=-7, nod=-26, dz=.07, H=("l", 1.10, -.80, 3.25, (0, -.4, .9), (0, 0, 1), "flat"))), (s.len + .3, dict(tilt=6, nod=-28))]); feel(s, f, (-9, "terrified", None, (0, 4))); sweat(s, f, 6); hallkids(s, ((8, -2.4, 4.6, 180), (4, 2.4, 5.4, 180)), "smile"); pc(s, (.35, -8.0, 4.0), (.2, -6.9, 4.0), (0, -1.8, 3.75), 40)
def i3(s):
    T = s.b["turn"]; P_ = ((5, -.75, -2.2), (0, 1.05, -2.4), (4, -2.15, -.6), (2, 2.45, -.5), (8, .15, .6), (9, -1.6, 2.4), (6, 1.8, 2.6), (3, -.2, 4.2), (7, 3.0, 4.6), (1, -2.9, 4.8)); G = [kid(i, (x, y, 0), 180, "shock") for i, x, y in P_]
    for j, k in enumerate(G): d = T + .035 * (j % 5); act(s, k, [(0, dict(step=22 * (-1) ** j)), (.06, dict(step=20 * (-1) ** j)), (d, dict()), (d + .20, dict(rot=-176 * (-1) ** j, step=4)), (s.len, dict(rot=-180 * (-1) ** j, lean=5))], H=DOWN)
    pc(s, (.4, -11.6, 5.0), (.3, -10.6, 4.8), (.1, -.6, 3.5), 37)
def i4(s): c = stand("crush", 0, -1.8, 0, name="CRUSH"); T = s.b["drop"]; b, _ = leaf(("tk5",), .85, 1.1, "nb"); SK.block("nb_c", (1.04, .14, 1.30), (0, .09, 0), FS.pmat("pg_cover", "#1E56C8", .5, .2), b, .03); act(s, c, [(0, dict(lean=0, H=("t", .52, -.95, .30, (-.4, -.6, .6)))), (T, dict()), (T + .12, dict(lean=-6, nod=-3, H=("h", .62, -.72, -.28, (-.5, -.2, .8), (0, -1, 0), "flat"))), (s.len, dict(lean=-4))]); s.hooks.append(lambda t: (setattr(b, "location", V(0, -2.95, 2.15 - max(0, t - T) ** 2 * 11)), setattr(b, "rotation_euler", RD(-6 - 200 * max(0, t - T), 60 * max(0, t - T), 14)))); feel(s, c, (-9, "shock")); hallkids(s, ((8, -2.5, 3.6, 30), (4, 2.5, 4.2, -30)), "shock"); pc(s, (.35, -8.2, 4.2), (.25, -7.3, 4.1), (0, -1.8, 3.45), 39)
def i5(s): f = stand("leo", 0, -1.8, 0); hang(HALL, .95); speaker(s, HALL, .95, 0, 1.4); play(s, f, [(0, "recoil"), (.16, "hair"), (s.len + .3, "hair", dict(tilt=5))]); feel(s, f, (-9, "terrified", "OH")); sweat(s, f, 6); hallkids(s, ((5, -2.2, 2.6, 0), (0, 2.2, 2.8, 0), (3, -3.0, 5.6, 0), (7, 3.0, 5.8, 0)), "shock"); pc(s, (.4, -9.0, 3.8), (.2, -7.8, 3.8), (0, -1.6, 4.2), 38)


ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__ == __name__}
KIND = {k: "class" for k in ALL}; KIND.update(b3="kitchen", e3="kitchen", **{k: "hall" for k in ("e4", "f3", "g1", "g2", "g3", "h1", "i1", "i2", "i3", "i4", "i5")})
import kinetics      # camera life
ALL = kinetics.live(ALL, dict(a1=dict(hit=("on",)), d1=dict(hit=("ring",)), e1=dict(hit=("on",)), h1=dict(snap="freeze"), i4=dict(hit=("drop",)), i5=dict(hit=(.05,))))
SHOW = {}; FINE = {k: [f"Kid{i} {w}" for i in range(10) for w in ("blocked", "cropped", "rarely", "away", "out")] for k in ALL}      # classmates are a crowd
if os.path.exists(HERE + "/words25.json"): W.update(json.load(open(HERE + "/words25.json", encoding="utf-8")))
ALL = voiced(ALL, "25")
