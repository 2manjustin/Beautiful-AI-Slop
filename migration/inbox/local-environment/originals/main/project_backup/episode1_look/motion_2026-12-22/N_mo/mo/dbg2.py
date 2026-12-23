import bpy
bpy.ops.wm.open_mainfile(filepath='mo/c1.blend'); sc=bpy.context.scene; r=lambda m:[round(x,3) for x in m]
for f in (1,2,40): sc.frame_set(f); h=bpy.data.objects['TEEN_handR'].matrix_world; p=bpy.data.objects['pen0'].matrix_world; t=bpy.data.objects['TEEN_torso']; print(f,'rel',r((h.inverted()@p).translation),'hand',r(h.translation),'pen',r(p.translation),r(p.to_scale()),'torso',r(t.rotation_euler),r(t.location),[o.name for o in bpy.data.objects if 'cupR' in o.name or 'mittR' in o.name if not o.hide_render])
