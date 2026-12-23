"""clip3.py 3a|3b OUT.blend : Episode 1 clip 3 in motion.  3a = S1/door3a.py (approved still), 3b = the 3b line of S1/work/ep_r1.py (approved still).  Acting = move_kit"""
import sys, os, math
import clip_f1 as F
import facepaint, studio_build as SB; SB._PAINT.append(facepaint.paint)
import bpy
from mathutils import Vector
import cast_kit as CK, set_kit as SK, props_kit as K, act_kit as A, move_kit as M, shots as S_
SB.join_faces(); SB.pin_approved(CK)
rad = math.radians; V = lambda *a: Vector(a); w, out = sys.argv[1:3]; N = {"3a": 76, "3b": 80}[w]; T = N / 24; WAV = "C:/Users/justi/OneDrive/Desktop/AI slop for claude/story_research/voices/Booth Four/3b_mom.wav"
cam, tgt = F.stage((1080, 1920)); sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 8; S = SK.restaurant(mood="rush", focus="door_line_1" if w == "3a" else "counter_staff"); MK = S["marks"]
def head(f): A.upd(); return f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5)
def camera(c, at, lens, focus, fst):
    cam.location = c; tgt.location = at; cam.data.lens = lens; cam.data.shift_y = 0; d = cam.data.dof; d.use_dof = True; d.focus_object = None; A.upd(); d.focus_distance = (focus - c).dot((at - c).normalized()); d.aperture_fstop = fst
def dim(root, k, skip):
    for o in root.children_recursive:
        for sl in getattr(o, "material_slots", []):
            if skip in sl.material.name: continue
            m = sl.material.copy(); sl.material = m; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b: continue
            q = b.inputs["Base Color"]; b.inputs["Emission Strength"].default_value *= k
            if q.links: v = m.node_tree.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[3].default_value = k; m.node_tree.links.new(q.links[0].from_socket, v.inputs[0]); m.node_tree.links.new(v.outputs[0], q)
            else: q.default_value = tuple(c * k for c in q.default_value[:3]) + (1,)
if w == "3a":
    door = S["doors"]["street"]; door.rotation_euler.z = rad(75); [setattr(q, "hide_render", True) for q in [S["tables"]["table3"]["laid"], *S["tables"]["table3"]["laid"].children_recursive]]
    c, a0 = V(-4.0, 1.6, 4.0), V(-6.4, -9.3, 2.85); fw = V(a0.x - c.x, a0.y - c.y, 0).normalized(); rt = V(fw.y, -fw.x, 0); base = V(*MK["door_line_1"]["pos"][:2], 0) + V(.1, -.8, 0); at = lambda u, v: base + rt * u + fw * v; yaw = -math.degrees(math.atan2(-fw.x, -fw.y)) + 180 - 180; G = {}
    # who: final place (u right, v away), turn, stride, head (approved still) | start place, way, start time | faces
    W = {3: (-.70, -1.1, 14, 22, (2, 0, -10), (-.95, .55), [], -.10, "focused"), 5: (.80, -1.2, -12, -20, (-4, 0, 8), (.80, .35), [], .0, "deadpan"), 4: (-2.30, .05, 20, 24, (0, 0, -14), (-.75, 3.2), [(-1.5, 1.9)], -.10, "proud"),
         1: (1.80, .0, -20, -20, (0, 0, 12), (.15, 4.3), [(.38, 2.55), (1.65, 1.0)], .10, "grin"), 2: (-.42, 2.9, 4, 18, (0, -4, 8), (-.35, 6.0), [], .55, "smirk")}
    for i, (u, v, turn, st, hd, *_) in W.items():
        f = CK.make(f"customer{i}"); p = at(u, v); A.place(f, dict(pos=(p.x, p.y, 0), rot=180 - math.degrees(math.atan2(-fw.x, -fw.y)) + turn)); A.pose(f, "stand"); f.head.rotation_euler = tuple(rad(q) for q in hd); G[i] = f
        for s, q in (("L", 1), ("R", -1)): f.legs[s].rotation_euler.x = rad(q * st)
        f.root.location.z -= (1 - math.cos(rad(st))) * (f.hips_z - .12)
    H = [head(G[i]) for i in (3, 5, 4, 1, 2)]; m = sum(H, V(0, 0, 0)) / 5; camera(c, V(-6.0, -7.13, 3.08), 37, (H[0] + H[3]) / 2, 1.1)
    near = sorted((o for o in sc.objects if o.name.startswith("down") and o.type == "LIGHT"), key=lambda o: (o.location.xy - m.xy).length)
    for k, o in enumerate(near): o.data.energy = 450 * (.25 if k < 2 else .5); o.data.spot_size = rad(150); o.data.spot_blend = 1
    SK.light(S, c, m, key=370, fill=560); print("hidden", SK.clear_view(S, [c], H)); [setattr(q, "hide_render", True) for q in [S["chairs"]["s"], *S["chairs"]["s"].children_recursive]]; [setattr(q, "visible_camera", False) for q in S["lanterns"]["lan12"].children_recursive if q.type != "LIGHT"]
    ends = {}
    for i, (u, v, turn, st, hd, s0, via, t0, ex) in W.items():
        f = G[i]; p, q = at(u, v), at(*s0); n = at(*(via[0] if via else (u, v))) - q; face = 180 - math.degrees(math.atan2(-fw.x, -fw.y)) + turn
        for g in f.legs.values(): g.rotation_euler.x = 0
        f.head.rotation_euler = (0, 0, 0); A.place(f, dict(pos=(q.x, q.y, 0), rot=math.degrees(math.atan2(n.x, -n.y)))); A.pose(f, "stand"); A.upd()
        M.idle(f, 1.); M.expr(f, ex); M.look(f, c); e = M.walk(f, tuple(p.xy), t0, via=[tuple(at(*z).xy) for z in via], face=face, style="walk"); ends[i] = round(e, 2)
    M.gesture(G[1], "wave", ends[1] - .35, 9., "R"); M.gesture(G[4], "hips", ends[4] - .15, 9.); M.react(G[5], "nod", 2.35, .7); M.look(G[3], G[5], 1.35, .40, .36); M.look(G[3], c, 2.15, .40, .5, head=4); M.react(G[2], "nod", 2.0, .8)
    phone, hs = S["phone"]["obj"], S["phone"]["handset"]; [(M.shake(phone, r, r + 1.05, 2., 13), M.shake(hs, r, r + 1.05, 6., 13)) for r in (.5, 2.0)]; M.swing(door, .3, 79, .7, "Z", "smooth"); M.swing(door, 1.2, 75, 1.2, "Z", "smooth"); print("SOUNDS", dict(chime=[.5], phone_ring=[.5, 2.0], arrive=ends))
