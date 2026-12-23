"""shot.py F1|F2|F3 x0,y0,x1,y1 out.png [spp] - design D's own scene and light, hair swapped for ours, only the crop (1920x1080 px) rendered"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/snapD/skill/scripts"]; os.environ.setdefault("BRICK_VIEW", "Khronos PBR Neutral")
import bpy, brick_engine as E, room as R, figure_b as F, lookdev as LD, hair as HG
sh, box, out = sys.argv[1], [int(v) for v in sys.argv[2].split(",")], os.path.abspath(sys.argv[3]); spp = int(sys.argv[4]) if len(sys.argv) > 4 else 24
o0 = F.Figure._shell
def shell(self, name, m, hp, key=None, *a): return HG.build({"GP_hair": "GRANDPA", "NN_hair": "GRANDMA"}[name], (self.hw, self.hd, self.hh), hp) if name in ("GP_hair", "NN_hair") else o0(self, name, m, hp, key, *a)
F.Figure._shell = shell
cam, tgt = E.reset_scene((1920, 1080), 24, "CYCLES", spp); sc = bpy.context.scene; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8; sc.cycles.sample_clamp_indirect = 4
S = R.build_room(E); LD.SHOTS[sh](S, cam); r = sc.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / 1920, box[2] / 1920, 1 - box[3] / 1080, 1 - box[1] / 1080
r.filepath = out + ".raw.png"; bpy.ops.render.render(write_still=True); LD.finish(r.filepath, out)
