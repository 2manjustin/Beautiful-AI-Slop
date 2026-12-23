import bpy,glob,os
c=open('work/ix_c8.txt').read().strip(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(f'work/{c}/pack/*.blend')[0]))
for o in bpy.context.scene.objects:
    if o.type=='MESH' and ('cuff' in o.name.lower() or any(m.material and 'cuff' in m.material.name.lower() for m in o.material_slots)): print('CUFF',o.name,o.parent and o.parent.name,[round(x,3) for x in o.dimensions],[m.name for m in o.modifiers],[m.material.name for m in o.material_slots if m.material],len(o.data.vertices))
print('GP',[o.name for o in bpy.context.scene.objects if 'GRANDPA' in o.name.upper()][:80])
