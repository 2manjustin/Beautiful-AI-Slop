import bpy
s=bpy.context.scene; s.frame_set(146); c=s.camera
print("CAM",c.name,c.matrix_world.translation[:],c.data.lens,c.data.dof.use_dof,s.cycles.samples,s.frame_start,s.frame_end,s.use_nodes if hasattr(s,'use_nodes') else '')
from bpy_extras.object_utils import world_to_camera_view as w
for o in s.objects:
    if o.hide_render: continue
    p=w(s,c,o.matrix_world.translation)
    if o.type=='LIGHT' or (o.type in('MESH','CURVE','EMPTY') and 0<p.x<1 and 0<p.y<1): print(o.type,o.name,'|',o.parent.name if o.parent else '-','|',o.users_collection[0].name if o.users_collection else '','| %.2f %.2f %.1f'%(p.x,p.y,p.z))
