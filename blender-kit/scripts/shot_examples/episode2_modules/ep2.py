import math
"""python ep2.py CLIP[,CLIP] : the Episode 2 cameras in the real room, real poses, approved light -> work/t_<CLIP>.blend"""
from kit_env import *
import props_kit as K, act_kit as A, set_kit as SK, room2 as R2, acts_ep2 as A2, props_ep2 as K2
W_, H_ = 1080, 1920
def V(*a): return Vector(a)
def nolegs(f):
    """seated behind a table: legs would only show as soles under it"""
    for q in f.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
def dim(root, k, skip="none", only=""):
    """a prop's colours times k, for pages and cloth that sit nearer to the light than the faces"""
    for o in [root, *root.children_recursive]:
        for i, sl in enumerate(getattr(o, "material_slots", [])):
            if skip in sl.material.name or only not in sl.material.name: continue
            m = sl.material.copy(); sl.material = m; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b: continue
            q = b.inputs["Base Color"]; b.inputs["Emission Strength"].default_value *= k
            if q.links: v = m.node_tree.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[3].default_value = k; m.node_tree.links.new(q.links[0].from_socket, v.inputs[0]); m.node_tree.links.new(v.outputs[0], q)
            else: q.default_value = tuple(c * k for c in q.default_value[:3]) + (1,)
