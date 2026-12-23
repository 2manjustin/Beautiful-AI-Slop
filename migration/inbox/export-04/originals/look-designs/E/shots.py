"""python shots.py F1[,F2,F3] [draft|final] : recreates the three target frames with the design-A room, props and cast."""
import sys, os, math, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "skill", "scripts")); sys.path.insert(0, H)
import bpy
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, figure_e as FE, room as R, props_a as P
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
        for s in "LR": f.legs[s].rotation_euler = (rad(-42), 0, 0)       # knees kept under the table line


def hold(f, C, side, px, py, depth, fwd=None, up=(0, 0, 1), pole=(0, 0, -1), follow=0, kind="mitt"):
    """wrist at a target pixel/depth, elbow towards `pole`; the hand continues the forearm unless fwd is given. (right, away, up) axes"""
    f.set_hand(side, kind); w = lambda v: C.r * v[0] + C.fw * v[1] + Vector((0, 0, v[2])); e = f.reach(side, C.at(px, py, depth), w(pole)); fa = (f.props["hand" + side].matrix_world.translation - f.elbows[side].matrix_world.translation).normalized()
    f.orient_hand(side, fa if fwd is None else w(fwd).normalized().lerp(fa, follow), w(up))
    if e > .03: print(f"  {f.name} {side} short by {e:.2f}")


def rest(f, C, side, ang, dist=.70, dz=.72, up=(0, 0, 1), fwd=None, kind="mitt", follow=0):
    """arm hangs from a square shoulder, forearm level, pointing `ang` deg from the camera direction (+ = frame right)"""
    bpy.context.view_layer.update(); S = f.arms[side].matrix_world.translation; k = f.root.scale.x; p = S + (C.r * math.sin(rad(ang)) - C.fw * math.cos(rad(ang))) * dist * k - Vector((0, 0, dz * k)); v = p - C.loc; d = v.dot(C.fw); px, py = 960 + v.dot(C.r) / d * C.f, C.h - v.z / d * C.f
    hold(f, C, side, px, py, d, fwd, up, follow=follow, kind=kind); print(f"  {f.name} {side} wrist px {px:.0f},{py:.0f} z {p.z:.2f}")


def dim(k, *ids):
    """turn down the glow light of single lanterns that hang close to a head"""
    for i in ids: bpy.data.objects[f"lan{i}_light"].data.energy *= k


def wash(R, e):
    """even warm light on the far wall instead of spot pools"""
    for o in bpy.data.objects:
        if o.name.startswith("down"): o.data.energy *= .55; o.data.spot_size = rad(150); o.data.spot_blend = 1
    for x in (-3.5, 5.5):
        l = bpy.data.lights.new("wash", "AREA"); l.energy = e; l.size = 5; l.color = (1, .66, .42); o = bpy.data.objects.new("wash", l); o.location = (x, 5.6, 4.6); o.rotation_euler = (rad(82), 0, 0); bpy.context.scene.collection.objects.link(o)


def ambient(v): bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = v


def F1(cam, tgt):
    TZ = 1.70; C = Cam((.68, -7.1, 3.85), 0, 45, 400); Lt = [C.lan(305, -28, 180, .60), C.lan(235, 368, 60, .34), C.lan(628, 245, 66, .42), C.lan(1915, 255, 62, .42), C.lan(-35, 190, 50, .42)]
    c0 = C.plane(985, 925, TZ); R.build_room(E, lanterns=Lt, hero_table=dict(loc=(c0.x + .55, c0.y - 2.0), size=(3.4, 3.4), rot=-26, col="brown", corner=.2, z=TZ), wall_rot=20, drop=.65, tilt=8); C.apply(cam, tgt, C.at(500, 500, 9.2), .75)
    g = FE.Figure("GRANDPA"); g.root.scale = (.935,) * 3; pose(g, C, 490, 655, 9.45, 22, (0, 0, 41)); g.expr("half")
    t = FE.Figure("TEEN"); t.root.scale = (.955,) * 3; pose(t, C, 1556, 500, 9.6, -20, (4, 0, -29), sit=False); t.expr("smirk")
    rest(g, C, "L", 60, .88, .85, fwd=(.96, -.28, 0), kind="slab"); rest(g, C, "R", 44, .74, .81, fwd=(.96, -.28, 0), follow=.4, kind="slab")
    pot = P.teapot("pot", None, .92); pot.rotation_euler = (0, rad(-24), 0); tipl = Vector((-1.12, 0, .49)); tip = C.at(1158, 748, 8.25); pot.location = tip - pot.rotation_euler.to_matrix() @ (tipl * .92)
    cp = P.cup("cup", None, .90); q = C.plane(1100, 1030, TZ); cp.location = q; P.stream("tea", tip, (q.x + .0, q.y, TZ + .44), r=.055)
    hold(t, C, "R", 1655, 545, 8.62, (-1, -.05, -.10), (0, -.25, 1), pole=(.55, .1, -.8), kind="flat"); hold(t, C, "L", 1275, 640, 8.75, (.62, -.05, .70), (-.7, -.25, .6), pole=(-.35, 0, -1), kind="flat")
    R.light_rig(C.loc, C.at(960, 560, 9.5), fill=740); dim(.25, 0, 1); bpy.data.objects['lan1_paper']['glow'] = .5; ambient(.42); return C


