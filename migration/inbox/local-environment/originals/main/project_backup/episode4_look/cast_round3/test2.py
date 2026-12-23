"""test2.py KIND : second round of small test scenes -> blend/<KIND>.blend"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H, H + "/kit", H + "/kit/skill/scripts"]
import kit_env; from kit_env import *; import numpy as np, cast_ep4 as C4, cast_kit as CK, act_kit as A, props_kit as K
H = os.path.dirname(os.path.abspath(__file__)); kind = sys.argv[1]; Vc = lambda *a: Vector(a)
def fam(cid, n=None): f = FE.Figure(n or cid, cid=cid); f.show_ = lambda e, **k: C4.show(f, e, **k); return f      # exactly as Episode 3 builds them
def tab(): FS.block("tableg", (.4, .4, 1.66), (0, 0, .85), FS.pmat("tl", "#2A2422", .5, .1), None, .05); return FS.block("tab", (4.6, 2.3, .16), (0, 0, 1.76), R.wood("tabtop", "#8E5836", "#A96C45", .3, .3, "X", .7), None, .07)
if kind == "chairtop":
    cam, tgt = start((1100, 900)); floor(); C4.highchair((-1.0, 0, 0), 24, "H1"); c = C4.highchair((1.25, 0, 0), -20, "H2"); b = C4.baby("B2"); C4.sit_baby(b, c); C4.scream(b)
    aim(cam, tgt, (0, -8, 8.4), (.1, 0, 2.5), 36 * 9.9 / 4.4)
elif kind == "stun":
    cam, tgt = start((1700, 640)); floor()
    for i, n in enumerate(("angry1", "angry2", "angry3", "clapper")): f = C4.make(n); A.place(f, dict(pos=((i - 1.5) * 3.1, 0), rot=0)); f.show("stunned")
    aim(cam, tgt, (0, -40, 4.4), (0, 0, 4.0), 36 * 40 / 13)
elif kind == "faces2":
    cam, tgt = start((1700, 560)); floor()
    for i, e in enumerate(("disbelief", "for_yale", "satisfied", "uhoh", "flat")): f = fam("TEEN", f"L{i}"); A.place(f, dict(pos=((i - 2) * 2.7, 0), rot=0)); f.show_(e)
    aim(cam, tgt, (0, -40, 4.6), (0, 0, 4.35), 36 * 40 / 13.4)
elif kind == "scoop":
    cam, tgt = start((1800, 800)); floor(); C4._path = 1
    for i, u in enumerate((0., 1., 2.)): ch = C4.highchair(((i - 1) * 5.2 + .8, 0, 0), -58, f"H{i}"); b = C4.baby(f"B{i}"); f = fam("TEEN", f"L{i}"); f.show_("serene"); print("hold", u, C4.scoop(f, b, ch, u)); print("check", A.check(f))
    w = [(round(u, 2), C4.scoop(f, b, ch, u)) for u in np.linspace(0, 2, 21)]; [print("path", *q) for q in w]; C4.scoop(f, b, ch, 2.)
    aim(cam, tgt, (0, -40, 5.4), (0, 0, 2.7), 36 * 40 / 16.4)
elif kind == "kick":
    cam, tgt = start((1700, 760)); floor()
    for i, (x, t, r) in enumerate(((-4.6, 0., 90), (.6, 1., 90), (5.4, 1., 35))): b = C4.baby(f"B{i}"); f = fam("TEEN", f"L{i}"); f.show_("serene"); A.place(f, dict(pos=(x, 0), rot=r)); print("hold", t, C4.door_kick(f, b, t)); print("check", A.check(f))
    aim(cam, tgt, (0, -34, 3.6), (.3, 0, 2.6), 36 * 34 / 15.4)
elif kind == "punt":
    cam, tgt = start((1800, 900)); floor()
    for i, p in enumerate(("ready", "drop", "contact", "follow")): b = C4.baby(f"B{i}"); f = fam("TEEN", f"L{i}"); f.show_("serene" if i == 0 else "for_yale"); A.place(f, dict(pos=((i - 1.9) * 5.0, 0), rot=75)); print("hold", p, C4.punt(f, b, p)); print("check", A.check(f))
    aim(cam, tgt, (0, -46, 5), (.9, 0, 4.3), 36 * 46 / 24)
elif kind == "book":
    cam, tgt = start((1700, 620)); floor(); tab(); 
    for i, (x, t) in enumerate(((-3.6, 0.), (-.95, .45), (1.35, 1.), )): C4.physics_book(f"P{i}", ((x + 1.6) * .8, -.1, 1.842), 0, t, .8)
    bpy.data.objects["tab"].scale.x = 1.4; aim(cam, tgt, (.1, -7, 6.2), (.1, 0, 2.0), 36 * 8.2 / 5.6)
elif kind == "study":
    cam, tgt = start((900, 1100)); floor(); T = tab(); f = fam("TEEN"); A.place(f, dict(pos=(0, 1.62), rot=0, seated=True, seat=1.32, table=T)); bk = C4.physics_book("P", (0, .1, 1.842), 180, 0, .8); print("hold study", C4.study(f, bk, T)); f.show_("serene"); print("check", A.check(f, [bk], T)); aim(cam, tgt, (.6, -15, 5.6), (0, .6, 2.9), 36 * 16 / 5.6)
elif kind == "shutting":
    cam, tgt = start((1800, 800)); floor()
    for i, t in enumerate((.2, .6, 1.)):
        x = (i - 1) * 5.0; T = FS.block(f"tab{i}", (4.4, 2.3, .16), (x, 0, 1.76), R.wood("tabtop", "#8E5836", "#A96C45", .3, .3, "X", .7), None, .07); f = fam("TEEN", f"L{i}"); A.place(f, dict(pos=(x, 1.62), rot=0, seated=True, seat=1.32, table=T)); bk = C4.physics_book(f"P{i}", (x, .1, 1.842), 180, 0, .8); print("hold close", t, C4.close_book(f, bk, T, t)); f.show_("serene"); print("check", A.check(f, [], T))
    aim(cam, tgt, (0, -34, 8.6), (0, .6, 2.9), 36 * 35 / 15.4)
elif kind == "elders":
    cam, tgt = start((1700, 900)); floor(); FS.block("post", (2.4, .4, 7), (-6.2, 0, 3.5), FS.pmat("wl", "#8A3A26", .7, 0), None, .03); m = fam("MOM"); m.root.rotation_euler = (0, 0, 0); print("hold lean", C4.lean_out(m, (-5.0, -.2, 0), "R", Vc(4, -3.2, 2.6))); m.show_("angry"); print("check mom", A.check(m))
    T = tab(); T.location.x = 2.6; bpy.data.objects["tableg"].location.x = 2.6
    g = fam("GRANDPA"); A.place(g, dict(pos=(2.6, 1.62), rot=0, seated=True, seat=1.32, table=T)); cup = K.get("cup", loc=(2.3, .2, 1.845), id="CUP", s=.8); print("hold slide", C4.tea_slide(g, cup, T, (2.45, -.45, 1.845), 1.0, (2.55, .0, 1.845))); C4.nod(g, .45); g.show_("proud"); print("check gp", A.check(g, [cup], T))
    aim(cam, tgt, (0, -30, 4.2), (-1.0, 0, 2.9), 36 * 30 / 13)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{H}/blend/{kind}.blend"); print("saved", kind)
