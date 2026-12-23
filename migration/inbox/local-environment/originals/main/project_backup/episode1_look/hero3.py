"""python hero.py : Clip 1 with the approved light, current figures, real staging"""
from kit_env import *
import props_kit as K, act_kit as A, set_kit as SK
from mathutils import Matrix
cam,tgt=start((1080,1920)); sc=bpy.context.scene
S=SK.restaurant(mood="evening",focus="booth4_leo"); TB=S["tables"]["hero"]; z=TB["z"]
for o in [TB.get("laid")] if TB.get("laid") else []: [setattr(q,"hide_render",True) for q in [o,*o.children_recursive]]
m=dict(S["marks"]["booth4_leo"]); m["rot"]=-16; m["pos"]=(m["pos"][0]+.12,m["pos"][1]-.10,m["pos"][2])
leo=FE.Figure("TEEN",cid="TEEN"); A.place(leo,m,table=TB["obj"]); leo.sit(84,4,knee=True); A.upd()
nb=K.get("notebook",ink=.45); nb.scale=(.86,)*3; pc=K.get("pen",kind="pencil"); r=A.pose(leo,"write",prop=pc,page=nb,table=TB["obj"],target=None,hunch=10)
r=A.pose(leo,"write",prop=pc,page=nb,table=TB["obj"],keep=True,target=K.ink_pos(nb,.45),hunch=10); A.expr(leo,"smirk")
print("nb",nb.location,"check",A.check(leo)); 
tb=K.get("textbook",loc=(1.22,.05,z+.003),rot=168); tb.scale=(.80,)*3
cp=K.get("cup",loc=(-.98,-.10,z+.003),s=.8); K.get("steam",loc=(-.98,-.08,z+.34),w=.5,h=.8)
bpy.context.view_layer.update(); head=leo.head.matrix_world@Vector((0,-leo.hd/2,leo.CH+leo.hh*.5)); print("head",head)
c=Vector((-.95,-7.7,4.05)); at=Vector((.36,2.2,3.62)); cam.location=c; tgt.location=at; cam.data.lens=46; cam.data.shift_y=0
fo=bpy.data.objects.new("focus",None); fo.location=head; sc.collection.objects.link(fo); d=cam.data.dof; d.use_dof=True; d.focus_object=fo; d.aperture_fstop=.75
R.light_rig(c,head+Vector((0,0,-.6)),key=500,key_off=3.5,fill=640)
w=sc.world.node_tree.nodes["Background"]; w.inputs[1].default_value=.36
for o in sc.objects:
    if o.name.startswith('down'): o.data.energy*=.28 if o.name in ('down1','down2') else .5; o.data.spot_size=rad(150); o.data.spot_blend=1
    if o.type=="LIGHT":
        o.visible_camera=False; print(o.name,o.data.type,round(o.data.energy),tuple(round(v,1) for v in o.location))
print("hidden",SK.clear_view(S,[c],[head])); save("hero3")
