import bpy, sys
from bpy_extras.object_utils import world_to_camera_view as W
from mathutils import Vector
for b in sys.argv[1:]:
    bpy.ops.wm.open_mainfile(filepath=b); sc=bpy.context.scene; n=[o for o in bpy.data.objects if o.name.startswith("cup0") or o.name=="cup" or "handR" in o.name or "handL" in o.name or o.name.startswith("GRANDPA_head") or o.name.startswith("GRANDPA_torso")]
    for f in ([49,80,97] if "pack" in b else [1]):
        sc.frame_set(f)
        for o in n:
            m=o.matrix_world; p=m.translation; q=W(sc,sc.camera,p); print(f,o.name,[round(x,2) for x in p],"screen",round(q.x,2),round(q.y,2),"dist",round(q.z,2),"up",[round(x,2) for x in (m.to_3x3().normalized()@Vector((0,0,1)))],"scale",round(m.to_scale().x,2),"hid",o.hide_render)
