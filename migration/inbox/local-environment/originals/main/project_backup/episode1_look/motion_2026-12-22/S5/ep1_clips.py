"""ep1_clips.py - Episode 1, clips 2-9 in motion.  Staging, camera, light and props word for word from S1/ep.py (the approved stills), acting from N_mo's ep1_moves,
camera ride from S3.  studio_build.py calls build(shot, out) for every shot that carries "clip" in the story, and gets the same files back as from its own builder."""
import sys, os, math, json, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "skill", "scripts")]
import bpy
from mathutils import Vector, Matrix, Quaternion
V = lambda *a: Vector(a)


class Stage:
    """the helpers of S1/ep.py, same names, same numbers"""
    def __init__(s, SB, KT, mood, focus):
        import figure_e as FE; s.FE = FE; s.K, s.A, s.M, s.SK = KT.props_kit, KT.act_kit, KT.move_kit, KT.set_kit; s.S = s.SK.restaurant(mood=mood, focus=focus); s.MK, s.SP, s.TB = s.S["marks"], s.S["spots"], s.S["tables"]; s.z = s.TB["hero"]["z"]; s.figs = {}; s.hidden = []
    def nolegs(s, f):
        for q in f.legs.values(): [setattr(o, "visible_camera", False) for o in [q, *q.children_recursive]]
    def nolaid(s, n):
        o = s.TB[n].get("laid"); o and [setattr(q, "hide_render", True) for q in [o, *o.children_recursive]]
    def dim(s, root, k, skip="none", only=""):
        for o in [root, *root.children_recursive]:
            for sl in getattr(o, "material_slots", []):
                if skip in sl.material.name or only not in sl.material.name: continue
                m = sl.material.copy(); sl.material = m; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if not b: continue
                q = b.inputs["Base Color"]; b.inputs["Emission Strength"].default_value *= k
                if q.links: v = m.node_tree.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[3].default_value = k; m.node_tree.links.new(q.links[0].from_socket, v.inputs[0]); m.node_tree.links.new(v.outputs[0], q)
                else: q.default_value = tuple(c * k for c in q.default_value[:3]) + (1,)
    def fig(s, cid, mark, turn=0, d=(0, 0), **k):
        f = s.FE.Figure(cid, cid=cid); f.root.scale = (.86 if cid == "GIRL" else 1,) * 3; m = dict(s.MK[mark]); m["rot"] += turn; m["pos"] = (m["pos"][0] + d[0], m["pos"][1] + d[1], m["pos"][2])
        t = s.TB.get({"b": "hero", "t": "table3"}.get(mark[0]) if m["seated"] else None); s.A.place(f, m, table=t["obj"] if t else None, **k); s.figs[cid] = f; s.A.upd(); return f
    def hd(s, f): bpy.context.view_layer.update(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
    def steam(s, name, at, N, fps, w=.5, h=.8, a=.16, glow=None):
        import teafx as X; r = X.steam(name, at, 1, N, fps, w=w, h=h, a=a)
        if glow:      # white and warm: brighter than what stands behind it, else it reads as smoke
            o = r if getattr(r, "matrix_world", None) is not None else bpy.data.objects[name]; e = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "EMISSION"); e.inputs[0].default_value = (1., .90, .80, 1.); e.inputs[1].default_value = glow
        return r if getattr(r, 'matrix_world', None) is not None else bpy.data.objects[name]
    def shot(s, c, at, lens, heads, focus=None, fst=.75, near=1.6, keep=(), off=(), **k):
        """heads = head places OF THE APPROVED STILL (points), so light and focus stay as approved while the figures act"""
        for q in off: g = s.S["signs"]["name"]["obj"].parent if q == "name" else s.S["lanterns"][q]; [setattr(o, "visible_camera", False) for o in [g, *g.children_recursive] if o.type != "LIGHT"]
        sc = bpy.context.scene; cam = sc.camera; c, at = V(*c), V(*at); cam.location = c; cam.rotation_euler = (at - c).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.shift_y = 0; d = cam.data.dof; d.use_dof = True; d.focus_object = None
        s.A.upd(); d.focus_distance = max(.1, (Vector(focus or heads[0]) - c).dot((at - c).normalized())); d.aperture_fstop = fst; s.SK.light(s.S, c, sum(heads, V(0, 0, 0)) / len(heads), **k); s.hidden = s.SK.clear_view(s.S, [c], heads, near=near, keep=keep)


