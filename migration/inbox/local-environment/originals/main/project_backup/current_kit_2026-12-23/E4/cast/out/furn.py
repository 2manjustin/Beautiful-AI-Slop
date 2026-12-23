import bpy, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for o in bpy.data.objects:
    if o.type!="MESH" or o.hide_render: continue
    B=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=[min(b[i] for b in B) for i in range(3)]; hi=[max(b[i] for b in B) for i in range(3)]
    if hi[0]>-4.5 and lo[0]<5 and hi[1]>-2.5 and lo[1]<3.5 and lo[2]<3 and hi[0]-lo[0]<8: print("F",o.name,[round(x,2) for x in lo],[round(x,2) for x in hi])
