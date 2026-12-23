import bpy,sys
bpy.ops.wm.open_mainfile(filepath='mo/t3.blend'); sc=bpy.context.scene
o={n:bpy.data.objects[n] for n in bpy.data.objects.keys() if n.startswith('MOM') and ('hand' in n.lower() or 'elbow' in n or n in('MOM','MOM_root','MOM_torso'))and bpy.data.objects[n].type=='EMPTY'}
print(list(o))
for f in list(range(70,92)):
    sc.frame_set(f); print(f,{n[4:]:tuple(round(v,2) for v in x.matrix_world.translation) for n,x in o.items()})