def cord_follow(K, a, b, N, step=6):
    """the curly cord follows the receiver: one shape every few frames, plain keys, no drivers"""
    sc = bpy.context.scene; F = [*range(1, N, step), N]; P = []; T = None
    for f in F: sc.frame_set(f); bpy.context.view_layer.update(); P.append((a(), b()))
    T = int((P[0][1] - P[0][0]).length / .075); o0 = None
    for f, (p, q) in zip(F, P):
        o = K.cord(f"cord{f}", p, q, sag=.18, turns=T); o = o if getattr(o, "data", None) is not None and o.type == "CURVE" else next(c for c in o.children_recursive if c.type == "CURVE")
        if o0 is None: o0 = o; o0.shape_key_add(name="Basis"); continue
        k = o0.shape_key_add(name=f"f{f}"); [setattr(k.data[i], "co", t.co.xyz) for i, t in enumerate(o.data.splines[0].points)]; bpy.data.objects.remove(o, do_unlink=True); i = F.index(f)
        for g, v in ((F[i - 1], 0.), (f, 1.), *([(F[i + 1], 0.)] if i + 1 < len(F) else [])): k.value = v; k.keyframe_insert("value", frame=g)
        ac = o0.data.shape_keys.animation_data.action
        for fc in (ac.fcurves if hasattr(ac, "fcurves") else [c for l in ac.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    return o0


def reseat(M, f):
    """the figure was put somewhere else after its actor was made: tell the actor (a second actor would build the moustache keys twice)"""
    bpy.context.view_layer.update(); a = M.actor(f); old = Matrix.LocRotScale(a.r0, a.rr.to_quaternion(), None); a.r0 = f.root.location.copy(); a.rr = f.root.rotation_euler.copy(); D = Matrix.LocRotScale(a.r0, a.rr.to_quaternion(), None) @ old.inverted()
    for q in "LR":
        p = a.hands[q][0][1]
        if "W" in p: p["W"] = D @ p["W"]; p["Q"] = D.to_quaternion() @ p["Q"]


def voice(sh, no):
    """the recording of a line and its start in this clip"""
    l = next((q for q in sh["lines"] if q.get("no") == no), None); p = f"C:/Users/justi/OneDrive/Desktop/AI slop for claude/story_research/voices/Booth Four/{no}.wav"; return (p if os.path.exists(p) else l.get("wav"), l["t0"]) if l else (None, .25)      # the untouched recording, as in S7's mix


def clip4a(s, sh, N):
    """Leo pours without spilling, eyes on the cup, one worried look away; Grandpa enjoys it"""
    import teafx as X; K, A, M = s.K, s.A, s.M; s.nolaid("table3"); T = s.TB["table3"]; gp = s.fig("GRANDPA", "table3_grandpa", 12); leo = s.fig("TEEN", "table3_side"); c = K.get("cup", fill=None, loc=(T["pos"][0] + .25, T["pos"][1] + .55, T["z"] + .003)); pot = K.get("teapot"); A.pose(leo, "pour", prop=pot, cup=c, table=T["obj"])
    A.pose(gp, "arms_on_table", table=T["obj"], hands="L", wide=1.0); A.look_at(gp, c); A.upd(); s.shot((-2.75, -9.5, 4.1), (-6.45, -2.7, 3.72), 33.8, [s.hd(leo), s.hd(gp)], key=250, fill=760, off=("lan12",))
    m = pot.matrix_world.copy(); pot.parent = None; pot.matrix_world = m; [bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in bpy.data.objects if o.name.startswith(f"{pot.name}_stream")]]; A.upd()
    M.idle(leo, .7, blinks=False); M.blink(leo, .55, 1.95); M.idle(gp, 1., blinks=False); M.blink(gp, 1.2, 2.9); M.expr(leo, "worried"); M.expr(gp, "smile"); low = V(c.location.x, c.location.y + .75, c.location.z - 1.6); M.look(leo, low, amount=1.); M.look(gp, c); M.look(leo, V(-4.6, -8.2, 3.6), 1.4, .35, .55); M.look(leo, low, 2.2, .35, 1.); M.look(gp, leo, 2.1, .5, .7); M.react(gp, "nod", 2.55, .7)
    side = min("LR", key=lambda q: (M.wm(leo.props["hand" + q]).translation - m.translation).length); far = "L" if side == "R" else "R"; free = dict(M.actor(leo).hands[far][0][1]); M.grip_both(leo, pot); M.actor(leo).hands[far][0] = (-1e9, free, 1e-6, "smooth"); M.glide(pot, .15, (0, 0, -.07), .8); M.glide(pot, 1.1, (0, 0, .07), .7); M.glide(pot, 2.55, (0, 0, .20), .75)
    def after():
        q = c.matrix_world @ V(0, 0, .46); sp = V(*pot["spout"]); tips = []; sc = bpy.context.scene
        for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update(); tips.append(pot.matrix_world @ sp)
        X.stream("tea", tips, tuple(q), 1, sh["fps"], r=.045); X.steam("steam_cup", (q.x, q.y + .05, q.z + .1), 1, N, sh["fps"], w=.5, h=.8, a=.16)
    return {}, [leo, gp], after


def clip4b(s, sh, N):
    """the heavy bag goes over the counter: Leo pushes it across, the customer's waiting hands take the weight"""
    K, A, M = s.K, s.A, s.M; import cast_kit as CA; leo = s.fig("TEEN", "counter_staff"); cu = CA.make("customer4"); s.figs["customer4"] = cu; A.place(cu, dict(s.MK["counter_customer"])); b = K.get("takeout_bag", s=1.15); A.pose(leo, "hand_over", prop=b, other=cu, move=False, at=2.45); A.upd(); s.shot((-6.0, -5.7, 4.4), (-10.45, 1.4, 3.4), 37, [s.hd(leo)], fst=1.1, off=("lan12", "lan11"), **{q: v * float(os.environ.get("DIM", ".94")) for q, v in zip(("key", "fill"), s.SK.MOOD[s.S["mood"]]["rig"])})      # his bare head stays inside the still + .02 rule
    m = b.matrix_world.copy(); b.parent = None; b.matrix_world = m; A.upd(); M.idle(leo, 1., blinks=False); M.idle(cu, 1.); M.blink(leo, .9); M.expr(leo, "worried"); M.look(leo, V(-8.0, .2, 3.7)); M.look(cu, b, amount=.7); mine = {q: dict(M.actor(leo).hands[q][0][1]) for q in "LR"}; M.grip_both(leo, b); home = b.location.copy(); d = cu.root.location - leo.root.location; d.z = 0; d.normalize()
    a = M.actor(cu); keep = {q: dict(a.hands[q][0][1]) for q in "LR"}; M.grip_both(cu, b); on = {q: dict(a.hands[q][0][1]) for q in "LR"}
    near = min("LR", key=lambda q: (keep[q]["W"] - bpy.context.scene.camera.location).length); lift = float(os.environ.get("NEAR_UP", ".30")); on[near]["W"] = b.matrix_world.inverted() @ (keep[near]["W"] + V(0, 0, lift) + d * .06)      # the hand we see holds the side of the bag, not Leo's fist
    for q in "LR": on[q]["pole"] = Vector((M.SX[q] * .25, .9, -.55))      # elbows stay beside and behind his ribs
    for q in "LR": w = dict(keep[q]); w["W"] = w["W"] + V(0, 0, -.16) + d * .10; a.hands[q][0] = (-1e9, dict(w, arc=None), 1e-6, "smooth"); a.to(q, .35, on[q], .55, "smooth", (0, 0, 0))
    b.location = home - d * .42 + V(0, 0, -.05); M.glide(b, .10, tuple(d * .42 + V(0, 0, .10)), .55); M.glide(b, .68, (0, 0, -.05), .20); [M.actor(leo).to(q, 1.0, dict(mine[q], W=mine[q]["W"] - d * float(os.environ.get("BACK", ".22")) + V(0, 0, .04)), .42, "smooth", (0, 0, .05)) for q in "LR"]; M.glide(b, 1.28, tuple(d * .20 + V(0, 0, .08)), .62); M.move(cu, "lean", 1.28, 1.2, .62); M.look(leo, cu, 1.35, .35, .6); M.lunge(leo, .10, 5, .5, back=1.5); M.react(cu, "nod", 1.15, .8); return dict(bag=[.85]), [leo, cu], None


def clip4c(s, sh, N):
    """bag in his arms, Leo catches sight of the untouched homework in the foreground"""
    K, A, M = s.K, s.A, s.M; z = s.z; leo = s.fig("TEEN", "booth4_leo"); nb = K.get("notebook", ink=.3, loc=(.25, .0, z + .003), rot=112); nb.scale = (.95,) * 3; s.dim(nb, .74); s.dim(s.TB["hero"]["obj"], .78); pc = K.get("pen", kind="pencil", loc=(.75, -.62, z + .06)); pc.scale *= 1.35; pc.rotation_euler = (math.radians(90), 0, math.radians(70)); K.get("cup", loc=(-.75, .75, z + .003), s=.8); A.place(leo, dict(pos=(-5.0, -.55, 0), rot=78)); bag = K.get("takeout_bag"); A.upd(); h = [None]
    def pose(): A.pose(leo, "holds", prop=bag, hand="both", at="chest"); A.look_at(leo, nb); h[0] = s.hd(leo)
    P = M.study(leo, pose, [bag]); s.shot((3.3, .35, 3.75), (-1.6, -.25, 2.75), 40, h, focus=nb.location + V(.2, 0, .05), fst=.8); M.pose_to(leo, P, -1); M.take(leo, bag, -1, P); M.idle(leo, 1., blinks=False); M.blink(leo, .52, 2.2, 4.1); M.expr(leo, "worried"); M.look(leo, V(-2.0, -5.5, 3.6), amount=.6); M.look(leo, nb, .50, .40, .9); M.react(leo, "sigh", 2.4); M.expr(leo, "sad", 2.6, .4)
    return {}, [leo], lambda: s.steam("steam_cup", (-.75, .77, z + .34), N, sh["fps"])


def clip5(s, sh, N):
    """on the phone, manic, while the printer never stops; lips shut for the voice-over"""
    K, A, M = s.K, s.A, s.M; import props_desk as D; leo = s.fig("TEEN", "counter_phone", -16); p = s.SP["printer"]; pr = K.get("receipt_printer", loc=p, rot=90, length=20, drop=p[2], edge=.50, first=1); K.get("receipt_curl", loc=(-10.70, .03, p[2] + .002), rot=90, length=.55, w=.34, r=.10, first=-29); ph = K.get("handset", s=1.18); paper = V(p[0] + 3.5, p[1] - .6, p[2] + .5); h = [None]
    def pose(): A.pose(leo, "phone_call", prop=ph, side="R", front=.7, out=22, only=None); A.look_at(leo, paper, amount=.5, body_=0); h[0] = s.hd(leo)
    P = M.study(leo, pose, [ph]); s.dim(leo.arms["R"], .84, only="skin"); q = s.SP["counter_phone"]; dp = K.get("desk_phone", lifted=True, loc=q, rot=-90); A.upd(); s.shot((-5.1, -1.9, 3.5), (-11.4, .12, 3.25), 42, h, off=("lan11", "name")); w, t0 = voice(sh, "5a_leo"); t2 = voice(sh, "5b_leo")[1]
    M.pose_to(leo, P, -1); M.take(leo, ph, -1, P); M.idle(leo, 1.1, blinks=False); M.blink(leo, 3.72, 6.3); M.expr(leo, "manic"); M.look(leo, paper, amount=.5); end = M.talk(leo, w, t0, text="Yes, fifteen minutes! No broccoli! Extra duck sauce!"); M.look(leo, paper, 1.2, .5, .42); M.look(leo, paper, end + .1, .45, .5); M.expr(leo, "manic_closed", min(end + .02, t2 - .2), .15); real = V(p[0] + .45, p[1], p[2] + .1); M.look(leo, real, t2 + .15, .45, .20); M.look(leo, paper, t2 + 1.75, .4, .45); M.look(leo, real, 6.35, .45, .20)
    M.gesture(leo, "beat", .35, 1.7, "L"); M.gesture(leo, "beat", 1.8, end + .2, "L"); B = [0., 1.45, 2.9, 4.35, 5.6]; hold = lambda fr: D.receipt_key(pr, fr)
    for i, b in enumerate(B): M.animate("receipt", lambda v: D.receipt_set(pr, v), hold, b, 10. + 2.5 * i, 1.0, start=8.)
    return dict(printer=B, leo=[t0, end]), [leo], lambda: cord_follow(K, lambda: dp.matrix_world @ Vector(dp["cord"]), lambda: ph.matrix_world @ Vector(ph["cord"]), N)


def clip6(s, sh, N):
    """Grandma sets the bao down and slides it over without a word (plate sound at 3.0 s); Mei shows her test at "my eight-year-old sister" (5.9 s); Leo melts a little"""
    K, A, M = s.K, s.A, s.M; z = s.z; TB = s.TB["hero"]["obj"]; leo = s.fig("TEEN", "booth4_leo", 0, (.1, 0)); nb = K.get("notebook", ink=.7, loc=(.12, .25, z + .003), rot=176); nb.scale = (.8,) * 3; s.nolegs(leo); A.pose(leo, "arms_on_table", table=TB); gm = s.fig("GRANDMA", "booth4_side", 14, (-.12, 0)); pl = K.get("plate", loc=(1.3, -.75, z + .003), rot=-90); pl.scale = (.8,) * 3; A.pose(gm, "slide", prop=pl, table=TB); c = (.1, -10.6, 4.3)
    me = s.fig("GIRL", "booth4_left", -42, (.55, -.35)); test = K.get("spelling_test"); P = M.study(me, lambda: A.pose(me, "hold_up", prop=test, to=c), [test]); A.look_at(leo, pl); A.upd(); H = [s.hd(f) for f in (leo, gm, me)]; s.shot(c, (.43, 1.4, 3.62), 36, H, fst=1.1, key=.83 * s.SK.MOOD[s.S["mood"]]["rig"][0])
    m = pl.matrix_world.copy(); pl.parent = None; pl.matrix_world = m; A.upd(); home = pl.location.copy(); M.idle(gm, 1.); g = M.actor(gm); side = min("LR", key=lambda q: (M.wm(gm.props["hand" + q]).translation - home).length); far = "L" if side == "R" else "R"; free = dict(g.hands[far][0][1]); M.grip_both(gm, pl); g.hands[far][0] = (-1e9, free, 1e-6, "smooth")
    # her arm is open from the first frame: the plate starts out in front of her, comes down once and slides on towards Leo
    pl.location = home + V(-.10, -.35, .28); M.glide(pl, 1.55, (.07, .02, -.28), 1.20); M.glide(pl, 3.0, (.03, .33, 0), .85); M.expr(gm, "smile"); M.look(gm, pl); M.look(gm, leo, 4.3, .5, .38); M.move(gm, "lean", 4.2, float(os.environ.get("LEAN", "8.5")), .7); M.move(gm, "lean", 8.9, 0, .7); M.move(gm, "dy", 4.15, -.17, .8); M.glide(pl, 4.15, (-.17, -.13, 0), .8); M.react(gm, "nod", 5.0, .8); M.look(gm, pl, 9.0, .6)
    M.idle(leo, .8); M.expr(leo, "exhausted"); M.look(leo, nb, amount=.6); M.look(leo, pl, 3.05, .5); M.look(leo, gm, 4.45, .5, .8); M.expr(leo, "smirk", 4.5, .5); M.look(leo, me, 6.3, .45, .8); M.look(leo, pl, 8.6, .6); M.expr(leo, "smile", 8.7, .4)
    low = M.level(P, test, (.40, -.80, 0), me); side, rel = P["rel"][test.name]; R = Quaternion((1, 0, 0), math.radians(-62)); q = R @ low[side]["Q"]; TW = V(.22, -.56, -.62) - q @ rel.translation; low[side] = dict(low[side], Q=q, TW=TW, pole=M.best_pole(me, side, TW, q))      # the test lies in her lap until she shows it
    M.pose_to(me, {"L": P["L"]}, -1, sides="L") if side == "R" else None; M.idle(me, 1.2); M.pose_to(me, low, -1, .5, "R"); M.take(me, test, -1, dict(low, rel=P["rel"])); M.pose_to(me, {"R": P["R"]}, 5.62, .75, "R", "settle", Vector((.34, -.16, 0)));
    for o in [test, *test.children_recursive]:      # under the table until the raise begins: no loose corner beside her sleeve
        for f_, h_ in ((1, True), (139, False)): o.hide_render = h_; o.keyframe_insert("hide_render", frame=f_)
    M.wind_up(me, 5.37, .8); M.expr(me, "smile"); M.expr(me, "grin", 5.6, .25); M.look(me, pl, amount=.5); M.look(me, leo, 4.9, .5, .8); M.look(me, "camera", 6.6, .5, .8)
    def after():
        o = s.steam("steam_bao", tuple(pl.location + V(-.10, .10, .20)), N, sh["fps"], w=.52, h=.74, a=.16)
        nt = o.data.materials[0].node_tree; ND, L = nt.nodes, nt.links; mx = next(q for q in ND if q.type == "MIX_SHADER"); em = next(q for q in ND if q.type == "EMISSION"); tr = next(q for q in ND if q.type == "BSDF_TRANSPARENT"); f_ = mx.inputs[0].links[0].from_socket; out_ = mx.outputs[0].links[0].to_socket; tr.inputs[0].default_value = (1, 1, 1, 1)      # steam only ADDS warm light and hides nothing: it cannot turn grey like smoke
        k_ = ND.new("ShaderNodeMath"); k_.operation = "MULTIPLY"; k_.inputs[1].default_value = float(os.environ.get("STEAM", "1.75")); L.new(f_, k_.inputs[0]); em.inputs[0].default_value = (1., .70, .42, 1.); L.new(k_.outputs[0], em.inputs[1]); ad = ND.new("ShaderNodeAddShader"); L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out_)
        o.parent = pl; o.matrix_parent_inverse = pl.matrix_world.inverted()
    return dict(plate=[3.0]), [leo, gm, me], after


