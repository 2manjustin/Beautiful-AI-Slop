"""cupcheck.py SCENE_FOLDER.. : is the look's cup in the finished shot, would contacts.py see it, and how near do hands, forearms and the laptop come to it (box distance, every frame)"""
import bpy, sys, glob, numpy as np; from mathutils import Vector
for d in sys.argv[1:]:
    p = [q for q in glob.glob(d + "/pack/*.blend")][0]; bpy.ops.wm.open_mainfile(filepath=p); sc = bpy.context.scene; sc.frame_set(1)
    new = [o for o in bpy.data.objects if o.type == "MESH" and any(k in o.name.lower() for k in ("cup", "tea", "mug"))]
    def box(o): c = np.array([o.matrix_world @ Vector(v) for v in o.bound_box]); return c.min(0), c.max(0)
    print("SHOT", d, "cup-like:", [(o.name, [round(x, 2) for x in o.matrix_world.translation], "hidden" if o.hide_render else "seen", o.visible_camera, len(o.data.polygons)) for o in new][:12])
    lap = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and "laptop" in " ".join([o.name, *[q.name for q in iter((lambda o: (lambda L: L)(__import__('itertools').takewhile(lambda x: x, [o.parent, o.parent.parent if o.parent else None])))(o))]]).lower()]
    limb = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(k in o.name.lower() for k in ("hand", "arm", "cuff", "sleeve", "palm", "finger"))]
    cups = [o for o in new if not o.hide_render and abs(o.matrix_world.translation.x) < 2.5 and o.matrix_world.translation.y < 1.5]
    for c in cups:
        best = {}
        for f in range(1, sc.frame_end + 1):
            sc.frame_set(f); l, h = box(c)
            for o in limb + lap:
                a, b = box(o); g = float(np.linalg.norm(np.maximum(0, np.maximum(l - b, a - h)))); best[o.name] = min(best.get(o.name, (9, 0)), (g, f))
        print("  NEAREST to", c.name, sorted((round(v[0], 2), v[1], k) for k, v in best.items())[:4], flush=True)
