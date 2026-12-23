import bpy,glob,os
from bpy_extras.object_utils import world_to_camera_view as wc
c=open('work/ix_c6.txt').read().strip(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(f'work/{c}/pack/*.blend')[0])); sc=bpy.context.scene; cam=sc.camera
H=[o for o in sc.objects if o.type=='MESH' and o.name in ('hair_GIRL','hair_GRANDMA')]+[o for o in sc.objects if o.type=='MESH' and 'GIRL' in o.name and 'hair' in o.name.lower() and o.name!='hair_GIRL']
print('INFO',[o.name for o in H])
for f in range(1,253):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); R=[]
    for o in H:
        e=o.evaluated_get(dg); X=[wc(sc,cam,e.matrix_world@v.co).x for v in e.data.vertices]; R.append((round(min(X)*1080),round(max(X)*1080)))
    print('INFO',f,'cam',[round(x,3) for x in cam.matrix_world.translation],round(cam.data.lens,2),'shift',round(cam.data.shift_x,3),R)
