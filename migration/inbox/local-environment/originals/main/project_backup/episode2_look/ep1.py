"""python ep.py CLIP[,CLIP] : the Episode 1 cameras in the real room, real poses, approved light -> work/t_<CLIP>.blend"""
from kit_env import *
import props_kit as K, act_kit as A, set_kit as SK
W_, H_ = 1080, 1920
def V(*a): return Vector(a)
def nolegs(f):
    """seated behind a table: legs would only show as soles under it"""
    for q in f.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
FIG = []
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
    cam, tgt = start((W_, H_)); sc = bpy.context.scene; mood = {"1": "day", "2": "day", "3": "rush", "4": "rush", "5": "rush"}.get(w[0], "closed")
    foc = {"3": "door_line_1", "3b": "counter_staff", "4a": "table3_grandpa", "4b": "counter_staff", "4c": "booth4_leo", "5": "counter_phone"}.get(w, "booth4_leo")
    S = SK.restaurant(mood=mood, focus=foc); MK, SP, TB = S["marks"], S["spots"], S["tables"]; z = TB["hero"]["z"]
    def nolaid(n):
        o = TB[n].get("laid")
        if o: [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]
    def fig(cid, mark, turn=0, d=(0, 0), **k):
        f = FE.Figure(cid, cid=cid); FIG.append(f); f.root.scale = (.86 if cid == "GIRL" else 1,) * 3; m = dict(MK[mark]); m["rot"] += turn; m["pos"] = (m["pos"][0] + d[0], m["pos"][1] + d[1], m["pos"][2])
        t = TB.get({"b": "hero", "t": "table3"}.get(mark[0]) if m["seated"] else None); A.place(f, m, table=t["obj"] if t else None, **k); return f
    def hd(f): bpy.context.view_layer.update(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
    def desk(leo, ink, hunch=10, book=(1.22, .05), brot=168, psc=1.0):
        nb = K.get("notebook", ink=ink); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= psc; A.pose(leo, "write", prop=pc, page=nb, table=TB["hero"]["obj"], hunch=hunch)
        A.pose(leo, "write", prop=pc, page=nb, table=TB["hero"]["obj"], keep=True, target=K.ink_pos(nb, ink), hunch=hunch)
        tb = K.get("textbook", loc=(*book, z + .003), rot=brot); tb.scale = (.8,) * 3; dim(tb, .74); dim(nb, .84); return nb, pc
    def shot(c, at, lens, subj, focus=None, fst=.75, near=1.6, keep=(), off=(), **k):
        for q in off:      # lanterns or the shop sign that would sit under the panel or on a head
            g = S["signs"]["name"]["obj"].parent if q == "name" else S["lanterns"][q]; [setattr(o, "visible_camera", False) for o in [g, *g.children_recursive] if o.type != "LIGHT"]
        c, at = V(*c), V(*at); cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; h = [hd(f) for f in subj]; fo = bpy.data.objects.new("focus", None); fo.location = focus or h[0]; sc.collection.objects.link(fo)
        d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst; SK.light(S, c, sum(h, V(0, 0, 0)) / len(h), **k); print(w, "hidden", SK.clear_view(S, [c], h, near=near, keep=keep), "heads", [tuple(round(q, 1) for q in p) for p in h], flush=True)
    def cup(x, y, zz=None, s=.8, steam=True, **k):
        o = K.get("cup", loc=(x, y, (zz or z) + .003), s=s, **k)
        if steam: K.get("steam", loc=(x, y + .02, (zz or z) + .34), w=.5, h=.8)
        return o
    if w == "1":
        leo = fig("TEEN", "booth4_leo", -16, (.12, -.10)); desk(leo, .45, 10, (.74, -.52), 160); [dim(leo.arms[q], .84, only="skin") for q in "RL"]; nolegs(leo); A.expr(leo, "smirk"); cup(-.98, -.10); shot((-.95, -7.7, 4.05), (.30, 2.2, 3.84), 44, [leo], key=530)
    if w == "2":
        leo = fig("TEEN", "booth4_leo", 26, (-.25, -.10)); nb, pc = desk(leo, .3, 10, (1.02, -.72), 38, 1.35); nolegs(leo); A.expr(leo, "flat"); cup(-.85, -.75); shot((2.9, -5.5, 4.35), (.42, 1.0, 3.62), 39, [leo], fst=1.0, key=500, tint=(1.06, .95, .76))
    if w == "3b":
        mom = fig("MOM", "counter_staff", -26); A.pose(mom, "point", side="R", target=V(0, 2.4, 2.9), stretch=.86, cross=True); A.look_at(mom, V(-3.5, -1.2, 3.8), body_=0); A.expr(mom, "angry", True); dim(mom.arms["R"], .62, "skin"); shot((-5.6, -1.0, 3.7), (-11.6, 1.75, 3.95), 44, [mom], key=215, fill=660, off=("lan11", "name"))
    if w == "4a":
        nolaid("table3"); T = TB["table3"]; gp = fig("GRANDPA", "table3_grandpa", 12); leo = fig("TEEN", "table3_side"); c = K.get("cup", fill=None, loc=(T["pos"][0] + .25, T["pos"][1] + .55, T["z"] + .003)); A.pose(leo, "pour", prop=K.get("teapot"), cup=c, table=T["obj"]); A.expr(leo, "worried")
        A.pose(gp, "arms_on_table", table=T["obj"], hands="L", wide=1.0); A.look_at(gp, c); A.expr(gp, "smile"); shot((-2.75, -9.5, 4.1), (-6.45, -2.7, 3.72), 33.8, [leo, gp], key=250, fill=760, off=("lan12",))
    if w == "4b":
        leo = fig("TEEN", "counter_staff"); sys.path.append(os.path.join(H, "..", "S2", "skill", "scripts")); import cast_kit as CA; cu = CA.make("customer4"); A.place(cu, dict(MK["counter_customer"])); b = K.get("takeout_bag", s=1.15); A.pose(leo, "hand_over", prop=b, other=cu, move=False, at=2.45)
        A.look_at(leo, (-8.0, .2, 3.7), body_=0); A.expr(leo, "worried"); shot((-6.0, -5.7, 4.4), (-10.45, 1.4, 3.4), 37, [leo], fst=1.1, off=("lan12", "lan11"))
    if w == "4c":
        leo = fig("TEEN", "booth4_leo"); nb = K.get("notebook", ink=.3, loc=(.25, .0, z + .003), rot=112); nb.scale = (.95,) * 3; dim(nb, .74); dim(TB["hero"]["obj"], .78); pc = K.get("pen", kind="pencil", loc=(.75, -.62, z + .06)); pc.scale *= 1.35; pc.rotation_euler = (rad(90), 0, rad(70)); cup(-.75, .75); A.place(leo, dict(pos=(-5.0, -.55, 0), rot=78)); 
        A.pose(leo, "holds", prop=K.get("takeout_bag"), hand="both", at="chest"); A.look_at(leo, nb); A.expr(leo, "worried"); shot((3.3, .35, 3.75), (-1.6, -.25, 2.75), 40, [leo], focus=nb.location + V(.2, 0, .05), fst=.8)
    if w == "5":
        leo = fig("TEEN", "counter_phone", -16); p = SP["printer"]; K.get("receipt_printer", loc=p, rot=90, length=20, drop=p[2], edge=.50, first=16); K.get("receipt_curl", loc=(-10.70, .03, p[2] + .002), rot=90, length=.55, w=.34, r=.10, first=12); ph = K.get("handset", s=1.18); A.pose(leo, "phone_call", prop=ph, side="R", front=.7, **eval(os.environ.get("PH", "dict(out=22,only=None)"))); A.look_at(leo, (p[0] + 3.5, p[1] - .6, p[2] + .5), amount=.5, body_=0); cast().express(leo, "manic"); dim(leo.arms["R"], .84, only="skin")
        q = SP["counter_phone"]; dp = K.get("desk_phone", lifted=True, loc=q, rot=-90); A.upd(); K.cord("cord", dp.matrix_world @ Vector(dp["cord"]), ph.matrix_world @ Vector(ph["cord"]), sag=.18); shot((-5.1, -1.9, 3.5), (-11.4, .12, 3.25), 42, [leo], off=("lan11", "name"))
    if w == "6":
        leo = fig("TEEN", "booth4_leo", 0, (.1, 0)); nb = K.get("notebook", ink=.7, loc=(.12, .25, z + .003), rot=176); nb.scale = (.8,) * 3; nolegs(leo); A.pose(leo, "arms_on_table", table=TB["hero"]["obj"]); gm = fig("GRANDMA", "booth4_side", 14, (-.12, 0)); pl = K.get("plate", loc=(1.3, -.75, z + .003), rot=-90); pl.scale = (.8,) * 3; A.pose(gm, "slide", prop=pl, table=TB["hero"]["obj"]); A.expr(gm, "smile"); K.get("steam", loc=(1.20, -1.0, z + .10), w=.85, h=1.15, a=.42); c = (.1, -10.6, 4.3)
        me = fig("GIRL", "booth4_left", -42, (.42, -.35)); A.pose(me, "hold_up", prop=K.get("spelling_test", foot=.26), to=c); A.expr(me, "grin"); A.look_at(leo, pl); A.expr(leo, "half"); shot(c, (.43, 1.4, 3.62), 36, [leo, gm, me], fst=1.1)
    if w == "7":
        leo = fig("TEEN", "booth4_leo", -20, (.55, -.12)); nb = K.get("notebook", ink=1.0, loc=(.22, .22, z + .003), rot=172); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= 1.35; A.pose(leo, "arms_on_table", table=TB["hero"]["obj"], kind=dict(R="flat", L="slab"), wide=1.42, angle=-.2); K.lay(pc, (.42, .16, z + .10), 200)
        A.look_at(leo, (-1.6, 3.3, 5.3), body_=0, max_yaw=36, up=18); cast().show(leo, "smile", gaze=(-8, 6)); cup(-1.05, -.35); shot((-1.0, -6.4, 3.95), (.1, 2.4, 4.05), 38, [leo])
    if w == "8":
        gp = fig("GRANDPA", "booth4_wall"); A.pose(gp, "pin_up", prop=K.get("note"), at=SP["sign"]); A.place(gp, dict(pos=(2.30, 1.75, 0), rot=-38)); A.pose(gp, "drink", prop=K.get("cup", s=1.16), side="R", tip=14); cast().express(gp, "sipping"); shot((-.2, -6.7, 4.1), (1.2, 2.9, 4.1), 36.5, [gp], key=460)
    if w == "9":
        leo = fig("TEEN", "booth4_leo", 4, (-.75, -.45)); A.pose(leo, "arms_on_table", table=TB["hero"]["obj"], wide=1.0, angle=-.3); c = (.45, -6.4, 5.75); A.look_at(leo, c, body_=0); A.expr(leo, "flat"); n = K.get("note"); s = SP["sign"]; n.location = (s[0], s[1], s[2] - .43); nb = K.get("notebook", ink=1.0, loc=(1.0, -.25, z + .003), rot=160); nb.scale = (.8,) * 3; dim(nb, .85); shot(c, (-.12, 2.4, 3.95), 39, [leo], fst=1.3, key=470)
    for f in FIG: print("CHECK", w, f.name, round(A.M(f).w, 3), A.check(f, table=getattr(f, "_table", None)))
    w += os.environ.get("SUF", ""); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "work", f"t_{w}.blend"), compress=False)
if __name__ == "__main__":
    for w in sys.argv[1].split(","): run(w)
