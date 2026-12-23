"""stage.py VIEW[,VIEW] : test pictures of the places -> work/t_<VIEW>.blend. Reads E2 (room, figures, textures); writes only here"""
import sys, os
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); E2 = os.path.normpath(os.path.join(H, "..", "..", "E2")); CAST = "cast" in "".join(sys.argv[1:]); C = os.path.join(H, "work", "castcopy")
sys.path[:0] = [C, C + "/kit", C + "/kit/skill/scripts", E2] if CAST else [E2, os.path.join(E2, "skill", "scripts")]
from kit_env import *
H = os.path.dirname(os.path.abspath(__file__))      # kit_env brings its own H (E2): never write there
import props_kit as K, act_kit as A, set_kit as SK
K.OUT = os.path.join(H, "tex"); sys.path.insert(0, H); import places_ep4 as PL
V = lambda *a: Vector(a); INSIDE = dict(b2="ep4", b2leo="b4", doorin="door", dooropen="door", waves="booth4_leo", polred="booth4_leo", polblue="booth4_leo", polwin="aisle_south")


def run(w):
    cam, tgt = start((1080, 1920)); sc = bpy.context.scene; fo = bpy.data.objects.new("focus", None); sc.collection.objects.link(fo)
    def shoot(c, at, lens, focus=None, fst=1.2):
        cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; cam.data.clip_end = 2000; fo.location = focus or at; d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst
    def cd(d, **k): shoot(V(*d["eye"]), V(*d["at"]), d["lens"], **k)
    if w in ("sky", "space", "sun"):
        for o in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
        if w == "sky": K_ = PL.sky(); PL.sky_light(); T = PL.trail(K_["path"], .13); PL.trail_at(T, .62, .55); cd(K_["cam"], fst=8)
        else:
            G = PL.space(); PL.space_light(); T = PL.trail(G["path"], .13); PL.trail_at(T, .80 if w == "space" else 1, .8); c = G["cam"]
            if w == "sun": p = V(*G["hit"]); PL.ting(p + V(0, -1.2, 0), 2.2); shoot(p + V(-2.5, -19, -2.2), p + V(.4, 0, .4), 40, fst=20)
            else: cd(c, fst=20)
    else:
        PL.night_windows(); foc = dict(b2=(10.5, .8), b2cast=(10.5, .8), b2rings=(10.5, .8), b2leo=(6, .8), doorin=(-6.7, -9.5), dooropen=(-6.7, -9.5), polwin=(1.5, -8)).get(w, "booth4_leo"); S = SK.restaurant(mood="evening", focus=foc); MK, TB = S["marks"], S["tables"]
        def fig(cid, m, **k):
            f = FE.Figure(cid, cid=cid); f.root.scale = (.86 if cid == "GIRL" else 1,) * 3; m = MK[m] if isinstance(m, str) else m; A.place(f, m, **k); return f
        def hd(f): bpy.context.view_layer.update(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
        def leo4(expr="flat", pose=True):
            leo = fig("TEEN", dict(MK["booth4_leo"], rot=-8), table=TB["hero"]["obj"]); A.pose(leo, "arms_on_table", table=TB["hero"]["obj"]); A.expr(leo, expr)
            for q in leo.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
            return leo
        keep = ()
        if w == "b2cast":
            import cast_ep4 as C4; B = PL.booth_two(S); T_ = TB["e2"]["obj"]; h = []
            for n_, m_ in (("mum4", "parent_a"), ("dad4", "parent_b")):
                f = C4.make(n_); A.place(f, B["marks"][m_], table=T_); p = C4.feed_phone(n_); sd = "R" if n_ == "dad4" else "L"; A.hang(f, A.M(f), "L"); A.hang(f, A.M(f), "R"); A._hold(f, p, sd, "chest", face="in", tilt=18, table=T_, dz=.42); A.look_at(f, p, .8, body_=0); f.show("scroll"); h.append(hd(f)); print("CHECK", n_, A.check(f, [p], T_))
            m_ = B["marks"]["highchair"]; ch = C4.highchair(m_["pos"], m_["rot"]); b = C4.baby(); C4.sit_baby(b, ch); C4.scream(b); h.append(hd(b)); c = B["cam"]; cd(c, focus=h[-1]); W = PL.waves(h[-1] + V(-.2, 0, -.1), V(*c["eye"]) + V(0, .3, -.6), "rings", n=4, every=.24, r0=.55, grow=.20, thick=.05); PL.waves_at(W, .86)
        elif w in ("b2", "b2leo"):
            B = PL.booth_two(S); a = fig("MOM", B["marks"]["parent_a"], table=TB["e2"]["obj"]); b = fig("GRANDPA", B["marks"]["parent_b"], table=TB["e2"]["obj"]); [A.pose(f, "arms_on_table", table=TB["e2"]["obj"]) for f in (a, b)]; c = B["cam"] if w == "b2" else B["over_leo"]; h = [hd(a), hd(b)]; cd(c, focus=V(*B["focus"]))
        elif w in ("doorin", "dooropen"):
            D = PL.front_door(S); PL.outside(S); PL.door_open(S, 0 if w == "doorin" else 78); PL.bell_ring(D, 0 if w == "doorin" else 24); c = D["cam"]; h = [V(-6.7, -11, 3.6)]; cd(c, focus=V(-6.7, -12.4, 3), fst=2)
            if w == "dooropen": leo = fig("TEEN", "ep4_out_door"); leo.root.rotation_euler.z = rad(158); h = [hd(leo)]
        elif w in ("front", "hero", "outdoor"):
            D = PL.front_door(S); X = PL.outside(S); PL.door_open(S, 0 if w == "front" else 62); c = X["cams"][dict(outdoor="door", front="wide").get(w, w)]; leo = fig("TEEN", dict(front="ep4_out_door", outdoor="ep4_out_door").get(w, "ep4_punt")); A.expr(leo, "flat")
            if w == "hero": leo.root.rotation_euler.z = rad(75); leo.legs["R"].rotation_euler.x = rad(-52); leo.legs["L"].rotation_euler.x = rad(8); A.expr(leo, "smirk")
            h = [hd(leo)]; cd(c, focus=h[0], fst=2.2)
        elif w == "waves":
            leo = leo4("shock"); c = dict(eye=(-1.0, -7.7, 4.15), at=(.45, 2.2, 3.55), lens=44); h = [hd(leo)]; cd(c, focus=h[0]); W = PL.waves((6.0, 2.9, 3.2), (-6.0, 2.9, 3.4)); PL.waves_at(W, 1.0); cp = K.get("cup", loc=(-.95, -.35, TB["hero"]["z"] + .10), s=.8); cp.rotation_euler.y = rad(11)
        elif w.startswith("pol"):
            P = PL.police(S); PL.police_at(P, .25 / 1.2 if w != "polblue" else .75 / 1.2)
            if w == "polwin": PL.outside(S); PL.police_at(P, .12); leo = None; c = dict(eye=(1.3, -4.6, 5.7), at=(1.9, -13, 3.55), lens=40); h = [V(1.9, -9, 3.6)]; cd(c, focus=V(1.9, -13, 4), fst=2)
            else: leo = leo4("flat"); c = dict(eye=(-.95, -7.7, 4.05), at=(.36, 2.2, 3.62), lens=46); h = [hd(leo)]; cd(c, focus=h[0])
        elif w.startswith("crack"):
            q = float(w[5:]); z = TB["hero"]["z"]; C = PL.crack_cup(loc=(.1, -.35, z + .002), s=.95, face=-90 + 12); PL.crack_at(C, *((.38, 0), (1, 0), (1, 1))[int(q)]); c = dict(eye=(-.55, -4.1, 3.25), at=(.12, -.3, 2.13), lens=68); h = [V(.1, -.3, 2.6)]; cd(c, focus=V(.1, -.62, 2.2), fst=1.4)
        eye = c["eye"]; mid = sum(h, V(0, 0, 0)) / len(h)
        if w in ("front", "hero", "outdoor", "dooropen"): PL.night_light(S, eye, mid) if w != "dooropen" else SK.light(S, eye, mid, **PL.rig(S, "door"))
        else: SK.light(S, eye, mid, **(dict(key=230, fill=300) if w.startswith("pol") else dict(key=330, fill=420) if w.startswith("crack") else PL.rig(S, "booth_two") if w[:2] == "b2" else PL.rig(S, "booth_four")))
        if w not in ("front", "hero", "outdoor"): print(w, "hidden", SK.clear_view(S, [eye], h, near=1.4, keep=keep))
        else: [setattr(o, "visible_camera", False) for q in S["walls"]["s"].g.children for o in [q] if q.name.startswith(("wall_s_paint",))]
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "work", f"t_{w}.blend"), compress=True); print("BUILT", w, flush=True)
if __name__ == "__main__":
    for w in sys.argv[1].split(","): run(w)
