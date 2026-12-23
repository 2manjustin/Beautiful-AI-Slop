"""python ep.py CLIP[,CLIP] : the Episode 1 cameras in the real room, real poses, approved light -> work/t_<CLIP>.blend"""
from kit_env import *
import props_kit as K, act_kit as A, set_kit as SK
W_, H_ = 1080, 1920
FIG = []
def V(*a): return Vector(a)
def nolegs(f):
    """seated behind a table: legs would only show as soles under it"""
    for q in f.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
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
    def desk(leo, ink, hunch=10, book=(1.22, .05), brot=168):
        nb = K.get("notebook", ink=ink); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); A.pose(leo, "write", prop=pc, page=nb, table=TB["hero"]["obj"], hunch=hunch)
        A.pose(leo, "write", prop=pc, page=nb, table=TB["hero"]["obj"], keep=True, target=K.ink_pos(nb, ink), hunch=hunch)
        tb = K.get("textbook", loc=(*book, z + .003), rot=brot); tb.scale = (.8,) * 3; return nb, pc
    def shot(c, at, lens, subj, focus=None, fst=.75, near=1.6, keep=(), **k):
        c, at = V(*c), V(*at); cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; h = [hd(f) for f in subj]; fo = bpy.data.objects.new("focus", None); fo.location = focus or h[0]; sc.collection.objects.link(fo)
        d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = fst; SK.light(S, c, sum(h, V(0, 0, 0)) / len(h), **k); print(w, "hidden", SK.clear_view(S, [c], h, near=near, keep=keep), "heads", [tuple(round(q, 1) for q in p) for p in h], flush=True)
    def cup(x, y, zz=None, s=.8, steam=True, **k):
        o = K.get("cup", loc=(x, y, (zz or z) + .003), s=s, **k)
        if steam: K.get("steam", loc=(x, y + .02, (zz or z) + .34), w=.5, h=.8)
        return o
    if w == "1":
        leo = fig("TEEN", "booth4_leo", -16, (.12, -.10)); desk(leo, .45); A.expr(leo, "smirk"); cup(-.98, -.10); shot((-.95, -7.7, 4.05), (.36, 2.2, 3.62), 46, [leo])
    if w == "2":
        leo = fig("TEEN", "booth4_leo", 26, (-.25, -.10)); nb, pc = desk(leo, .3, 10, (1.02, -.72), 38); nolegs(leo); A.expr(leo, "flat"); cup(-.85, -.75); shot((2.9, -4.9, 4.35), (.12, 1.0, 3.15), 42, [leo], fst=1.0, tint=(1.06, .95, .76))
    if w == "3b":
        mom = fig("MOM", "counter_staff", -26); A.pose(mom, "point", side="R", target=V(-6.3, -5.4, 3.0), stretch=.86, cross=True); A.look_at(mom, V(-3.5, -1.2, 3.8), body_=0); A.expr(mom, "angry", True); shot((-5.9, -1.4, 4.0), (-11.6, 1.6, 3.6), 42, [mom])
    if w == "4a":
        nolaid("table3"); T = TB["table3"]; gp = fig("GRANDPA", "table3_grandpa", 12); leo = fig("TEEN", "table3_side"); c = K.get("cup", fill=None, loc=(T["pos"][0] + .25, T["pos"][1] + .55, T["z"] + .003)); A.pose(leo, "pour", prop=K.get("teapot"), cup=c, table=T["obj"]); A.expr(leo, "worried")
        A.pose(gp, "arms_on_table", table=T["obj"], hands="L", wide=1.0); A.look_at(gp, c); A.expr(gp, "smile"); shot((-2.5, -9.3, 4.1), (-6.1, -2.9, 3.5), 40, [leo, gp])
    if w == "4b":
        leo = fig("TEEN", "counter_staff"); sys.path.append(os.path.join(H, "..", "S2", "skill", "scripts")); import cast_kit as CA; cu = CA.make("customer4"); A.place(cu, dict(MK["counter_customer"])); b = K.get("takeout_bag"); A.pose(leo, "hand_over", prop=b, other=cu, move=False, at=2.18)
        A.look_at(leo, (-8.6, -3.4, 3.7), body_=0); A.expr(leo, "worried"); shot((-8.7, -7.4, 4.2), (-10.55, 1.5, 3.25), 41, [leo], fst=1.1)
    if w == "4c":
        leo = fig("TEEN", "booth4_leo"); nb = K.get("notebook", ink=.3, loc=(.25, .0, z + .003), rot=112); nb.scale = (.95,) * 3; pc = K.get("pen", kind="pencil", loc=(.75, -.62, z + .06)); pc.scale *= 1.35; pc.rotation_euler = (rad(90), 0, rad(70)); cup(-.75, .75); A.place(leo, dict(pos=(-5.0, -.55, 0), rot=78)); 
        A.pose(leo, "carry", prop=K.get("teapot")); A.look_at(leo, nb); A.expr(leo, "worried"); shot((3.3, .35, 3.75), (-1.6, -.25, 2.75), 40, [leo], focus=nb.location + V(.2, 0, .05), fst=.8)
    if w == "5":
        leo = fig("TEEN", "counter_phone", -16); p = SP["printer"]; K.get("receipt_printer", loc=p, rot=90, length=20, drop=p[2], edge=.50, first=16); ph = K.get("handset", s=1.18); A.pose(leo, "phone_call", prop=ph, side="R", front=.7, out=6); A.look_at(leo, (p[0] + 3.5, p[1] - .6, p[2] + .5), amount=.5, body_=0); cast().express(leo, "manic")
        q = SP["counter_phone"]; dp = K.get("desk_phone", lifted=True, loc=q, rot=-90); A.upd(); K.cord("cord", dp.matrix_world @ Vector(dp["cord"]), ph.matrix_world @ Vector(ph["cord"]), sag=.18); shot((-5.5, -1.7, 4.1), (-11.4, .15, 3.0), 44, [leo])
    if w == "6":
        leo = fig("TEEN", "booth4_leo", 0, (.1, 0)); nb = K.get("notebook", ink=.7, loc=(.12, .25, z + .003), rot=176); nb.scale = (.8,) * 3; nolegs(leo); A.pose(leo, "arms_on_table", table=TB["hero"]["obj"]); gm = fig("GRANDMA", "booth4_side", 14); pl = K.get("plate", loc=(1.3, -.75, z + .003)); pl.scale = (.8,) * 3; A.pose(gm, "slide", prop=pl, table=TB["hero"]["obj"]); A.expr(gm, "smile"); c = (.1, -10.6, 4.3)
        me = fig("GIRL", "booth4_left", -42, (.15, -.35)); A.pose(me, "hold_up", prop=K.get("spelling_test"), to=c); A.expr(me, "grin"); A.look_at(leo, pl); A.expr(leo, "half"); shot(c, (.3, 1.4, 3.35), 39, [leo, gm, me], fst=1.1)
    if w == "7":
        leo = fig("TEEN", "booth4_leo", -20, (.55, -.12)); nb = K.get("notebook", ink=1.0, loc=(.22, .22, z + .003), rot=172); nb.scale = (.86,) * 3; pc = K.get("pen", kind="pencil"); pc.scale *= 1.35; A.pose(leo, "arms_on_table", table=TB["hero"]["obj"], kind=dict(R="flat", L="slab"), wide=1.42, angle=-.2); K.lay(pc, (.42, .16, z + .10), 200)
        A.look_at(leo, (-1.6, 3.3, 5.3), body_=0, max_yaw=36, up=18); cast().show(leo, "smile", gaze=(-8, 6)); cup(-1.05, -.35); shot((-1.0, -6.2, 3.9), (.2, 2.4, 3.85), 46, [leo])
    if w == "8":
        gp = fig("GRANDPA", "booth4_wall"); A.pose(gp, "pin_up", prop=K.get("note"), at=SP["sign"]); A.place(gp, dict(pos=(2.30, 1.75, 0), rot=-38)); A.pose(gp, "drink", prop=K.get("cup", s=.88), side="R", tip=24); A.expr(gp, "blink"); shot((-.9, -6.4, 4.1), (1.0, 2.9, 3.95), 42, [gp])
    if w == "9":
        leo = fig("TEEN", "booth4_leo", 4, (-.75, -.45)); A.pose(leo, "arms_on_table", table=TB["hero"]["obj"], wide=1.0, angle=-.3); c = (.45, -6.4, 5.35); A.look_at(leo, c, body_=0); A.expr(leo, "flat"); n = K.get("note"); s = SP["sign"]; n.location = (s[0], s[1], s[2] - .43); shot(c, (.0, 2.4, 3.75), 40, [leo], fst=1.3)
    for f in [q for q in FIG]: print("CHECK", w, f.name, A.check(f, table=getattr(f, "_table", None)))
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, "work", f"t_{w}.blend"), compress=False)
if __name__ == "__main__":
    for w in sys.argv[1].split(","): run(w)
