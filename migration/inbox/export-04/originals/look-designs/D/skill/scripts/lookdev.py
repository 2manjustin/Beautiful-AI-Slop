"""lookdev.py - rebuild the three target frames.  python lookdev.py OUT F1|F2|F3|C_<ID> W SPP [overlay]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import brick_engine as E, room as R, figure_b as F, props_b as P
rad = math.radians
def camera(cam, pos, yh, yaw=0., lens=40, focus=7.4, fstop=.35):
    """level camera at pos looking +Y; yh = horizon row in the 1920x1080 original (lens shift, no pitch)."""
    cam.constraints.clear(); cam.location = pos; cam.rotation_euler = (rad(90), 0, rad(yaw)); d = cam.data; d.lens = lens; d.shift_y = (yh - 540) / 1920; d.dof.focus_object = None; d.dof.focus_distance = focus; d.dof.aperture_fstop = fstop; d.dof.use_dof = True
def seat(f, x, y, rot, z=0.):
    f.root.location = (x, y, R.SEAT - f.hips_z + z); f.root.rotation_euler = (0, 0, rad(rot))
    for s in "LR": f.legs[s].rotation_euler = (rad(-88 if z < .3 else -48), 0, 0)
    if hasattr(f, "apron"): f.apron.rotation_euler = (rad(-62), 0, 0)
def stand(f, x, y, rot, z=0.): f.root.location = (x, y, z); f.root.rotation_euler = (0, 0, rad(rot))
def look(f, yaw, pitch=0, roll=0): f.head.rotation_euler = (rad(pitch), rad(roll), rad(yaw))
def hand(f, s, kind, wrist, pole, fwd, up=(0, 0, 1)):
    e = f.place(s, kind, wrist, fwd, up)
    if e > .03: print(f"REACH {f.name} {s} short by {e:.2f}")
def body(f, x, y, z, yaw, head, pitch=0, roll=0, legs=-88):
    """hips at (x, y, z) - solved from pixel features of the original (w/fit.py)."""
    f.root.location = (x, y, z - f.hips_z); f.root.rotation_euler = (0, 0, rad(yaw)); look(f, head, pitch, roll)
    for s in "LR": f.legs[s].rotation_euler = (rad(legs), 0, 0)
    if hasattr(f, "apron") and legs: f.apron.rotation_euler = (rad(legs * .7), 0, 0)
DN = (0, 0, -1)
def lanto(S, i, x, y, z, s=1.0):
    o = S["lantern_objs"][i].parent; o.location = (x, y, z); o.scale = (s,) * 3; S["lanterns"][i].location = (x, y, z - .2)
def lan(S, i, dx=0, dy=0, dz=0):
    o = S["lantern_objs"][i].parent; v = Vector((dx, dy, dz)); o.location += v; S["lanterns"][i].location += v
def F1(S, cam):
    camera(cam, (0, -8.0, 3.72), 530, focus=7.0, fstop=.42); T = R.TABLE; S["table"].location = (.75, -2.85, 0); next(c for c in S["table"].children if "_top" in c.name).data.materials[0] = R.tabletop("wood")
    g = F.Figure("GRANDPA"); body(g, -1.60, -.15, 1.60, 47, 21, -2); g.show_face("half")
    hand(g, "L", "mitt", (-1.80, -1.54, T + .07), DN, (.93, -.20, -.02)); hand(g, "R", "mitt", (-.42, -.32, T + .14), DN, (.95, -.22, -.02))
    l = F.Figure("TEEN"); body(l, 2.17, -.45, 2.02, -26, -32, 6, 0, 0); l.show_face("smirk")
    pot = P.teapot("pot", handle=False); pot.location = (1.12, -1.95, 3.71); pot.scale = (.80,) * 3; pot.rotation_euler = (0, rad(-25), 0)
    hand(l, "L", "mitt", (.99, -1.02, 3.36), DN, (.62, 0, .75), (-.75, 0, .6)); hand(l, "R", "mitt", (2.12, -1.22, 3.62), DN, (-.97, 0, .16), (.2, 0, 1)); lan(S, 0, 0, 0, .15); lanto(S, 1, -4.75, 6, 4.77, .62); lanto(S, 4, 6.73, 7.2, 5.68, .62)
    P.cup("cup", None, (.42, -1.95, T), s=.97); bpy.context.view_layer.update(); tip = bpy.data.objects[pot["tip"]].matrix_world.translation; P.stream("tea", tip, (.41, -1.96, T + .39)); return [g, l]
def F2(S, cam):
    X = R.KX; T = R.TABLE; camera(cam, (X, -8.3, 3.62), 486, focus=8.0, fstop=.62); S["key"].data.energy *= .87; S["fill"].data.energy *= .9; lan(S, 0)
    n = F.Figure("GRANDMA"); body(n, X - 2.12, .62, 1.83, 37, 16, 5, 3, 0); n.show_face("lips")
    hand(n, "L", "grip", (X - 2.26, -.75, 2.36), DN, (.90, -.40, -.05)); hand(n, "R", "mitt", (X - 1.36, .45, 2.44), DN, (.65, -.45, .55))
    g = F.Figure("GRANDPA"); body(g, X, 2.36, 1.46, 5, 1, 3); g.show_face("smile")
    for s, x in (("L", -1.08), ("R", 1.18)): hand(g, s, "mitt", (X + x, 1.30, T + .20), DN, (0, -1, -.30))
    l = F.Figure("TEEN"); body(l, X + 2.42, -.16, 1.62, -76, 10, 7, 0, 0); l.show_face("smirk")
    hand(l, "L", "mitt", (X + 1.62, .55, T + .27), DN, (-1, -.1, -.02)); hand(l, "R", "grip", (X + 1.80, -1.60, 2.16), DN, (-.97, -.05, .20))
    P.bao_plate("bao", None, (X - .28, -.72, T), "four", .86, .36); P.cup("cup", None, (X + 1.13, -.62, T), s=.92, tea=False); P.steam("st", (X - .75, -.35, T + .45), cam.location, 1.5, 1.0); return [n, g, l]
def F3(S, cam):
    T = R.TABLE; camera(cam, (.12, -9.7, 3.66), 479, focus=8.6, fstop=.45); S["table"].location = (-.20, -.37, 0); S["table"].scale = (1.163, 1.083, 1); S["key"].data.energy *= .91; S["fill"].data.energy *= .95; lan(S, 0, 0, 0, .8); lan(S, 4, 0, 0, .45); lanto(S, 2, -2.03, 4.0, 6.25, .67); lanto(S, 1, -5.7, 6, 5.97, .9); S["pennant_obj"].scale = (1.12,) * 3; S["pennant_obj"].location.z += .34
    R.loft("end_pad", [(0, 1.5, .8), (2.74, 1.5, .8)], R.leather(), None, .25, .25, .05, (3.02, -4.75, 0))
    m = F.Figure("MOM"); body(m, -2.44, -1.20, 2.09, 48, 4, 2, -3, -60); m.show_face("smile")
    hand(m, "L", "grip", (-2.30, -2.16, 2.50), DN, (.90, -.25, -.18)); hand(m, "R", "grip", (-1.30, -.85, 2.70), DN, (.85, -.45, -.10))
    k = F.Figure("GIRL"); body(k, -.18, .88, 1.85, 14, 5, 0, -11); k.show_face("grin")
    hand(k, "R", "claw", (.66, .24, 2.90), DN, (.15, -.2, 1), (.95, -.2, 0)); hand(k, "L", "mitt", (-.62, .10, T + .28), DN, (.6, -.7, 0))
    p = P.paper("test", None, (.98, .10, 3.03), .82); p.rotation_euler = (rad(-6), rad(-14), rad(4))
    n = F.Figure("GRANDMA"); body(n, 3.37, -.85, 2.09, -40, -25, 2, 0, -60); n.show_face("smile")
    hand(n, "L", "mitt", (2.16, -.85, 2.64), DN, (-.93, -.30, -.10)); hand(n, "R", "grip", (3.50, -2.10, 2.62), DN, (-.90, -.30, -.25))
    P.bao_plate("ba", None, (-1.42, -1.42, T), "mom", .66, .285); P.bao_plate("bb", None, (-.13, -.15, T), "three", .66, .27); P.bao_plate("bc", None, (1.70, -1.42, T), "two", .66, .30); return [m, k, n]
def CH(cid):
    def f(S, cam):
        camera(cam, (.0, -6.0, 3.5), 540, focus=5.1, fstop=.5); S["table"].location = (0, -40, 0); o = F.Figure(cid); stand(o, 0, -.4, float(os.environ.get('YAW', 24)), 3.55 - o.head_z); o.show_face("smile"); return [o]
    return f
SHOTS = {"F1": F1, "F2": F2, "F3": F3, **{"C_" + c: CH(c) for c in F.SPEC}}
def outline(path, sh):   # GPU-free check: projected mesh points over the original frame
    from PIL import Image; from bpy_extras.object_utils import world_to_camera_view as W
    im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../target", {"F1": "t197.5", "F2": "t211", "F3": "t44.5"}[sh] + ".png")).convert("RGB").resize((960, 540)); sc = bpy.context.scene; bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or any(k in o.name for k in ("wall_front", "wall_right", "floor", "ceiling", "_f_", "cook", "_fr", "kw_")): continue
        col = (0, 255, 255) if any(k in o.name for k in ("TEEN", "GRANDPA", "GP_", "MOM", "MEI", "GIRL", "GRANDMA", "NN_")) else (80, 255, 80) if any(k in o.name for k in ("lan", "pen", "col", "rail", "bA", "bB")) else (255, 255, 0)
        n = len(o.data.vertices); st = max(1, n // 400)
        for i in range(0, n, st):
            c = W(sc, sc.camera, o.matrix_world @ o.data.vertices[i].co)
            if c.z > .1 and 0 < c.x < 1 and 0 < c.y < 1: im.putpixel((int(c.x * 959), int((1 - c.y) * 539)), col)
    im.save(path)
def finish(raw, out):
    """gentle grade: halation around lanterns, soft vignette."""
    import numpy as np; from PIL import Image, ImageFilter
    im = Image.open(raw).convert("RGB"); a = np.asarray(im).astype(np.float32) / 255; w, h = im.size
    hi = Image.fromarray((np.clip((a - .72) / .28, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 60)); a = 1 - (1 - a) * (1 - np.asarray(hi).astype(np.float32) / 255 * .22)
    l = a.mean(-1, keepdims=True); a = a + (l - a) * .06; a = .012 + a * .988
    y, x = np.mgrid[0:h, 0:w]; r = ((x / w - .5) ** 2 + (y / h - .5) ** 2) * 2; a *= (1 - .22 * r ** 1.3)[..., None]; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out); os.remove(raw)
def main():
    out, sh, w, spp = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.environ.setdefault("BRICK_VIEW", "Khronos PBR Neutral")
    cam, tgt = E.reset_scene((w, w * 9 // 16), 24, "CYCLES", spp); sc = bpy.context.scene; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8; sc.cycles.sample_clamp_indirect = 4
    S = R.build_room(E); SHOTS[sh](S, cam); bpy.context.view_layer.update()
    if len(sys.argv) > 5 and sys.argv[5] == "overlay": outline(out, sh); return
    raw = out + ".raw.png"; sc.render.filepath = raw; bpy.ops.render.render(write_still=True); finish(raw, out)
if __name__ == "__main__": main()