def F2(cam, tgt):
    TZ = 1.84; C = Cam((8.4, -8.9, 3.76), 45, 50, 380); Lt = [C.lan(1120, 40, 130, .60), C.lan(1030, 200, 86, .50), C.lan(965, 270, 52, .42), C.lan(163, 258, 76, .45), C.lan(-12, 182, 64, .45), C.lan(1945, 180, 70, .45)]
    tc = C.at(952, 700, 8.9 + 1.45); S = R.build_room(E, lanterns=Lt, hero_table=dict(loc=(tc.x, tc.y), size=(3.32, 2.9), rot=45, col="brown", corner=.10, th=.28, box_base=True, z=TZ), booth_right=.7); S["pennant"].location.z += .36; S["post-6.2"].hide_render = True; C.apply(cam, tgt, C.at(980, 480, 12.2), .70)
    b0, b1 = C.at(118, 560, 18.3), C.at(-330, 560, 18.3); R.booth("backL", [(b0.x, b0.y), (b1.x, b1.y)]); q = C.at(-50, 600, 16.6); R.table("backT", (q.x, q.y), (2.0, 1.3), 45, "brown", z=2.0, corner=.12)
    q = C.at(62, 330, 20.0); R.framed("sideart", "scroll_cream", tuple(q), .62, 1.45, None, 45, False)
    n = FE.Figure("GRANDMA"); pose(n, C, 432, 588, 12.4, 32, (0, 0, 24), sit=False); n.expr("lips")
    g = FE.Figure("GRANDPA"); pose(g, C, 978, 600, 13.4, 0); g.expr("smile")
    t = FE.Figure("TEEN"); pose(t, C, 1600, 588, 11.7, -64, (0, 0, -10), sit=False); t.expr("smirk")
    rest(n, C, "L", 40, .55, .80, up=(-.45, -.45, -.75), fwd=(.75, -.45, -.35)); hold(n, C, "R", 634, 812, 11.65, (.72, -.1, .62), (-.62, -.12, .74), pole=(.1, .2, -1))
    rest(g, C, "L", 6, .70, .64, kind="flat"); rest(g, C, "R", -6, .70, .64, kind="flat")
    rest(t, C, "R", -80, .86, .84); rest(t, C, "L", -85, .50, .66)
    q = C.plane(872, 850, TZ); pl = P.plate_bao("pb", None, 1.03, 4, .72); pl.location = q; pl.rotation_euler = (0, 0, C.yaw)
    q = C.plane(1272, 880, TZ); cp = P.cup("cup", None, .84); cp.location = q; P.steam("st", C.at(800, 790, 10.6), 2.0, 1.4, 45)
    k = FE.Figure("COOK", cid="MOM"); k.root.scale = (.62,) * 3; pose(k, C, 672, 505, 22.8, 140, sit=False)
    for nm, px, py, w, h in (("scroll_art", 1300, 372, .62, .95), ("scroll_cream", 1262, 462, .34, .62)):      # posters on the tan wall right of Grandpa
        a = C.at(px, py, 10) - C.loc; k_ = (9.90 - C.loc.y) / a.y; q = C.loc + a * k_; R.framed("po" + str(px), nm, tuple(q), w, h, None, 0, False)
    a = C.at(1330, 330, 10) - C.loc; q = C.loc + a * ((9.0 - C.loc.y) / a.y); l = bpy.data.lights.new("wallwash", "AREA"); l.energy = 50; l.size = 1.4; l.color = (1, .72, .48); lo = bpy.data.objects.new("wallwash", l); lo.location = (q.x, 7.6, 5.2); lo.rotation_euler = (Vector((q.x, 10, 3.9)) - lo.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(lo)
    R.light_rig(C.loc, C.at(960, 560, 11), fill=650); ambient(.44); return C


def F3(cam, tgt):
    TZ = 1.92; C = Cam((.81, -10.1, 3.76), 0, 50, 300); Lt = [C.lan(360, -40, 100, .6), C.lan(160, 172, 78, .45), C.lan(640, 70, 92, .5), C.lan(1370, 105, 90, .5), C.lan(-40, 20, 70, .5)]
    A = [C.plane(*q, TZ) for q in ((230, 838), (1230, 965), (1665, 822), (770, 770))]; m = sum(A, Vector()) / 4
    R.build_room(E, lanterns=Lt, hero_table=dict(loc=(m.x - .08, m.y), size=(3.95, 2.80), rot=-25, col="tan", corner=.24, th=.28, z=TZ), booth_right=1.7, wall_rot=20, booth_left=.9, drop=.45, tilt=7); C.apply(cam, tgt, C.at(960, 500, 11.3), .85)
    o = FE.Figure("MOM"); pose(o, C, 305, 522, 11.4, 18, (0, 0, 32)); o.expr("smile")
    y = FE.Figure("GIRL"); y.root.scale = (.86,) * 3; pose(y, C, 922, 640, 12.6, 6, (0, -7, 8)); y.expr("grin")
    n = FE.Figure("GRANDMA"); pose(n, C, 1745, 542, 11.4, -20, (0, 0, -42)); n.expr("smile")
    rest(o, C, "L", 54, .88, .74, fwd=(.90, -.34, -.10), kind="slab"); hold(o, C, "R", 566, 750, 10.65, pole=(.12, .25, -1), kind="slab")
    rest(n, C, "R", -42, .58, .74); hold(n, C, "L", 1490, 738, 10.65, (-.95, -.25, 0), pole=(.1, .2, -1), kind="slab")
    hold(y, C, "R", 1112, 648, 12.0, (.10, 0, 1), (.3, .9, 0), pole=(.8, .1, -.8)); rest(y, C, "L", 15, .40, .44)
    pp = P.paper("test", None, .54, .84); pp.location = C.at(1127, 530, 11.95); pp.rotation_euler = (0, rad(-13), 0)
    for i, (px, py, r, k) in enumerate(((585, 800, .60, 4), (932, 768, .61, 3), (1422, 810, .60, 2))): q = C.plane(px, py, TZ); pl = P.plate_bao(f"pb{i}", None, r, k, .45 if k > 2 else .48); pl.location = q
    R.light_rig(C.loc, C.at(960, 560, 11), key=470, key_off=1.0); wash(R, 32); ambient(.30); return C


def run(nm, mode):
    t0 = time.time(); d = mode == "draft"; k = os.environ.get("RES"); res = tuple(int(v) for v in k.split("x")) if k else (480, 270) if d else (960, 540)
    cam, tgt = E.reset_scene(res, engine="CYCLES", samples=16 if d else int(os.environ.get("SPP", 48))); FS.reset(); sc = bpy.context.scene
    sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = 0; cy = sc.cycles
    cy.max_bounces = 5; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.denoiser = "OPENIMAGEDENOISE"; cy.sample_clamp_indirect = 4
    globals()[nm](cam, tgt); t1 = time.time(); fn = os.path.join(H, "work", f"{nm}_{mode}.png"); sc.render.filepath = fn; bpy.ops.render.render(write_still=True); t2 = time.time()
    out = os.path.join(H, "work" if d else "", f"{nm}{'_d' if d else ''}.png"); grade(fn, out, lift={"F1": .030, "F2": .020}.get(nm, 0)); print(f"{nm} build {t1 - t0:.0f}s render {t2 - t1:.1f}s -> {out}", flush=True)


if __name__ == "__main__":
    for nm in sys.argv[1].split(","): run(nm, sys.argv[2] if len(sys.argv) > 2 else "draft")
