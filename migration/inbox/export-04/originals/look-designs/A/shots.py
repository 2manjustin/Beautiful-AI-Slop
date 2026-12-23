"""python shots.py F1[,F2,F3] [draft|final] : recreates the three target frames with the design-A room, props and cast."""
import sys, os, math, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "skill", "scripts")); sys.path.insert(0, H)
import bpy
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, room as R, props_a as P
from grade_a import grade
rad = math.radians


class Cam:
    """pinhole helper in 1920x1080 target pixels; horizon = pixel row of eye level"""
    def __init__(s, loc, yaw, lens, horizon): s.loc = Vector(loc); s.yaw = rad(yaw); s.f = lens / 36 * 1920; s.h = horizon; s.lens = lens; s.fw = Vector((-math.sin(s.yaw), math.cos(s.yaw), 0)); s.r = Vector((math.cos(s.yaw), math.sin(s.yaw), 0))
    def at(s, px, py, depth): return s.loc + s.fw * depth + s.r * ((px - 960) / s.f * depth) + Vector((0, 0, (s.h - py) / s.f * depth))
    def plane(s, px, py, z): return s.at(px, py, (s.loc.z - z) * s.f / (py - s.h))
    def lan(s, px, py, rp, R_): p = s.at(px, py, s.f * R_ / rp); return (p.x, p.y, p.z, R_)
    def apply(s, cam, tgt, focus, fstop):
        tgt.location = s.loc + s.fw * 10; cam.location = s.loc; cam.data.lens = s.lens; cam.data.shift_y = -(540 - s.h) / 1920
        fo = bpy.data.objects.new("focus", None); fo.location = focus; bpy.context.scene.collection.objects.link(fo); cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = fstop


def pose(f, cam, px, chin, depth, turn, head=(0, 0, 0), lean=0, sit=True):
    """put a figure so its chin (torso top) projects at (px, chin). turn = body yaw relative to the camera (0 = facing it, + = towards frame right)"""
    p = cam.at(px, chin, depth); top = f.hips_z + f.torso.location.z + f.th
    f.root.location = (p.x, p.y, p.z - top * f.root.scale.x); f.root.rotation_euler = (0, 0, cam.yaw + rad(turn)); f.torso.rotation_euler = (rad(lean), 0, 0); f.head.rotation_euler = tuple(rad(v) for v in head)
    if sit:
        for s in "LR": f.legs[s].rotation_euler = (rad(-88), 0, 0)


def reach(f, s, target, hand=0, swivel=0):
    """2-bone IK for the square arms: palm of hand `s` to a world point. swivel = degrees the elbow swings outwards from straight down"""
    bpy.context.view_layer.update(); piv = f.arms[s]; T = f.torso.matrix_world; t = T.inverted() @ Vector(target) - piv.location
    up = -f.elbows[s].location.z; S_ = f.root.scale.x; fo = -f.props["hand" + s].location.z + FS.LOOK[f.cid]["aw"] * .55; d = max(abs(up - fo) + .05, min(t.length, (up + fo) * .999)); n = t.normalized()
    ca = (up * up + d * d - fo * fo) / (2 * up * d); al = math.acos(max(-1, min(1, ca)))
    down = Vector((math.sin(rad(swivel)) * (1 if s == "R" else -1), .25, -math.cos(rad(swivel)))); pole = (down - n * down.dot(n)).normalized()
    ud = n * math.cos(al) + pole * math.sin(al); fd = (n * d - ud * up).normalized()
    z = -ud; x = ud.cross(fd).normalized() * -1 if ud.cross(fd).length > 1e-4 else Vector((1, 0, 0))    # hinge axis: elbow angle negative = forward
    y = z.cross(x); M = Matrix((x, y, z)).transposed(); L_ = M.transposed() @ fd; el = math.atan2(L_.y, -L_.z)
    if el > 0: x = -x; y = z.cross(x); M = Matrix((x, y, z)).transposed(); L_ = M.transposed() @ fd; el = math.atan2(L_.y, -L_.z)
    geo = f.elbows[s].parent.rotation_euler.to_matrix(); piv.rotation_euler = (M @ geo.inverted()).to_euler(); f.elbows[s].rotation_euler = (el, 0, 0); f.props["hand" + s].rotation_euler = (0, 0, rad(hand))


def F1(cam, tgt):
    TZ = 1.72; C = Cam((.68, -7.1, 3.85), 0, 45, 400); Lt = [C.lan(305, 5, 180, .60), C.lan(235, 368, 60, .42), C.lan(628, 245, 66, .42), C.lan(1915, 255, 62, .42), C.lan(-35, 190, 50, .42)]
    c0 = C.plane(985, 935, TZ); R.build_room(E, lanterns=Lt, hero_table=dict(loc=(c0.x + .75, c0.y - 1.95), size=(3.2, 3.2), rot=-20, col="brown", corner=.2, z=TZ)); C.apply(cam, tgt, C.at(500, 500, 9.2), 4.0)
    g = FS.Figure("GRANDPA"); pose(g, C, 520, 662, 9.9, 16, (0, 0, 52)); g.expr("squint")
    t = FS.Figure("TEEN"); pose(t, C, 1575, 505, 9.9, -20, (4, 0, -24), sit=False); t.expr("smirk")
    g.rest("L", 42, 70); g.rest("R", -14, 68)
    pot = P.teapot("pot", None, .92); pot.rotation_euler = (0, rad(-24), 0); tipl = Vector((-1.12, 0, .49)); tip = C.at(1158, 752, 8.25); pot.location = tip - pot.rotation_euler.to_matrix() @ (tipl * .92)
    cp = P.cup("cup", None, .92); q = C.plane(1100, 1030, TZ); cp.location = q; P.stream("tea", tip, (q.x + .0, q.y, TZ + .44), r=.055)
    reach(t, "L", C.at(1345, 580, 8.6), 0, 60); reach(t, "R", C.at(1575, 575, 8.5), 0, 88); t.grip("L", 90, -70); t.grip("R", 90, -70)
    R.light_rig(C.loc, C.at(960, 560, 9.5), fill=680); return C