def cast(): sys.path.append(os.path.join(H, "..", "S2", "skill", "scripts")); import cast_kit as CA; return CA
def run(w):
    w, var = (w.split("_") + [""])[:2]
    cam, tgt = start((W_, H_)); sc = bpy.context.scene; mood = "evening"
    foc = {"2b": (-5.2, 1.0), "5": (4.4, 1.2), "8": (-10.5, 7.6)}.get(w, "booth4_leo")
    S = SK.restaurant(mood=mood, focus=foc); MK, SP, TB = S["marks"], S["spots"], S["tables"]; z = TB["hero"]["z"]; R2.clock(S); R2.clock_set(S, *{"1": (7, 41, 12), "2": (7, 41, 20), "3": (7, 42, 2), "4": (7, 42, 10), "5": (7, 42, 25), "7": (8, 26, 5), "9": (8, 27, 0)}.get(w, (7, 41, 15))); dim(TB["hero"]["obj"], .86)
    def nolaid(n):
        o = TB[n].get("laid")
        if o: [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]
    def fig(cid, mark, turn=0, d=(0, 0), **k):
        f = FE.Figure(cid, cid=cid); f.root.scale = (.86 if cid == "GIRL" else 1,) * 3; m = dict(MK[mark]); m["rot"] += turn; m["pos"] = (m["pos"][0] + d[0], m["pos"][1] + d[1], m["pos"][2])
        t = TB.get({"b": "hero", "t": "table3"}.get(mark[0]) if m["seated"] else None); A.place(f, m, table=t["obj"] if t else None, **k); return f
    def hd(f): bpy.context.view_layer.update(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
    def desk(leo, ink, hunch=10, book=(1.22, .05), brot=168, psc=1.0):
        nb = K.get("notebook", ink=ink); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= psc; A.pose(leo, "write", prop=pc, page=nb, table=TB["hero"]["obj"], hunch=hunch)
        A.pose(leo, "write", prop=pc, page=nb, table=TB["hero"]["obj"], keep=True, target=K.ink_pos(nb, ink), hunch=hunch)
        tb = K.get("textbook", loc=(*book, z + .003), rot=brot); tb.scale = (.8,) * 3; dim(tb, .74); dim(nb, .84); return nb, pc
    def shot(c, at, lens, subj, focus=None, fst=.75, near=1.6, keep=(), off=(), face=None, **k):
        for q in off:      # lanterns or the shop sign that would sit under the panel or on a head
            g = S["signs"]["name"]["obj"].parent if q == "name" else S["lanterns"][q]; [setattr(o, "visible_camera", False) for o in [g, *g.children_recursive] if o.type != "LIGHT"]
        c, at = V(*c), V(*at); cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; h = [hd(f) for f in subj] or [V(*face)]; fo = bpy.data.objects.new("focus", None); fo.location = focus or h[0]; sc.collection.objects.link(fo)
        d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst; SK.light(S, c, sum(h, V(0, 0, 0)) / len(h), **k); print(w, "hidden", SK.clear_view(S, [c], h, near=near, keep=keep), "heads", [tuple(round(q, 1) for q in p) for p in h], flush=True)
    def cup(x, y, zz=None, s=.8, steam=True, **k):
        o = K.get("cup", loc=(x, y, (zz or z) + .003), s=s, **k)
        if steam: K.get("steam", loc=(x, y + .02, (zz or z) + .34), w=.5, h=.8)
        return o
    HT = TB["hero"]["obj"]; ED = 2.79      # top of the divider behind the booth
    def seat(turn=0, d=(0, 0), expr="flat", pose="typing", lift=(0, 0), page=0, lap=0, **pk):      # Leo at the laptop
        leo = fig("TEEN", "booth4_leo", turn, d); lp = K.get("essay_laptop", s=.88, pages=(K2.ESSAY + K2.MORE[0], K2.ESSAY + K2.MORE[0] + K2.MORE[1])); K2.page_set(lp, page)
        A.pose(leo, "typing", prop=lp, table=HT, keep=False, lift=lift, lap=lap)
        if pose != "typing": A.pose(leo, pose, table=HT, **pk)
        nolegs(leo); A.expr(leo, expr); return leo, lp
    def behind(x, rise, look, expr="flat", talk=False, **k):      # Mom at the divider
        mom = fig("MOM", "booth4_side"); A.place(mom, dict(pos=(x, 4.2, 0), rot=0, seated=False)); A.pose(mom, "over_edge", edge=(x, 3.34, ED), normal=(0, -1, 0), rise=rise, look=look, **k); A.expr(mom, expr, talk); return mom
    if w == "1":
        leo, lp = seat(-14, (.0, -.1), lift=(.10, 0), lap=-26); mom = behind(-2.45, .95, hd(leo), "flat", False, lean_=20, forearms=True, gap=.58); shot((-1.9, -8.1, 4.8), (-1.28, 2.2, 3.60), 34, [leo, mom], fst=1.1)
    if w == "2":
        leo, lp = seat(-14, (-.10, -.1)); A.pose(leo, "polite", side="L"); A.expr(leo, "worried", True); A.look_at(leo, (-2.6, -4.5, 4.9), body_=0); shot((-1.9, -6.0, 4.5), (-.36, 2.0, 3.72), 41, [leo], key=270)
    if w == "2b":
        mom = fig("MOM", "booth4_leo"); A.place(mom, dict(pos=(-5.3, 1.1, 0), rot=52, seated=False)); A.pose(mom, "stand"); A.expr(mom, "smile"); [K2.menu_dish(o) for o in list(bpy.data.objects) if "menu_img" in o.name]; shot((-.6, -3.6, 4.1), (-6.3, 1.9, 3.55), 42, [mom], off=("name",), key=207, fill=458)
    if w == "3a":
        c = S["clock"]["obj"].location; R2.clock_set(S, 7, 42, 0); shot((1.5, -.4, 4.0), (c.x - .12, c.y, c.z + .02), 60, [], focus=c, fst=1.4, face=c)
    if w == "3":
        leo, lp = seat(-8, (-.05, -.1), "worried", "startled", away=V(-1.6, 2.8, 3.4)); mom = fig("MOM", "booth4_side"); A.place(mom, dict(pos=(-1.75, 4.2, 0), rot=0, seated=False)); A.pose(mom, "over_edge", edge=(-1.72, 2.98, ED), normal=(0, -1, 0), rise=.45, lean_=30, roll=10, hands="", look=hd(leo)); A.expr(mom, "angry", True)
        A.look_at(leo, hd(mom), body_=0, max_yaw=46); shot((-1.7, -6.5, 4.3), (-.14, 2.6, 3.62), 31.5, [leo, mom], fst=1.1)
    if w == "4":
        leo, lp = seat(-6, (-.35, -.1), "worried", "head_grip", look=V(.2, .3, 2.6)); mom = fig("MOM", "booth4_side", 40, (.24, .55)); sp = K.get("sponge"); A.pose(mom, "hips_with", prop=sp, side="L", glare=hd(leo)); A.look_at(mom, hd(leo), body_=0, max_yaw=24, down=5); K2.drip_level(sp); A.expr(mom, "angry", True); shot((-1.1, -9.9, 4.5), (1.71, 2.0, 3.62), 29, [leo, mom], fst=1.1)
    if w == "5":
        gp = fig("GRANDPA", "booth4_leo"); A.place(gp, dict(pos=(4.40, 2.55, SK.SEAT), rot=0, seated=True, seat=SK.SEAT), table=TB["table4"]["obj"]); nolaid("table4"); [setattr(q, "hide_render", True) for q in [S["chairs"]["4s"], *S["chairs"]["4s"].children_recursive]]; A.pose(gp, "sip", prop=K.get("cup", s=.92), grip_z=.11, tip=26, back=30, turn=12, aside=.14); A.expr(gp, "flat")
        leo, lp = seat(14, (-.1, -.1), expr="worried"); A.look_at(leo, hd(gp), body_=0, max_yaw=50); shot((9.5, -6.0, 4.3), (2.80, 2.3, 3.7), 35.5, [gp, leo], focus=hd(gp), fst=.9, key=285, off=("lan1",))
    if w == "6":
        R2.sink(S); X = R2.KX; leo = fig("TEEN", "sink", 0, (0, .30)); A.pose(leo, "scrub", prop=K.get("plate", food=None, r=.62), sponge=K.get("sponge", s=1.25), phase=.0); cast().express(leo, "manic"); [dim(leo.arms[q], .86, only="skin") for q in "RL"]
        K.get("foam", loc=(X, -.2, 1.99), w=2.15, d=.80, h=.30); K.get("water", loc=(X - .86, -.2, 1.98), h=.93); [K.get("bubbles", loc=(X + dx, -.3, 2.3), box=(1.5, 1.5, 3.0), count=60, size=(.05, .22), seed=q) for dx, q in ((-1.75, 4), (1.75, 9))]; K.get("bubbles", loc=(X, -.3, 2.2), box=(2.0, .8, .55), count=16, size=(.03, .09), seed=6); K.get("plate_stack", loc=(X + 1.95, -.2, 2.163), count=34); K.get("plate_stack", loc=(X + 3.1, .05, 2.163), count=22, seed=3); wk = K.get("wok_stack", loc=(X - 1.98, -.30, 2.163)); wk.scale = (.70,) * 3
        leo.head.rotation_euler.x = math.radians(2); A.upd(); K.get("bubbles", loc=(X + .25, -4.2, 3.6), box=(2.0, .9, 2.8), count=16, size=(.05, .13), seed=12); shot((X + .5, -6.7, 4.75), (X - .06, .7, 3.40), 34.5, [leo], fst=1.2, key=480)
    if w == "7":
        leo, lp = seat(-14, (-.05, -.1), page=1, lap=-28); A.look_at(leo, (-1.6, -6, 4.2), body_=0); A.expr(leo, "blink"); shot((-1.5, -6.9, 4.45), (.10, 2.3, 3.85), 40, [leo], key=282)
    if w == "8":
        R2.doorway(S); mom = fig("MOM", "door_peek"); c = (-7.6, 8.5, 4.1); print("PEEK", A.pose(mom, "peek", edge=(-14.2, 10.38, 0), into=(0, -1, 0), normal=(1, 0, 0), prop=K.get("trash_bag", s=1.2), look=V(*c))); A.expr(mom, "flat", True); shot(c, (-14.0, 9.35, 3.22), 36, [mom], key=430, fill=530)
    if w == "9":
        leo, lp = seat(0, (-.45, -.1), page=1); c = (-.35, -5.6, 5.05); A.look_at(leo, c, body_=0); A.expr(leo, "flat"); shot(c, (-.12, 2.4, 3.92), 41, [leo], fst=1.2, key=250)
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "work", f"t_{w}{var and chr(95) + var}.blend"), compress=False)
if __name__ == "__main__":
    for w in sys.argv[1].split(","): run(w)
