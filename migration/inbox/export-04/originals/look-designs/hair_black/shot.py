"""python shot.py D|E view[,view..] [spp]  -> w/<view>.png : crops of the heads with hair.py, lit like the frame.  Views: V below."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + "/snapD/skill/scripts"]
import bpy, numpy as np
import brick_engine as E, room as R, figure_b as F, lookdev as LD, hair
from PIL import Image
os.environ.setdefault("BRICK_VIEW", "Khronos PBR Neutral")
def patch(c): return lambda self, hp: hair.build(c, (self.hw, self.hh, self.hd), hp)
if os.environ.get("OLD") is None:
    for c in ("TEEN", "MOM", "GIRL"): setattr(F.Figure, "_hair_" + c, patch(c))
# view: scene, crop box in 1920x1080 px, (character, expression, head yaw, pitch, camera height offset)
V = {"leo1": ("F1", (1280, 20, 1800, 540)), "leo2": ("F2", (1330, 40, 1830, 540)), "mom": ("F3", (0, 20, 520, 540)), "mei": ("F3", (640, 300, 1180, 840)),
     "leo_f": ("TEEN", 4), "leo_b": ("TEEN", 122), "leo_l": ("TEEN", 40), "mom_f": ("MOM", 0), "mom_w": ("MOM", -34), "mom_b": ("MOM", 150), "mei_f": ("GIRL", 0), "mei_s": ("GIRL", -48), "mei_b": ("GIRL", 140)}
for c in ("TEEN", "MOM", "GIRL"):
    for a in (0, 45, 90, 135, 180, -45, -90, -135): V[f"{c}_{a}"] = (c, a)
def grade(raw, out):
    from PIL import ImageFilter
    a = np.asarray(Image.open(raw).convert("RGB")).astype(np.float32) / 255; l = a.mean(-1, keepdims=True); a = a + (l - a) * .06; a = .012 + a * .988; Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(out); os.remove(raw)
def scene(sh, box, spp, outs):
    cam, tgt = E.reset_scene((1920, 1080), 24, "CYCLES", spp); sc = bpy.context.scene; c = sc.cycles; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.sample_clamp_indirect = 4
    S = R.build_room(E)
    if sh in LD.SHOTS: LD.SHOTS[sh](S, cam)
    else: os.environ["YAW"] = str(box[0]); LD.CH(sh)(S, cam)
    bpy.context.view_layer.update(); r = sc.render; r.use_border = r.use_crop_to_border = True
    for name, b in outs:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b[0] / 1920, b[2] / 1920, 1 - b[3] / 1080, 1 - b[1] / 1080
        r.filepath = f"{HERE}/w/{name}.raw.png"; bpy.ops.render.render(write_still=True); grade(r.filepath, f"{HERE}/w/{name}.png")
if __name__ == "__main__":
    todo = sys.argv[2].split(","); spp = int(sys.argv[3]) if len(sys.argv) > 3 else 20; tag = os.environ.get("TAG", ""); by = {}
    for n in todo: sh, b = V[n]; by.setdefault((sh, b if not isinstance(b, tuple) else 0), []).append((n + tag, b if isinstance(b, tuple) else (600, 130, 1320, 850)))
    for (sh, yaw), outs in by.items(): scene(sh, (yaw,), spp, outs)