def F2(cam, tgt):
    TZ = 1.84; C = Cam((8.4, -8.9, 3.76), 45, 50, 380); Lt = [C.lan(1120, 40, 130, .60), C.lan(1030, 200, 86, .50), C.lan(965, 270, 52, .42), C.lan(163, 258, 76, .45), C.lan(-12, 182, 64, .45), C.lan(1945, 180, 70, .45)]
    tc = C.at(952, 700, 8.9 + 1.45); S = R.build_room(E, lanterns=Lt, hero_table=dict(loc=(tc.x, tc.y), size=(3.32, 2.9), rot=45, col="brown", corner=.10, th=.28, box_base=True, z=TZ), booth_right=.7); S["pennant"].location.z += .30; S["post-6.2"].hide_render = True; C.apply(cam, tgt, C.at(980, 480, 11.0), 4.0)
    n = FS.Figure("GRANDMA"); pose(n, C, 440, 608, 12.5, 24, (0, 0, 24), sit=False); n.expr("flat")
    g = FS.Figure("GRANDPA"); pose(g, C, 980, 606, 13.4, 0); g.expr("smile")
    t = FS.Figure("TEEN"); pose(t, C, 1600, 592, 11.7, -56, (0, 0, -14), sit=False); t.expr("smirk")
    n.rest("L", 20, 48, 0, 0, 0); n.rest("R", 0, 74, 8, 0, 0)
    g.rest("L", -12, 86); g.rest("R", -12, 86)
    t.rest("R", 0, 62, 0, 0, 0); t.rest("L", 0, 84, 0)
    q = C.plane(872, 850, TZ); pl = P.plate_bao("pb", None, 1.03, 4, .72); pl.location = q; pl.rotation_euler = (0, 0, C.yaw)
    q = C.plane(1272, 880, TZ); cp = P.cup("cup", None, .84); cp.location = q; P.steam("st", C.at(800, 790, 10.6), 2.0, 1.4, 45)
    k = FS.Figure("COOK", cid="MOM"); pose(k, C, 650, 545, 22.8, 130, sit=False)
    R.light_rig(C.loc, C.at(960, 560, 11)); return C


def F3(cam, tgt):
    TZ = 1.92; C = Cam((.81, -10.1, 3.76), 0, 50, 300); Lt = [C.lan(360, -40, 100, .6), C.lan(160, 172, 78, .45), C.lan(640, 70, 92, .5), C.lan(1370, 105, 90, .5), C.lan(-40, 20, 70, .5)]
    A = [C.plane(*q, TZ) for q in ((230, 838), (1230, 965), (1665, 822), (770, 770))]; m = sum(A, Vector()) / 4
    R.build_room(E, lanterns=Lt, hero_table=dict(loc=(m.x - .08, m.y), size=(3.95, 2.80), rot=-25, col="tan", corner=.24, th=.28, z=TZ), booth_right=.9); C.apply(cam, tgt, C.at(960, 500, 11.0), 4.5)
    o = FS.Figure("MOM"); pose(o, C, 315, 526, 11.4, 20, (0, 0, 40)); o.expr("smile")
    y = FS.Figure("GIRL"); y.root.scale = (.80,) * 3; pose(y, C, 922, 642, 12.6, 6, (0, -7, 8)); y.expr("grin")
    n = FS.Figure("GRANDMA"); pose(n, C, 1745, 546, 11.2, -22, (0, 0, -44)); n.expr("smile")
    o.rest("L", 18, 76, 0, 0, 0); o.rest("R", 0, 88, 0)
    n.rest("R", 20, 74, 0, 0, 0); n.rest("L", 0, 88, 0)
    reach(y, "R", C.at(1080, 590, 11.9), 180, 50); reach(y, "L", C.at(815, 728, 11.7), 0, 4)
    pp = P.paper("test", None, .50, .80); pp.location = C.at(1127, 530, 11.75); pp.rotation_euler = (0, rad(-13), 0)
    for i, (px, py, r, k) in enumerate(((585, 800, .60, 4), (932, 768, .61, 3), (1422, 810, .60, 2))): q = C.plane(px, py, TZ); pl = P.plate_bao(f"pb{i}", None, r, k, .55 if k > 2 else .60); pl.location = q
    R.light_rig(C.loc, C.at(960, 560, 11)); return C


def run(nm, mode):
    t0 = time.time(); d = mode == "draft"; k = os.environ.get("RES"); res = tuple(int(v) for v in k.split("x")) if k else (480, 270) if d else (960, 540)
    cam, tgt = E.reset_scene(res, engine="CYCLES", samples=16 if d else int(os.environ.get("SPP", 48))); FS.reset(); sc = bpy.context.scene
    sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0; cy = sc.cycles
    cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.denoiser = "OPENIMAGEDENOISE"; cy.sample_clamp_indirect = 4
    globals()[nm](cam, tgt); t1 = time.time(); fn = os.path.join(H, "work", f"{nm}_{mode}.png"); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); t2 = time.time()
    out = os.path.join(H, "work" if d else "", f"{nm}{'_d' if d else ''}.png"); grade(fn, out); print(f"{nm} build {t1 - t0:.0f}s render {t2 - t1:.1f}s -> {out}", flush=True)


if __name__ == "__main__":
    for nm in sys.argv[1].split(","): run(nm, sys.argv[2] if len(sys.argv) > 2 else "draft")