else:
    m = dict(MK["counter_staff"]); m["rot"] -= 26; mom = S_.FE.Figure("MOM", cid="MOM"); A.place(mom, m); A.upd(); h = []; at = V(-3.5, -1.2, 3.8); arm = mom.arms["R"]
    def still(): A.pose(mom, "point", side="R", target=V(-6.3, -5.4, 3.0), stretch=.86, cross=True); A.look_at(mom, at, body_=0); h.append(head(mom))
    P = M.study(mom, still, []); dim(arm, .62, "skin"); print("STILL", P["head"], P["R"]["kind"], "head", h[0])
    [setattr(o, "visible_camera", False) for g in (S["lanterns"]["lan11"], S["signs"]["name"]["obj"].parent) for o in [g, *g.children_recursive] if o.type != "LIGHT"]
    c = V(-5.6, -1.0, 3.7); camera(c, V(-11.6, 1.75, 3.95), 44, h[0], .75); SK.light(S, c, h[0], key=211, fill=660); print("hidden", SK.clear_view(S, [c], h[:1], near=1.6))
    t0 = .283; say = lambda s: t0 + s      # Leo! .10-.65 | Front counter, 1.10-1.80 | now! 2.02-2.7 in the recording
    M.idle(mom, 1., blinks=False); M.blink(mom, 1.12); M.expr(mom, "angry"); M.pop_up(mom, .02, 1.45, .36); M.look(mom, at, amount=1., head=P["head"][1]); end = M.talk(mom, WAV, t0, text="Leo! Front counter, now!")
    lift = dict(P["R"]); lift["TW"] = P["R"]["TW"] + V(.02, .20, .12); tuck = dict(lift); Ti = mom.torso.matrix_world.inverted(); SH = Ti @ arm.matrix_world.translation; EL = Ti @ mom.elbows["R"].matrix_world.translation; La = (EL - SH).length; tuck["TW"] = SH + V(-.02, -.12 * La, -1.62 * La); tuck["pole"] = V(-.30, .80, -.55); print("TUCK", "shoulder", SH, "arm", La, "tuck", tuck["TW"], "point", P["R"]["TW"], "pole", P["R"]["pole"]); M.pose_to(mom, {"R": tuck}, -1, sides="R"); M.pose_to(mom, P, .22, .30, "R", "settle", arc=(0, 0, .42)); M.lunge(mom, .34, 5, .2, back=1.0)      # wind-up, then the finger hits on "Leo!"
    beat = dict(P["R"]); beat["TW"] = P["R"]["TW"] + V(.05, .22, .12); M.pose_to(mom, {"R": beat}, say(1.80), .22, "R"); M.pose_to(mom, P, say(2.02), .16, "R", "settle"); M.lunge(mom, say(2.02), 4, .2, back=2.8); M.react(mom, "nod", say(1.10), .5, .8); print("SEG", [(p, round(a, 2), round(b, 2)) for p, a, b in M.actor(mom).talks[-1].seg]); print("SOUNDS", dict(mom=[t0, end], hit=[.5, say(2.12)]))
F.finish(out, N); assert M.save(out) == 0; M.check(N, F.FPS, res=(1080, 1920))
