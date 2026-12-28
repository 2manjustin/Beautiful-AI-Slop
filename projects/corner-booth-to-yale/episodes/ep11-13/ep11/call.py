"""call.py photo|test|run A B : Leo's crush on the video call, New Year's party behind her. 1550:910 like the laptop screen"""
import sys; ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
from lib import *
from shots import own,rocket_burst,FW,hand,loc
s=Shot(None); CK.PRESETS["crush"]=dict(age="teen",body="slim",hair="long",hair_color="brown",skin="light",lashes=True,outfit="sweater",color="#3FA596",accent="#8FD6C8",bottom_color="#34588E",shoes="#E9E6E0")
w=bpy.context.scene.world; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.35,.24,.5,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55; r=random.Random(3)
SK.block("bk",(24,.2,14),(0,5.0,5),FS.pmat("pwall","#4A2A7E",.8,.05),None,0); SK.block("fl",(24,16,.2),(0,-2,-.1),FS.pmat("pfl","#2C1A52",.3,.3),None,0)
F=[]
if ARG[0]!="photo":
    for i,(who,x,y,rot,mood) in enumerate((("DEVON",-2.9,1.6,8,"huge_joy"),("nina",3.0,1.3,-10,"huge_grin"),("sam",5.3,2.2,-14,"huge_joy"),("riya",-5.2,2.3,12,"huge_grin"))):
        f=C7.make("DEVON") if who=="DEVON" else CK.make(who); A.place(f,dict(pos=(x,y,0),rot=rot,seated=False)); A.pose(f,"cheer" if i in (0,2) else "wave"); f.show(mood); F.append((f,f.root.location.copy(),i))
g=CK.make("crush"); A.place(g,dict(pos=(0,-3.2,0),rot=0,seated=False)); T0=.35
if ARG[0]=="photo": g.show("smile"); g.head.rotation_euler=RD(0,0,7)
else:
    #   t, lean, head pitch, head roll, head turn
    OFF=.57      # second of the call at which her line starts
    for t,l,p,ro,tu in ((-1,0,0,0,-4),(.25,2,-2,0,0),(.60,-2,2,2,0),(1.30,2,-2,-4,3),(1.70,8,-6,-10,2),(2.25,12,-9,-11,0),(2.55,20,-14,-13,0),(4,21,-14,-13,0)):
        A.zero(g); g.torso.rotation_euler.x=rad(l); g.head.rotation_euler=RD(p,ro,tu); A.upd(); hand(g,"R",loc(g,1.2,-.5,2.0),(0,-.5,-.6)) if 0 else None; s.pose(g,t)
    from shots import talk,W
    W["cru"]=dict(words=json.load(open("/tmp/pk/rw/w_new03_cru.json"))["words"]); s.off=OFF; s.face(g,-9,"smile"); g._x=0
    talk(s,g,"confused","cru",frm=OFF)
for i in range(26): o=E.sphere("bulb",.085,(-8+i*.64,4.7,7.2-.5*abs(math.sin(i*.42))),own("dd"+str(i%5),FW[i%5],2.2,FW[i%5]),None,seg=12)
for i in range(9): SK.block("strip",(.34,.05,1.9+r.uniform(0,1.6)),(-7.4+i*1.85,4.8,8.0),own("dd"+str(i%5),FW[i%5],.5,FW[i%5]),None,.02)
CF_=[]
if ARG[0]!="photo":
    for i in range(46): o=SK.block("conf",(.10,.02,.15),(0,0,0),own("dd"+str(i%5),FW[i%5],.8,FW[i%5]),None,.005); CF_.append((o,r.uniform(-6,6),r.uniform(-1.2,2.5),r.uniform(0,8),r.uniform(1.2,2.0),r.uniform(0,6)))
def go(t):
    for f,p,i in F: f.root.location=p+V(0,0,.32*abs(math.sin(t*6.5+i*1.1)))
    for o,x,y,z,v,q in CF_: o.location=(x+.2*math.sin(t*2+q),y,(z-v*t)%8+.6); o.rotation_euler=(t*4+q,t*3+q,q)
s.hooks.append(go)
for i,(c,x) in enumerate((((1,.2,.6),-6),((.2,.5,1),6),((.7,.2,1),0))): P5.lamp(f"dl{i}","AREA",(x,-1,8),900,c,2.0,(x*.3,3.0,3))
P5.lamp("dkey","AREA",(-1.8,-11,6.5),620,(1,.93,.86),2.4,(0,-3.2,3.6)); P5.lamp("dfil","AREA",(3.5,-10,4),160,(.8,.75,1),2.4,(0,-3.2,3.6))
if ARG[0]=="photo": s.camk(0,(0,-11.4,4.2),(0,-3.2,3.72),62)
else: s.camk(0,(0,-9.3,4.1),(0,-3.2,3.72),42)
q=s.sc.render; s.at(0); q.resolution_x,q.resolution_y=(700,700) if ARG[0]=="photo" else (980,576); q.resolution_percentage=50 if ARG[0]=="test" else 100; c=s.sc.cycles; c.samples=10 if ARG[0]=="test" else 14; q.use_persistent_data=True; c.use_denoising=True; c.max_bounces=3; q.image_settings.file_format="PNG"; os.makedirs("/tmp/vo/call",exist_ok=True)
if ARG[0]=="photo": q.filepath="/tmp/vo/call/photo.png"; bpy.ops.render.render(write_still=True)
else:
    for i in (4,26,60,80) if ARG[0]=="test" else range(int(ARG[1]),int(ARG[2])+1,2): s.at((i-1)/30); q.filepath=f"/tmp/vo/call/{'t' if ARG[0]=='test' else ''}{i:04d}.png"; bpy.ops.render.render(write_still=True)
