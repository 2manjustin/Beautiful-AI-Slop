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
def F1(S, cam):
    camera(cam, (0, -8.0, 3.72), 530, focus=7.3, fstop=.55); T = R.TABLE; S["table"].location = (.75, -2.85, 0); S["table"].children[0].data.materials[0] = R.tabletop("wood")
    g = F.Figure("GRANDPA"); seat(g, -1.52, -.55, 22); look(g, 44); g.show_face("half")
    hand(g, "L", "mitt", (-1.60, -1.50, T + .22), (-.7, .3, -1), (.95, -.25, -.03)); hand(g, "R", "mitt", (-.40, -1.10, T + .22), (.5, .5, -1), (.88, -.42, -.03))
    l = F.Figure("TEEN"); stand(l, 2.18, .05, -34, .44); look(l, -4); l.show_face("smirk")
    pot = P.teapot("pot", handle=False); pot.location = (1.22, -1.50, 3.72); pot.scale = (.86,) * 3; pot.rotation_euler = (0, rad(-24), 0)
    hand(l, "L", "grip", (.90, -.86, 3.30), (-.9, .3, -.6), (.72, -.25, .45), (-.4, -.1, 1)); hand(l, "R", "grip", (2.08, -.90, 3.42), (1, .35, -.25), (-.98, -.12, .12), (.1, 0, 1))
    P.cup("cup", None, (.44, -1.72, T)); bpy.context.view_layer.update(); tip = bpy.data.objects[pot["tip"]].matrix_world.translation; P.stream("tea", tip, (.42, -1.74, T + .40)); return [g, l]
def F2(S, cam):
    X = R.KX; T = R.TABLE; camera(cam, (X, -8.3, 3.62), 486, focus=7.9, fstop=.6)
    n = F.Figure("GRANDMA"); stand(n, X - 2.02, .0, 34, .42); look(n, 24); n.show_face("lips")
    hand(n, "L", "claw", (X - 2.12, -.95, 2.48), (-.8, .4, -1), (.70, -.25, -.45), (.1, -1, .2)); hand(n, "R", "claw", (X - 1.22, -.22, 2.60), (.4, .5, -1), (.55, -.25, .55), (.2, -1, .2))
    g = F.Figure("GRANDPA"); seat(g, X + .08, 1.75, 0, .02); look(g, 0); g.show_face("smile")
    for s, x in (("L", -1.02), ("R", 1.02)): hand(g, s, "mitt", (X + .08 + x, .75, T + .27), (.5 * (1 if s == "R" else -1), .5, -1), (-.2 * x, -1, -.05))
    l = F.Figure("TEEN"); stand(l, X + 2.42, -.10, -58, -.06); look(l, -4); l.show_face("smirk")
    hand(l, "L", "mitt", (X + 1.98, -.10, T + .28), (.2, .5, -1), (-.9, -.3, -.05)); hand(l, "R", "grip", (X + 2.06, -1.42, T + .22), (.6, .2, -1), (-.90, -.05, -.30), (0, -.15, 1))
    P.bao_plate("bao", None, (X - .28, -.72, T), "four", .86, .36); P.cup("cup", None, (X + 1.13, -.62, T), s=.92, tea=False); P.steam("st", (X - .75, -.35, T + .45), cam.location, 1.5, 1.0); return [n, g, l]
def F3(S, cam):
    S["key"].data.energy *= 1.28; T = R.TABLE; camera(cam, (.12, -9.7, 3.66), 479, focus=8.6, fstop=.65); S["table"].location = (.15, -.92, 0)
    R.loft("end_pad", [(0, 1.5, .8), (2.74, 1.5, .8)], R.leather(), None, .25, .25, .05, (3.02, -4.75, 0))
    m = F.Figure("MOM"); seat(m, -2.76, -1.25, 38, .44); look(m, 20); m.show_face("smile")
    hand(m, "L", "claw", (-2.52, -2.05, T + .26), (-.9, .2, -1), (.85, -.40, -.05)); hand(m, "R", "claw", (-1.80, -1.00, T + .26), (.5, .3, -1), (.85, -.35, -.03))
    k = F.Figure("GIRL"); seat(k, -.20, 1.55, 8, .24); look(k, 6, 0, -5); k.show_face("grin")
    hand(k, "R", "claw", (.72, 1.10, 3.05), (.9, .1, -.8), (.15, -.2, 1), (.95, -.2, 0)); hand(k, "L", "claw", (-.80, .95, T + .28), (-.7, .3, -1), (.7, -.6, 0))
    p = P.paper("test", None, (.96, .72, 3.18), 1.02); p.rotation_euler = (rad(-6), rad(13), rad(4))
    n = F.Figure("GRANDMA"); seat(n, 3.12, -1.40, -44, .58); look(n, -14); n.show_face("smile")
    hand(n, "L", "claw", (2.28, -1.00, T + .30), (.6, .4, -1), (-.9, -.25, -.05)); hand(n, "R", "claw", (3.25, -2.35, T + .28), (.7, .3, -1), (-.75, -.45, -.2))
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