def clip8(s, sh, N):
    """Grandpa steps up, slaps the sign on at 2.00 s, turns, and drinks at 4.00 s with his eyes shut"""
    K, A, M = s.K, s.A, s.M; gp = s.fig("GRANDPA", "booth4_wall"); sign = K.get("note"); W = [None]
    def pin(): A.pose(gp, "pin_up", prop=sign, at=s.SP["sign"]); A.upd(); W[0] = sign.matrix_world.copy()
    M.study(gp, pin, [sign]); A.place(gp, dict(pos=(2.30, 1.75, 0), rot=-38)); reseat(M, gp); cup = K.get("cup", s=1.16); h = [None]
    def still(): A.pose(gp, "drink", prop=cup, side="R", tip=14); h[0] = s.hd(gp)
    A.upd(); PC = M.study(gp, still, [cup]); s.shot((-.2, -6.7, 4.1), (1.2, 2.9, 4.1), 36.5, h, key=412); E_ = lambda k, d: float(os.environ.get(k, d)); start = (E_("AX", 4.05), E_("AY", 1.85)); face_ = E_("FACE", -60); wall, stand, home = W[0], (E_("SX", 2.80), E_("SY", 1.50)), (2.30, 1.75)
    A.place(gp, dict(pos=(*stand, 0), rot=face_)); reseat(M, gp); an = math.radians(E_("AN", 45)); corner = wall @ V(E_("CO", .47), 0, .08); fw = V(-math.cos(an), 0, math.sin(an))      # he half turns to the wall: the whole arm is seen from shoulder to hand, beside his face
    def grip(): sign.matrix_world = wall; A.hold(gp, sign, "L", None)
    PS = M.study(gp, grip, [sign], t=2.); q_, rel_ = PS["rel"][sign.name]; H0 = wall @ rel_.inverted(); Q1 = (H0.to_quaternion() @ V(0, 0, -1)).rotation_difference(fw) @ H0.to_quaternion(); print("SOUNDS grip", H0.translation, H0.to_quaternion() @ V(0, 0, -1), H0.to_quaternion() @ V(0, -1, 0), "->", Q1 @ V(0, -1, 0), PS["L"]["kind"])
    H1 = Matrix.LocRotScale(V(corner.x, H0.translation.y, corner.z) - fw * .28, Q1, None); PS["rel"][sign.name] = (q_, H1.inverted() @ wall); TI = M.wm(gp.torso).inverted(); up_ = V(E_("PX", .6), E_("PY", -.5), -1); PS["L"] = dict(PS["L"], TW=TI @ H1.translation, Q=M.rot(TI).to_quaternion() @ Q1, pole=up_)
    A.place(gp, dict(pos=(*start, 0), rot=-90)); reseat(M, gp); M.idle(gp, .7, blinks=False); M.blink(gp, 1.02, 3.42); M.expr(gp, "deadpan"); g = Vector(wall.translation); g.z += .3; M.look(gp, g); M.walk(gp, stand, -.45, 1.15, face=face_, style="stroll", swing=False)
    low = M.level(PC, cup, (.42, -1.18, .30), gp); hold = dict(PS["L"], TW=PS["L"]["TW"] + V(E_("CX", .55), E_("CY", -.40), E_("CZ", -.60)), Q=Quaternion((0, 0, 1), math.radians(E_("CR", 32))) @ PS["L"]["Q"]); M.pose_to(gp, {"L": hold}, -1, sides="L"); M.pose_to(gp, low, -1, sides="R"); M.take(gp, sign, -1, {**PS, "L": hold}); M.take(gp, cup, -1, PC)
    M.stick(gp, sign, wall, 2.0, "L"); M.freeze(gp, 2.0, 2.45); M.lunge(gp, 1.84, 4., .18, back=2.5); ac = M.actor(gp); L_ = ac.hands["L"]; [k[1].update(pole=up_) for k in L_]; del L_[-2:]; p0 = L_[-1][1]; W0, Q0 = p0["W"].copy(), p0["Q"]; PH = Vector(M.HANG["pole"]); PH.x *= M.SX["L"]
    def down(t):      # the arm comes down calmly beside him and the hand follows the forearm: the cuff stays closed
        u = M.smooth(min(1., max(0., (t - 2.32) / 1.25))); W1, _, _ = ac.where("L", M.HANG, t); W = W0.lerp(W1, u) + Vector((-.30, -.35, 0)) * math.sin(math.pi * u) ** 1.5; E = M.solve(gp, "L", W, up_.lerp(PH, u))[3]; F = Q0 @ Vector((0, 0, -1)); d = (W - E).normalized(); v = M.smooth(min(1., max(0., (t - 2.32) / .35)))
        return W, Quaternion().slerp(F.rotation_difference(d), v) @ Q0
    ac.hold["L"][-1] = (2.30, None); ac.to("L", 2.30, dict(fn=down, pole=PH, kind=p0["kind"]), .9, "smooth", (0, 0, 0))
    
    def step(t):      # two small side steps to his place, chest to us all the time (a walk would turn him away again); the feet are behind the table
        u = M.smooth(min(1., max(0., (t - 2.50) / .95))); k = math.sin(2 * math.pi * u); q = V(*stand, 0).lerp(V(*home, 0), u); return q, math.radians(face_ + (-38 - face_) * u), {"L": 5. * k, "R": -5. * k}, .035 * abs(k), 1.6 * k
    ac.walks.append((2.50, 3.45, step)); M.look(gp, "camera", 2.55, .70, .5); M.sip(gp, 3.1, 4.0, 5.6, PC, "R", low["R"], tilt=6.); M.freeze(gp, 5.1, 9.); M.expr(gp, "sipping_shut", 3.75, .25)
    
    bpy.data.objects["GRANDPA_cfL"].scale = (.84, .84, 1.)      # shirt cuff a little narrower: its edge hung out of the bent sleeve like a loose thread
    def gap():      # the sign may never sink into the wall while he carries it
        sc = bpy.context.scene; G = []
        for f in range(1, 49): sc.frame_set(f); G.append((round(wall.translation.y - max((q.matrix_world @ Vector(c)).y for q in [sign, *sign.children_recursive] if q.type == "MESH" for c in q.bound_box), 3), f))
        print("SOUNDS sign to wall plane, smallest gap", min(G), "at the slap", G[-1])
    return dict(thwap=[2.0], slurp=[4.0]), [gp], gap


