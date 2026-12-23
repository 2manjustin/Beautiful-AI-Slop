"""fist.py BLEND : height of the resting hands above the table top (0 = touching)"""
import bpy, sys, re
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc = bpy.context.scene; N = [o for o in bpy.data.objects if o.name.startswith("notebook0") or "handR" in o.name or "hR" in o.name]

def chain(o):
    p = o
    while p:
        if "hand" in p.name.lower(): return True
        p = p.parent
    return False
sc.frame_set(40); print("NAMES", sorted({o.name for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("TEEN") and ("hand" in o.name.lower() or "_h" in o.name)})[:30])
Z = float(sys.argv[2])
top = [o for o in bpy.data.objects if o.type == "MESH" and "table" in o.name.lower()]; print("NAMES", [(o.name, round(max((o.matrix_world @ v.co).z for v in o.data.vertices), 3)) for o in top][:8])
for f in (1, 40, 80, 100, 110, 150, 199):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); r = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("TEEN") and not o.hide_render and chain(o):
            e = o.evaluated_get(dg); m = e.to_mesh(); q = [(e.matrix_world @ v.co) for v in m.vertices]; e.to_mesh_clear(); b = min(q, key=lambda v: v.z); r[o.name] = (round(b.z - Z, 3), round(b.x, 2), round(b.y, 2))
    print("F", f, r)
