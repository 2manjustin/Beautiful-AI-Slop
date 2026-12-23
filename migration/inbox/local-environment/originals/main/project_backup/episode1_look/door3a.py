"""python door.py out.blend : the five customers coming in at the street door of S1's room, S1's light. Reads S1 and S4 modules, writes only here"""
import sys, os, math; H = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "S2"); L = os.path.dirname(H); sys.path[:0] = [os.path.join(H, "skill", "scripts"), H]
import bpy; from mathutils import Vector
import brick_engine as E, figure_sculpt as FS, figure_e as FE, cast_kit as CK
sys.path += [os.path.join(L, "S1"), os.path.join(L, "S4")]; import set_kit as SK, act_kit as A
rad = math.radians; cam, tgt = E.reset_scene((1080, 1920), engine="CYCLES", samples=32); FS.reset(); sc = bpy.context.scene; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0; cy = sc.cycles
cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 8; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.denoiser = "OPENIMAGEDENOISE"; cy.sample_clamp_indirect = 4
S = SK.restaurant("rush", "door_line_1"); S["doors"]["street"].rotation_euler.z = rad(75); [setattr(q, "hide_render", True) for q in [S["tables"]["table3"]["laid"], *S["tables"]["table3"]["laid"].children_recursive]]; c = Vector((-4.0, 1.6, 4.0)); at = Vector((-6.4, -9.3, 2.85)); F = {}; fw = Vector((at.x - c.x, at.y - c.y, 0)).normalized(); rt = Vector((fw.y, -fw.x, 0)); face = math.degrees(math.atan2(-fw.x, fw.y))
# door_line marks are the neutral places; for the camera the five stand as a wedge around door_line_1 (u = frame right, v = away)
for i, u, v, ex, turn, st, hd in ((3, -.70, -1.1, "focused", 14, 22, (2, 0, -10)), (5, .80, -1.2, "deadpan", -12, -20, (-4, 0, 8)), (4, -2.30, .05, "proud", 20, 24, (0, 0, -14)), (1, 1.80, .0, "grin", -20, -20, (0, 0, 12)), (2, -.42, 2.9, "smirk", 4, 18, (0, -4, 8))):
    f = CK.make(f"customer{i}"); p = Vector(S["marks"]["door_line_1"]["pos"][:2] + (0,)) + Vector((.1, -.8, 0)) + rt * u + fw * v; A.place(f, dict(pos=(p.x, p.y, 0), rot=180 + math.degrees(math.atan2(fw.x, -fw.y)) * 0 - math.degrees(math.atan2(-fw.x, -fw.y)) + turn)); A.pose(f, "stand"); CK.express(f, ex); f.head.rotation_euler = tuple(rad(q) for q in hd); F[i] = f
    for s, q in (("L", 1), ("R", -1)): f.legs[s].rotation_euler.x = rad(q * st); f.arms[s].rotation_euler = (rad(-q * st * 1.1 - 6), 0, 0); f.elbows[s].rotation_euler = (rad(-34 if -q * st < 0 else -58), 0, 0)
    f.root.location.z -= (1 - math.cos(rad(st))) * (f.hips_z - .12)
A.pose(F[1], "wave", side="R"); A.pose(F[4], "hands_on_hips"); bpy.context.view_layer.update()
H_ = [f.head.matrix_world @ Vector((0, -f.hd / 2, f.CH + f.hh / 2)) for f in F.values()]; m = sum(H_, Vector()) / 5; cam.location = c; tgt.location = Vector((-6.0, -7.13, 3.08)); cam.data.lens = 37; cam.data.shift_y = 0; fo = bpy.data.objects.new("focus", None); fo.location = (H_[0] + H_[3]) / 2; sc.collection.objects.link(fo); d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = 1.1
near = sorted((o for o in sc.objects if o.name.startswith("down") and o.type == "LIGHT"), key=lambda o: (o.location.xy - m.xy).length)
for k, o in enumerate(near): o.data.energy = 450 * (.25 if k < 2 else .5); o.data.spot_size = rad(150); o.data.spot_blend = 1
SK.light(S, c, m, key=370, fill=560); print("hidden", SK.clear_view(S, [c], H_)); [setattr(q, "hide_render", True) for q in [S["chairs"]["s"], *S["chairs"]["s"].children_recursive]]; [setattr(q, "visible_camera", False) for q in S["lanterns"]["lan12"].children_recursive if q.type != "LIGHT"]; print([(o.name, round(o.data.energy)) for o in sc.objects if o.type == "LIGHT"])
for f in F.values(): FE.bake(f, 1, 1)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[1]), compress=True); print("SAVED", len(sc.objects))
