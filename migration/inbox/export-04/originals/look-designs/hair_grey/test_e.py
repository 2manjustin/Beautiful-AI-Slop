"""test_e.py out.png - both hairs on design E's figures (adapter check): 3/4 and side for each"""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/snapE/skill/scripts"]
import bpy
from mathutils import Vector
from PIL import Image
import brick_engine as E, figure_sculpt as FS, figure_e as FE, hair as HG
W = 420; out = os.path.abspath(sys.argv[1]); sh = Image.new("RGB", (W * 4, W)); o0 = FE.Figure._shell
FE.Figure._shell = lambda self, *a, **k: HG.build(self.cid, (self.hw, self.hd, self.hh), self.hp) if self.cid in ("GRANDPA", "GRANDMA") else o0(self, *a, **k)
for j, cid in enumerate(("GRANDPA", "GRANDMA")):
    cam, tgt = E.reset_scene((W, W), 24, "CYCLES", 20); FS.reset(); sc = bpy.context.scene; sc.view_settings.view_transform = "Khronos PBR Neutral"; cam.constraints.clear(); f = FE.Figure(cid); bpy.context.view_layer.update(); c = f.hp.matrix_world.translation + Vector((0, 0, .85))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.6, .48, .36, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .5
    for loc, en, sz in (((-1.5, -3.2, 4.2), 200, 1.6), ((3, -2.6, 1.6), 60, 2.5)):
        l = bpy.data.lights.new("l", "AREA"); l.energy = en; l.size = sz; o = bpy.data.objects.new("l", l); o.location = c + Vector(loc); o.rotation_euler = (c - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    cam.data.lens = 66; cam.location = c + Vector((0, -4.8, .1)); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    for i, y in enumerate((45, -50)): f.head.rotation_euler = (0, 0, math.radians(y)); sc.render.filepath = out + ".tmp.png"; bpy.ops.render.render(write_still=True); sh.paste(Image.open(out + ".tmp.png").convert("RGB"), ((j * 2 + i) * W, 0))
os.remove(out + ".tmp.png"); sh.save(out); print("done")
