"""test.py KIND : small test scenes -> blend/<KIND>.blend"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H, H + "/kit", H + "/kit/skill/scripts"]
import kit_env; from kit_env import *; import cast_ep4 as C4, cast_kit as CK, act_kit as A, props_kit as K
H = os.path.dirname(os.path.abspath(__file__)); kind = sys.argv[1]; W = 3.0
def rows(n, cols, w=W): return [((i % cols - (cols - 1) / 2) * w, i // cols) for i in range(n)]
if kind == "baby":
    cam, tgt = start((1600, 700)); floor(); w = 2.6; X = [(i - 2) * w for i in range(5)]
    b = C4.baby("B0"); b.root.location = (X[0], 0, 0); C4.limbs(b); b.root.rotation_euler.z = rad(-18)
    c = C4.highchair((X[1], 0, 0), -18, "H1"); b = C4.baby("B1"); C4.sit_baby(b, c); C4.scream(b)
    c = C4.highchair((X[2], 0, 0), 28, "H2"); b = C4.baby("B2"); C4.sit_baby(b, c); C4.scream(b); C4.buzz(b, 1)
    leo = CK.make("leo"); A.place(leo, dict(pos=(X[3] - .3, .9), rot=35)); b = C4.baby("B3"); print("hold", C4.hold_out(leo, b)); leo.show("deadpan"); print(A.check(leo, others=[b.root]))
    b = C4.baby("B4"); C4.fly(b, (X[4], 0, 1.5), (-12, 20, 18)); b = C4.baby("B5"); C4.fly(b, (X[4] + .1, 0, 3.6), (-8, -20, -10), far=True)
    for i in (0, 1): b = C4.baby(f"T{i}"); C4.fly(b, (X[0] + (-.5, .7)[i], 0, 3.6), (0, 0, 0), far=bool(i)); b.root.scale = [v * .28 for v in b.root.scale]; b.root.location = (X[0] + (-.5, .7)[i], 0, 3.4); A.upd()
    aim(cam, tgt, (0, -26, 3.6), (0, 0, 2.1), 36 * 26.5 / 13.4)
elif kind == "people":
    cam, tgt = start((1700, 760)); floor(); N = list(C4.PEOPLE); E_ = ["deadpan", "scroll", "shouting", "angry", "angry", "smile"]
    for (x, _), n, e in zip(rows(6, 6, 2.55), N, E_): f = C4.make(n); A.place(f, dict(pos=(x, 0), rot=-x * 1.5)); f.show(e)
    aim(cam, tgt, (0, -34, 3.4), (0, 0, 2.6), 36 * 34 / 15.8)
if kind == "acts":
    cam, tgt = start((1700, 800)); floor(); X = [-6.3, -2.6, 1.6, 5.9]
    a = C4.make("angry1"); A.place(a, dict(pos=(X[0], 0), rot=-14)); A.pose(a, "point", side="L", target=(X[0] - 1.2, -9, 2.4)); a.show("shouting"); print("check 1", A.check(a))
    b = C4.make("angry2"); A.place(b, dict(pos=(X[1], 0), rot=12)); A.pose(b, "point", side="R", target=(X[1] + 1.6, -9, 2.4)); b.show("shouting"); print("check 2", A.check(b))
    c = C4.make("angry3"); A.place(c, dict(pos=(X[2], 0), rot=8)); p = C4.review_phone(); A.pose(c, "show", prop=p, to=(X[2], -30, 3)); c.show("angry"); print("check 3", A.check(c, [p]))
    d = C4.make("clapper"); A.place(d, dict(pos=(X[3], 0), rot=-20)); C4.slow_clap(d); d.show("proud"); print("check clap", A.check(d))
    aim(cam, tgt, (0, -36, 3.6), (0, 0, 2.6), 36 * 36 / 16.4)
elif kind == "booth":
    cam, tgt = start((1100, 900)); floor(); T = FS.block("tab", (4.6, 2.3, .16), (0, 0, 1.76), R.wood("tabtop", "#8E5836", "#A96C45", .3, .3, "X", .7), None, .07); FS.block("tableg", (.4, .4, 1.66), (0, 0, .85), FS.pmat("tl", "#2A2422", .5, .1), None, .05)
    for x in (-1.35, 1.35): FS.block(f"bench{x}", (2.5, 1.5, .5), (x, 1.75, 1.07), FS.pmat("bs", "#A82A24", .4, .2), None, .1); FS.block(f"bb{x}", (2.5, .35, 2.4), (x, 2.55, 2.1), FS.pmat("bs", "#A82A24", .4, .2), None, .1)
    for w, x in (("dad4", -1.35), ("mum4", 1.35)): f = C4.make(w); A.place(f, dict(pos=(x, 1.62), rot=0, seated=True, seat=1.32, table=T)); p = C4.feed_phone(w); A.pose(f, "read", prop=p, table=T, side="L" if w == "dad4" else "R"); f.show("scroll"); print("check", w, A.check(f, [p], T))
    ch = C4.highchair((3.75, .1, 0), -28); b = C4.baby(); C4.sit_baby(b, ch); C4.scream(b)
    aim(cam, tgt, (.9, -22, 4.6), (.85, .5, 2.6), 36 * 22 / 8.6)
if kind == "close":
    cam, tgt = start((900, 1100)); floor(); FS.block("wall", (30, .3, 14), (0, 4, 5), FS.pmat("wl", "#C9743C", .8, 0), None)
    ch = C4.highchair((-1.0, -.9, 0), 14); b = C4.baby(); C4.sit_baby(b, ch); C4.scream(b)
    a = C4.make("mum4"); A.place(a, dict(pos=(1.05, .9), rot=-14)); p = C4.feed_phone("mum4"); A.pose(a, "read", prop=p, side="R"); a.show("scroll"); d = C4.make("angry1"); A.place(d, dict(pos=(-1.35, 1.7), rot=8)); d.show("shouting")
    aim(cam, tgt, (0, -17, 4.0), (0, .3, 3.05), 36 * 17 / 5.0)
if kind in ("baby", "close"):
    A.upd(); chair = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("H1_" if kind == "baby" else "HCH_")]; bb = bpy.data.objects["B1_root" if kind == "baby" else "BABY_root"]; tr = A.Solid([o for o in chair if "_tray" in o.name or "_rim" in o.name]); rest = A.Solid([o for o in chair if "_tray" not in o.name and "_rim" not in o.name and "_bowl" not in o.name])
    for o in A.meshes(bb): c = A._co(o)[0]; x, y = tr.depth(c)[0], rest.depth(c)[0]; (x > .003 or y > .01) and print("check touch", o.name, "tray", round(x, 3), "chair", round(y, 3), "top", round(float(c[:, 2].max()) - 1.92, 3))
if kind == "hold":
    cam, tgt = start((1700, 760)); floor()
    for x, r, y in ((-4.6, 90, 0), (.9, 55, .4), (4.9, 20, .8)): leo = CK.make("leo", None, f"LEO{r}"); A.place(leo, dict(pos=(x, y), rot=r)); b = C4.baby(f"HB{r}"); print("hold", r, C4.hold_out(leo, b)); leo.show("deadpan"); print("check", A.check(leo))
    aim(cam, tgt, (0, -34, 3.4), (.3, 0, 2.6), 36 * 34 / 15.4)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{H}/blend/{kind}.blend"); print("saved", kind)
