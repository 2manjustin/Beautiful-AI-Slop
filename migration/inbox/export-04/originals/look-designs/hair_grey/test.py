"""test.py CID out.png yaws(comma) [W SPP pitch]  - head close-ups on D's own head and face, neutral warm light"""
import sys, os, math, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/snapD/skill/scripts"]
import bpy, numpy as np
from mathutils import Vector
import brick_engine as E, figure_b as F, hair as HG
cid, out, yaws = sys.argv[1], os.path.abspath(sys.argv[2]), [float(v) for v in sys.argv[3].split(",")]; W = int(sys.argv[4]) if len(sys.argv) > 4 else 420; S = int(sys.argv[5]) if len(sys.argv) > 5 else 24
t = time.time(); V, _ = HG.mesh_data(cid); print("mesh", len(V), "%.1fs" % (time.time() - t), V.min(0).round(2), V.max(0).round(2))
cam, tgt = E.reset_scene((W, W), 24, "CYCLES", S); sc = bpy.context.scene; sc.view_settings.view_transform = "Khronos PBR Neutral"; cam.constraints.clear()
orig = F.Figure._shell
def shell(self, name, m, hp, key=None, *a):
    if name in ("GP_hair", "NN_hair"): return HG.build(cid, (self.hw, self.hd, self.hh), hp)
    return orig(self, name, m, hp, key, *a)
F.Figure._shell = shell; f = F.Figure(cid); bpy.context.view_layer.update(); c = f.hp.matrix_world.translation + Vector((0, 0, .78))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .42, .28, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
for loc, en, sz, col in (((-1.5, -3.2, 4.2), 210, 1.6, (1, .90, .78)), ((3, -2.6, 1.6), 60, 2.5, (1, .8, .62)), ((.5, 3.2, 3.2), 120, 1.5, (1, .72, .5))):
    l = bpy.data.lights.new("l", "AREA"); l.energy = en; l.size = sz; l.color = col; o = bpy.data.objects.new("l", l); o.location = c + Vector(loc); o.rotation_euler = (c - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
cam.data.lens = 70; from PIL import Image; sh = Image.new("RGB", (W * len(yaws), W))
for i, y in enumerate(yaws):
    f.root.rotation_euler = (0, 0, math.radians(y)); cam.location = c + Vector((0, -4.6, .12)); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = out + ".tmp.png"; bpy.ops.render.render(write_still=True); sh.paste(Image.open(out + ".tmp.png").convert("RGB"), (i * W, 0))
os.remove(out + ".tmp.png"); sh.save(out); print("done %.1fs" % (time.time() - t))
