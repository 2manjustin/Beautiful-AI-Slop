from lib import *
from shots import own,rocket_burst,FW
s=Shot(None); pw=FS.pmat("pwall","#3A1F66",.8,.05); SK.block("bk",(16,.2,12),(0,.6,5),pw,None,0); SK.block("fl",(16,14,.2),(0,-5,-.1),FS.pmat("pfl","#241640",.3,.3),None,0); w=bpy.context.scene.world; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.25,.15,.4,1); w.node_tree.nodes["Background"].inputs[1].default_value=.5; r=random.Random(3)
F=[]
for i,(who,x,y,rot,mood) in enumerate((("DEVON",0,-1.0,0,"huge_joy"),("nina",-2.25,-.9,10,"huge_grin"),("sam",2.25,-.9,-10,"huge_joy"),("riya",-1.25,1.6,4,"huge_grin"),("hoops_leo",1.35,1.7,-4,"huge_grin"))):
    f=C7.make("DEVON") if who=="DEVON" else CK.make(who); A.place(f,dict(pos=(x,y-3.5,0),rot=rot,seated=False)); A.pose(f,"cheer") if i in (0,3) else A.pose(f,"wave"); f.root.location.z+=(1.5 if i>2 else 0); f.head.rotation_euler=RD(-6,(7,-6,5,-7,4)[i],0); A.upd()
    try: f.show(mood)
    except Exception as e: f.show("smile")
    F.append(f)
b=E.sphere("disco",.85,(0,-3.6,7.2),FS.pmat("disco","#DDE3EE",.12,.5,metallic=1),None,seg=20)
for o in bpy.data.objects:
    if o.type=="LIGHT": o.data.energy*=.5
for i,(c,x) in enumerate((((1,.1,.6),-5),((.1,.5,1),5),((.6,.1,1),0),((.1,1,.6),-3),((1,.7,.1),3))): P5.lamp(f"dl{i}","AREA",(x,-9+i*.6,7.5),900,c,1.2,(x*-.15,-4.0,3.2))
P5.lamp("dkey","AREA",(-2,-14,7),700,(1,.85,.8),3,(0,-4,3.5))
for i in range(70): o=E.cyl("dot",r.uniform(.06,.13),.02,(r.uniform(-6,6),r.uniform(-1,0)-1.0+1.0,r.uniform(1,8)),own("dd"+str(i%5),FW[i%5],1.3,FW[i%5]),None,rot=(rad(90),0,0),seg=14)
for i in range(60): SK.block("conf",(.10,.02,.16),(r.uniform(-3,3),r.uniform(-8,-3),r.uniform(1.5,8)),own("dd"+str(i%5),FW[i%5],1.0,FW[i%5]),None,.005).rotation_euler=(r.uniform(0,3),r.uniform(0,3),0)
s.camk(0,(0,-14.6,4.0),(0,-4,4.7),25); s.sc.render.resolution_y=1120; s.render("party",[1],80,24) if 0 else None
s.at(0); q=s.sc.render; q.resolution_x,q.resolution_y,q.resolution_percentage=410,850,100; s.sc.cycles.samples=24; s.sc.cycles.use_denoising=True; s.sc.cycles.max_bounces=3; q.image_settings.file_format="PNG"; q.filepath=SCR%"party_raw"; bpy.ops.render.render(write_still=True)
