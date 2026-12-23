import bpy,sys; from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc=bpy.context.scene; O=bpy.data.objects
for n in ("CUSTOMER4","CUSTOMER1"):
    p=None; r=[]
    for f in range(1,72):
        sc.frame_set(f); q=[O[f"{n}_leg{s}"].matrix_world@Vector((0,0,.12-O[f"{n}_hips"].location.z)) for s in "LR"]
        if p: d=[(a-b).xy.length for a,b in zip(q,p)]; k=d.index(min(d)); c=W(sc,sc.camera,q[k]); d[k]>.03 and r.append((f,round(d[k],3),round(c.x,2),round(c.y,2)))
        p=q
    print(n,r)