SET = {"4a": ("rush", "table3_grandpa"), "4b": ("rush", "counter_staff"), "4c": ("rush", "booth4_leo"), "5": ("rush", "counter_phone"), "6": ("closed", "booth4_leo"), "8": ("closed", "booth4_leo")}; ACT = {"4a": clip4a, "4b": clip4b, "4c": clip4c, "5": clip5, "6": clip6, "8": clip8}


def build(sh, out, SB, KT):
    out = os.path.abspath(out); t0 = time.time(); c = str(sh["clip"]); N = sh["frames"]; warn = []; sc = SB.reset(sh["size"], sh["fps"]); M = KT.move_kit; M.begin(); sc.cycles.transparent_max_bounces = 8; s = Stage(SB, KT, *SET[c]); snd, who, after = ACT[c](s, sh, N); print("SOUNDS", snd, "hidden", s.hidden)
    os.makedirs(out, exist_ok=True); M.bake(N, sh["fps"], os.path.join(out, "faces")); sc.frame_start, sc.frame_end = 1, N; sc.frame_set(sh["still"]); after and after(); sc.frame_set(sh["still"]); bpy.context.view_layer.update()
    m = json.load(open(os.path.join(H, "..", "S3", "ep1_moves.json")))[c]; T = SB.things_of(s.S); x = KT.cam_kit.ride((1, N), m["move"], m["amount"], m["anchor"], who, [T[w] for w in m["whole"] if w in T], name="ride", S=s.S); print("RIDE", x["amount"], "of", m["amount"], x["fails"]); x["fails"] and warn.append("camera check: " + "; ".join(x["fails"][:4])); KT.cam_kit.ride_track(x, os.path.join(out, "track.json"))
    try: M.check(N, sh["fps"], res=tuple(sh["size"]))
    except Exception as e: warn.append(f"smoothness check: {e}")
    json.dump(snd, open(os.path.join(out, "sounds.json"), "w")); return warn, m["move"] != "none"
