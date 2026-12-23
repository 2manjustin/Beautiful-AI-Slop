import bpy,sys,os
H=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f"{H}/../M/w/mo/f1.blend"); sc=bpy.context.scene
sc.frame_set(50); cam=sc.camera; mw=cam.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy()
for k in list(cam.constraints): cam.constraints.remove(k)
cam.animation_data_clear(); cam.data.animation_data_clear(); cam.parent=None; cam.matrix_world=mw

bpy.ops.wm.save_as_mainfile(filepath=f"{H}/blend/tea_src.blend")
