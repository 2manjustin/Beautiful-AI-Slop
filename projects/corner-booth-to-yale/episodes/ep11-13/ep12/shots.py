from h11 import *
import h11
from mathutils import Euler
SCR=HERE+"/scr/%s.png"
SN=lambda:FS.pmat("s12_snow","#EEF3FA",.85,0,bump=.10,bscale=5,mottle=.02)
def lot(s,bank=True,snow=True,night=False,ice=0,clear=False,n=170,hz=(1.75,-14.9)):
    """the restaurant front in a blizzard: everything under snow, grey morning light. ice=1: the parking lot is a mirror"""
    S=s.S; hide("lane","bay","hyd","kerb","suv","sedan","red","plant","moon","star","post3","post4","far","p6_")
    for o in bpy.data.objects:
        if o.name.startswith(("night","sky")) and o.type=="MESH": o.hide_render=o.hide_viewport=True
    w=bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value=(.62,.72,.88,1); w.inputs[1].default_value=.95
    SK.block("sky12",(170,.2,80),(0,-13.42+75,30),own("s12_sky","#A9B9D2",.75,"#A9B9D2"),None,0); 
    [SK.block("sky12",a,b,own("s12_sky","#A9B9D2",.75,"#A9B9D2"),None,0) for a,b in (((170,.2,80),(0,-62,30)),((.2,140,80),(-64,0,30)),((.2,140,80),(64,0,30)))]
    m=SN(); SK.block("lot",(120,28,.5),(0,-28.0,-.22),m if not (ice or clear) else FS.pmat("s12_wet","#59616E",.55,.1),None,0)
    if ice: s.ice=ice_sheet(s)
    r=random.Random(5)
    def mound(x,y,rx,ry,rz,n_="mound"): o=E.sphere(n_,1,(x,y,0),m,None,seg=28); o.scale=(rx,ry,rz); return o
    if bank:
        for i in range(9): x=-14+i*3.6; abs(x+6.7)>2.4 and mound(x,-15.2+r.uniform(-.2,.2),2.2+r.uniform(0,.4),1.2,1.9+r.uniform(-.2,.3))
        [mound(x,-39.5+r.uniform(-.4,.4),4,2,1.8+r.uniform(0,.8)) for x in range(-34,36,6)]; [mound(x,-15.4,3.2,1.4,2.2) for x in (-22,-28,18,24)]
    for x0,x1 in ((-9.0,-4.35),(-1.55,5.35)): SK.block("awn_snow",(x1-x0,1.1,.22),((x0+x1)/2,-14.0,6.55),m,None,.10)
    o=SK._mesh("opensign",[(-1.15,0,0),(1.15,0,0),(1.15,0,1.07),(-1.15,0,1.07)],[(0,1,2,3)],K.pic(SCR%"open",1.0,.4),SK.empty("os",(hz[0],-13.62,3.55)),None,[(0,0),(1,0),(1,1),(0,1)])
    if snow: flakes(s,n)
def flakes(s,n=170,box=None,wind=5.,seed=3,vis=None):
    m=own("s12_flake","#FFFFFF",.9,"#FFFFFF"); r=random.Random(seed); me=E.sphere("fl12",1,(0,0,-90),m,None,seg=10); O=[]
    for i in range(n): o=bpy.data.objects.new("fl12",me.data); bpy.context.scene.collection.objects.link(o); k=r.uniform(.014,.034); o.scale=(k*1.7,k,k); o.visible_shadow=False; O.append((o,r.random(),r.random(),r.random(),r.uniform(.8,1.3)))
    def go(t):
        A.upd() if 0 else None; c=s.cam.location; d=(s.tgt.location-c); L_=d.length; d.normalize(); rt=d.cross(V(0,0,1)).normalized(); up=rt.cross(d)
        for o,a,b,q,v in O: z=3.2+q*13; u=(a+wind*v*t/12)%1; w_=(b-2.4*v*t/12)%1; o.location=c+d*z+rt*(u-.5)*z*.85+up*(w_-.5)*z*1.3
    s.hooks.append(go)
def shovel(name="shov"):
    """red snow shovel: root = middle of the shaft, blade towards -z, front of the blade -y"""
    g=SK.empty(name,(0,0,0)); g["prop"]="shovel"; rd=FS.pmat("s12_red","#D3141C",.35,.3); wd=FS.pmat("s12_wood","#B07A42",.6,.05); st=FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8)
    E.cyl(name+"_s",.075,3.0,(0,0,.2),wd,g,seg=18); SK.block(name+"_h",(.62,.14,.14),(0,0,1.95),rd,g,.05); [SK.block(name+"_h2",(.12,.12,.42),(x,0,1.75),rd,g,.04) for x in (-.27,.27)]; SK.block(name+"_h3",(.62,.12,.10),(0,0,1.56),rd,g,.04)
    P=[(-.95,.10),(-.95,-.02),(-.62,-.14),(0,-.18),(.62,-.14),(.95,-.02),(.95,.10)]; vs=[(x,y,z) for z in (-1.25,-2.75) for x,y in P]+[(x,y+.07,z) for z in (-1.25,-2.75) for x,y in P]; n=len(P); F=[]
    for i in range(n-1): F+=[(i,i+1,n+i+1,n+i)[::-1],(2*n+i,2*n+i+1,3*n+i+1,3*n+i),(i,2*n+i,2*n+i+1,i+1)[::-1],(n+i,n+i+1,3*n+i+1,3*n+i)[::-1]]
    F+=[(0,n,3*n,2*n)[::-1],(n-1,3*n-1,4*n-1,2*n-1)[::-1]]; SK._mesh(name+"_b",vs,F,rd,g); SK.block(name+"_e",(1.9,.10,.10),(0,-.10,-2.76),st,g,.02); SK.block(name+"_c",(.30,.16,.5),(0,-.04,-1.2),rd,g,.05); return g
def cap(f):
    """warm winter hat and scarf for Leo"""
    m=FS.pmat("s12_knit","#1D3E8A",.85,0,bump=.25,bscale=30); w=FS.pmat("s12_knitw","#E9EEF6",.85,0,bump=.25,bscale=30); g=SK.empty("scarf",(0,0,0),f.torso); SK.block("scarf_a",(1.02,1.02,.30),(0,0,A.M(f).sz+.10 if hasattr(A,"M") else 1.7),w,g,.12); SK.block("scarf_b",(.30,.12,.95),(.28,-.52,1.15),w,g,.05); return g
def grip(o,R_,at_,p):
    """turn a prop and move it so that its own point p sits at at_: nothing hangs beside a fist"""
    q=R_.to_quaternion() if hasattr(R_,"to_quaternion") else R_; o.rotation_mode="QUATERNION"; o.rotation_quaternion=q; o.location=at_-q@V(*p)
def fist(f,q): return f.props["hand"+q].matrix_world.translation.copy()
def eul(x,y,z): return Euler(RD(x,y,z)).to_quaternion()
def bail(g,name,r,z0,h):
    """arched carrying handle over a pot or bucket; its top is at z0+h"""
    P6.stroke(name,[(r*math.cos(a),0,z0+h*math.sin(a)) for a in [math.pi*i/14 for i in range(15)]],.045,FS.pmat("e11_dark","#33363D",.4,.2),g)
def card_in(g,f,q="R",tilt=0,rz=0): grip(g,eul(-6,tilt,rz),fist(f,q)+V(.02,-.12,.40),(0,0,0))
def swing(t,per=.44): return math.sin(2*math.pi*t/per)
def day_window():
    """the street behind the front window on a grey morning instead of at night"""
    [setattr(o,"hide_render",True) for o in bpy.data.objects if o.name.startswith("wall_s_street")]      # the night picture on the panes
    x=P6.SIGN["x"]; SK.block("sky12",(9,.05,6),(x,-13.62,4.6),own("s12_dawn","#8FA3C2",.62,"#8FA3C2"),None,0); SK.block("bank12",(9,.1,1.0),(x,-13.55,2.75),SN(),None,.05)
def pot(name="pot",carry=True):
    g=SK.empty(name,(0,0,0)); st=FS.pmat("s12_steel","#B5B8BD",.28,.2,metallic=.7); K.lathe(name+"_b",[(0,0),(.70,0),(.74,.05),(.74,1.12),(.80,1.15),(.80,1.20),(.68,1.20),(.66,.10),(0,.10)],st,g); E.cyl(name+"_l",.665,.04,(0,0,.99),FS.pmat("s12_soupm","#D9902F",.25,.4),g,seg=36)
    if carry: bail(g,name+"_h",.76,1.10,.85)
    else: [SK.block(name+"_h",(.34,.16,.14),(x,0,.86),FS.pmat("e11_dark","#33363D",.4,.2),g,.05) for x in (-.88,.88)]
    return g
def puffs(s,at_,n=10,t0=0,size=.55,rise=1.9,spread=.5,name="st12"):
    """steam: soft clouds that rise and fade; at_(t) gives the source"""
    O=[K.get("steam",id=f"{name}{i}",loc=(0,0,-90),w=size*2.2,h=size*2.6,a=.8) for i in range(n)]; r=random.Random(name); Q=[(r.uniform(-1,1),r.uniform(-1,1),r.random()) for _ in O]
    def go(t):
        for i,(o,(a,b,p)) in enumerate(zip(O,Q)):
            u=((t-t0)/1.3+i/n)%1; on=t>=t0 and t-t0>u*1.3-1.3*(1-0); q=at_(t); o.location=q+V(a*spread*(1+u),b*spread*.5,rise*u-.1); k=.35+.9*u; o.scale=(k,k,k*(1-.5*u)); 
            for c in [o,*o.children_recursive]: c.hide_render=not on or u>.93 or u<.03
    s.hooks.append(go)
def mist(s,at_,n=8,t0=0,w=2.2,h=2.0,spread=3.,name="ms12"):
    """steam that stands on the hot puddle, grows and sinks back; nothing floats"""
    O=[K.get("steam",id=f"{name}{i}",loc=(0,0,-90),w=w,h=h,a=.7) for i in range(n)]; r=random.Random(name); Q=[(r.uniform(-1,1),r.uniform(-1,1),r.random(),r.uniform(1.2,1.8)) for _ in O]
    def go(t):
        for o,(a,b,p,d) in zip(O,Q):
            v=t-t0-p*.5; u=(v/d)%1; k=math.sin(math.pi*u) if v>0 else 0; q=at_(t); o.location=(q.x+a*spread,q.y+b*spread*.6,.06); o.scale=(.8+.4*u,1,max(.01,k))
            for c in [o,*o.children_recursive]: c.hide_render=k<.04
    s.hooks.append(go)
def ice_sheet(s,x0=-16,x1=10,y0=-38,y1=-16.3):
    m=FS.pmat("s12_ice","#A9D4EE",.06,.8,spec=.9); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value=.35
    o=SK.block("ice",(x1-x0,y1-y0,.05),((x0+x1)/2,(y0+y1)/2,.055),m,None,0); r=random.Random(2); cr=FS.pmat("s12_crack","#F2FAFF",.4,.2); B=[]
    for i in range(26):
        x,y,a=r.uniform(x0+1,x1-1),r.uniform(y0+1,y1-1),r.uniform(0,6.28)
        for k in range(4): L_=r.uniform(.5,1.4); q=SK.block("crk",(L_,.035,.02),(x+math.cos(a)*L_/2,y+math.sin(a)*L_/2,.085),cr,None,0); q.rotation_euler.z=a; x+=math.cos(a)*L_; y+=math.sin(a)*L_; a+=r.uniform(-.8,.8)
    return o
def nolegs(d):
    """legs out of sight inside the car (they would stick out of its floor)"""
    for l in d.legs.values(): [setattr(o,"hide_render",True) for o in (l,*l.children_recursive)]
def hatch(s,x,y,rot,driver=True):
    """green hatchback with an open sunroof: the red car's body, repainted, square tail"""
    C=P7.car("hat","red",(x,y,.05),rot); m=bpy.data.materials["p7_paint_red"]; b=m.node_tree.nodes["Principled BSDF"]; 
    g=m.copy(); g.name="s12_green"
    for n in g.node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED" and not n.inputs["Base Color"].is_linked: n.inputs["Base Color"].default_value=(*hexc("#2FA84A"),1)
        for i in n.inputs:
            if i.type=="RGBA" and not i.is_linked and n.type!="BSDF_PRINCIPLED": c=i.default_value; c[0]>.3 and c[1]<.2 and setattr(i,"default_value",(*hexc("#2FA84A"),1))
        if n.type=="VALTORGB":
            for e in n.color_ramp.elements: e.color=(*hexc("#2FA84A"),1)
    for o in C["obj"].children_recursive:
        if o.type=="MESH":
            for sl in o.material_slots:
                if sl.material==m: sl.material=g
    SK.block("hat_back",(1.6,3.9,1.75),(3.35,0,3.05),g,C["body"],.22); SK.block("hat_bw",(.06,2.9,1.0),(4.17,0,3.35),FS.pmat("e11_dark","#33363D",.4,.2),C["body"],.05); SK.block("hat_sun",(1.62,1.36,.17),(.42,-.45,4.83),FS.pmat("e11_dark","#33363D",.4,.2),C["body"],.03)
    [setattr(o,"hide_render",True) for o in C["obj"].children_recursive if "_plate" in o.name]; P7.head(C,1.); P7.brake(C,.4); d=None; A.upd()
    if driver:
        d=CK.make("customer2"); q=P7.seat(C); v=P7.at(C,0,.42)-V(*C["obj"].location); q["pos"]=(q["pos"][0]+v.x,q["pos"][1]+v.y,*q["pos"][2:]); A.place(d,q); A.upd(); P7.ride(C,d); nolegs(d); s.pose(d,0)
    return C,d
LX=1.9
# ---------------------------------------------------------------- shots
def outside_leo(s,x=1.0,y=-24,rot=0): f=CK.make("leo"); A.place(f,dict(pos=(x,y,.04),rot=rot,seated=False)); cap(f); return f
def zs(o): return [o,*o.children_recursive]
OP=dict(a1=0.,a2=41/30)      # the first two shots are one scene: second of the scene at which each starts
def snowed(s,k):
    """in front of the lit OPEN sign: he stands in snow to his waist, more comes down on his head, then the shovel hits him. Face and sign in every picture"""
    t0=OP[k]; lot(s,hz=(2.25,-14.9)); hide("front_name"); X,Y=.15,-18.2; f=outside_leo(s,X,Y,0); m=SN(); r=random.Random(4); T=OP["a2"]+s.b.get("hit",.18); HIT=(-.05,.62)
    for x,y,rx,ry,rz in ((X-1.5,Y-.85,1.6,.9,2.30),(X+1.6,Y-.85,1.6,.9,2.15),(X,Y-1.20,1.5,.75,2.00),(X-2.9,Y-.4,1.8,1.3,2.1),(X+3.0,Y-.4,1.9,1.3,1.9),(X-1.1,Y-2.2,1.2,.9,1.30),(X+.75,Y-2.4,1.0,.8,1.02),(X+2.3,Y-2.2,1.25,.9,1.36),(X+3.9,Y-2.3,1.1,.8,1.1)): o=E.sphere("mound",1,(x,y,0),m,None,seg=28); o.scale=(rx,ry,rz)
    q=shovel(); q.scale=(.80,)*3; K_=[(-.4,2,0),(HIT[0]+.04,15,8),(HIT[0]+.26,0,-8),(HIT[1]+.04,17,-8),(HIT[1]+.26,0,8),(T-.20,3,10),(T-.11,2,12),(T-.02,2,12),(T+.08,-15,-4),(T+.26,-7,4),(T+.9,-5,5),(6,-4,4)]
    for t,l,z in K_:
        A.zero(f); f.torso.rotation_euler.x=rad(l*.6); f.head.rotation_euler=RD(l*.6-4,0,z); A.upd(); w=1 if round(t*10)%2 else -1
        for h,x in (("R",1),("L",-1)):
            if t<T-.15: hand(f,h,loc(f,x*.40+.05*w,-1.12,2.42+.17*x),(-x*.8,-.45,.35))      # arms round himself, shivering
            elif t<T: hand(f,h,loc(f,x*1.38,-1.0,2.55),(-x*.3,-.8,.3))      # the arms fly open, the shovel lands between them
            else: hand(f,h,loc(f,1.22,-1.10,2.50) if x>0 else loc(f,-1.0,-1.05,2.75),(-x*.5,-.8,.2))
        s.pose(f,t-t0)
    # snow from the awning: lumps that burst on his head, and a cap of snow that stays there
    C=[E.sphere("cap12",1,(0,0,0),m,None,seg=20) for _ in range(4)]; L=[[(E.sphere("lump12",1,(0,0,-9),m,None,seg=16),r.uniform(-1,1),r.uniform(-1,1),r.uniform(.4,1),r.uniform(.10,.24)) for _ in range(15)] for _ in HIT]
    def go(t):
        A.upd(); t=t+t0; H=f.head.matrix_world; top=H@V(0,0,1.50); n=sum(t>h for h in HIT)
        for o,(x,y,z,a) in zip(C,((-.30,-.05,0,.40),(.28,.02,.03,.42),(0,-.18,.10,.46),(.02,.10,.20,.40))): k=.62+.22*n; o.location=H@V(x,y,1.44+z*k); o.scale=(a*k*1.15,a*k,a*k*.62)
        for h,P in zip(HIT,L):
            u=t-h
            for o,x,y,v,a in P:
                if u<0: o.location=top+V(x*.45,y*.35,-9*u+v*.7); o.scale=(a*1.5,a*1.3,a*1.2)
                else: o.location=top+V(x*((.40+.5*u) if x>0 else (.45+2.6*u)),y*(.35+1.8*u)-.6*u,v*.35+2.4*v*u-10*u*u); o.scale=(a*max(.01,1.3-u),)*3
                o.hide_render=o.hide_viewport=u<-.5 or u>.95
        u=sm((t-T+.16)/.16); q.location=loc(f,mix(6.0,1.60,u),mix(-1.9,-1.22,u),mix(2.9,2.42,u)); q.rotation_euler=RD(0,mix(80,93,u)+(6*math.exp(-(t-T)*6)*math.sin((t-T)*30) if t>T else 0),0); [setattr(z,"hide_render",t<T-.17) or setattr(z,"hide_viewport",t<T-.17) for z in zs(q) if z.type=="MESH"]
    s.hooks.append(go)
    if k=="a2":      # Mom drives the shovel into him: her work shift, not a day off
        MX=X+3.0; mm=CK.make("mom"); A.place(mm,dict(pos=(MX,Y+.35,.25),rot=-38,seated=False)); D=lambda t: sm((t-T+.16)/.16)
        for t in (T-.5,T-.20,T-.16,T-.12,T-.08,T-.04,T,T+.06,T+.14,T+.3,T+.7,6):
            u=D(t); w=math.exp(-max(0,t-T)*5); A.zero(mm); mm.torso.rotation_euler=RD(4+12*u*(.4+.6*w),0,14*(1-u)); mm.head.rotation_euler=RD(0,0,-6); A.upd(); px=mix(3.8,1.60,u); b=loc(f,px,mix(-1.9,-1.22,u),mix(2.9,2.42,u)); hand(mm,"R",b+V(1.15,-.02,.02),(-.8,-.6,.1)); hand(mm,"L",loc(mm,-1.25,-.25,1.75),(0,-.3,-.9)); s.pose(mm,t-t0)
        s.face(mm,-9,"deadpan"); s.face_light(mm,(1.2,-26,3.8),70)
    eye=(.3,-26,3.8); s.light(eye,(X,Y,3)); s.face_light(f,eye,70); return f
def a1(s):      # first picture: snow bursts on his head under the lit OPEN sign
    f=snowed(s,"a1"); s.face(f,-9,"disbelief"); s.camk(0,(.45,-23.6,3.7),(.86,-18,3.55),33); s.camk(1.4,(.45,-24.1,3.75),(.86,-18,3.55),33)
def a2(s):      # the red shovel slams into his chest
    T=s.b.get("hit",.18); f=snowed(s,"a2"); s.face(f,-9,"disbelief"); s.face(f,T-.03,"terrified"); s.face(f,T+.42,"disbelief"); s.camk(0,(.1,-25.6,3.5),(1.55,-18,3.30),31); s.camk(1.2,(.15,-24.9,3.5),(1.55,-18,3.30),31)
def b3(s):      # Mom throws the red shovel and the sixty cards onto Leo's lap
    f=CK.make("leo"); A.place(f,dict(pos=(1.25,-1.0,0),rot=-28,seated=True,seat=1.15)); SK.block("stool",(1.5,1.3,1.1),(1.25,-1.0,.55),FS.pmat("e11_crate","#9A6B3C",.8,.05),None,.06); m=CK.make("mom"); A.place(m,dict(pos=(-1.75,-.7,0),rot=52,seated=False)); q=shovel(); q.scale=(.86,)*3; T=s.b.get("throw",.75); g=cards((0,0,-90),30,0); hold=lambda u:(loc(m,.30,-1.25+.20*max(0,-u)-.40*max(0,u),2.70+.1*u),eul(0,20,40))      # she really holds the shaft until it flies
    for t,u in ((0,-.4),(T-.10,-.7),(T+.06,1),(T+.35,.9),(T+.8,.2),(4,.1)):
        A.zero(m); m.torso.rotation_euler=RD(4+10*max(0,u),0,-16*u); m.head.rotation_euler=RD(0,0,8); A.upd(); P,Q=hold(u); hand(m,"R",P+Q@V(0,0,.45),(-.3,-.8,.2)); hand(m,"L",P+Q@V(0,0,-.35),(.3,-.8,.2)); s.pose(m,t)
    for t,l,h in ((0,2,0),(T+.16,2,0),(T+.28,-10,1),(T+.6,-2,1),(4,2,1)):
        A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(-l*.4+(8 if h else 0),0,-20 if not h else 4); A.upd(); [hand(f,k,loc(f,x*(1.35 if h else 1.1),-1.0 if h else -.6,2.35 if h else 1.9),(-x*.4,-.6,.4) if h else (0,-.6,-.5)) for k,x in (("R",1),("L",-1))]; s.pose(f,t)
    A.upd(); a0=m.root.matrix_world@V(.30,-1.40,2.74); a1=f.root.matrix_world@V(-1.42,-1.36,2.66); c1=f.root.matrix_world@V(.0,-.98,1.62)
    def go(t):
        u=max(0,min(1,(t-T)/.24)); p=a0.lerp(a1,u) if t>=T else (fist(m,"R")+fist(m,"L"))/2-eul(0,20,40)@V(0,0,.05); p.z+=.7*math.sin(math.pi*u); p.y-=.45*math.sin(math.pi*u); k=math.exp(-(t-T-.24)*7)*math.sin((t-T-.24)*30) if t>T+.24 else 0; q.location=p+V(0,0,.05*k); q.rotation_euler=RD(0,mix(20,-6,u)+4*k+40*math.sin(math.pi*u),mix(40,-28,u))
        v=max(0,min(1,(t-T-.45)/.26)); z=c1+V(-2.2*(1-v),-.6*(1-v),2.4*(1-v)**1.0+.5*math.sin(math.pi*v)); g.location=z if t>T+.30 else V(0,0,-90); g.rotation_euler=RD(-30*(1-v),20*(1-v),-28)
    s.hooks.append(go); s.face(m,-9,"deadpan"); s.face(f,-9,"exhausted"); s.face(f,T+.1,"terrified_shout"); s.face(f,T+.8,"disbelief"); eye=(0,-8,4); s.light(eye,(0,-1,3),[(-1.7,-.8,3.9),(1.2,-1.1,3.5)]); s.camk(0,(-.1,-9.6,3.9),(-.15,-1,2.75),34); s.camk(2.2,(.05,-8.6,3.8),(-.1,-1,2.75),34)
def _a2_old(s):      # until 27 Dec: the shovel in front of the whole shop
    lot(s); f=outside_leo(s,0,-24); T=s.b.get("hit",.18); q=shovel(); base=V(0,-24,0)
    for t,l,h in ((0,3,10),(T-.03,3,10),(T+.08,-16,-14),(T+.25,-8,4),(T+.9,-5,6),(2.6,-4,6)):
        A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler.x=rad(h); A.upd()
        if t<T: hand(f,"R",loc(f,1.05,-.6,2.0),(0,-1,0)); hand(f,"L",loc(f,-1.05,-.6,2.0),(0,-1,0))
        else: hand(f,"R",loc(f,1.12,-1.02,2.75),(-.3,-.8,.3)); hand(f,"L",loc(f,-1.12,-1.02,2.35),(.3,-.8,.3))
        s.pose(f,t)
    def go(t):
        u=sm((t-T+.16)/.16); q.location=loc(f,mix(4.6,.42,u),mix(-2.4,-1.12,u),mix(1.6,.62,u)); q.rotation_euler=RD(-4,180+mix(-60,-12,u)+ (6*math.exp(-(t-T)*6)*math.sin((t-T)*30) if t>T else 0),0)
    s.hooks.append(go); s.face(f,-9,"exhausted"); s.face(f,T-.06,"terrified_shout"); s.face(f,T+.45,"disbelief"); eye=(0,-31,3.6); s.light(eye,(0,-24,3)); s.face_light(f,eye,70); s.camk(0,(.12,-28.6,3.1),(.05,-24,3.0),40); s.camk(T-.05,(.10,-28.4,3.1),(.05,-24,3.0),40); s.camk(T+.15,(.1,-30.2,3.3),(.05,-24,2.95),38); s.camk(2.4,(.1,-29.6,3.3),(.05,-24,2.95),38)
def b2(s):      # Devon asleep, on the phone in Leo's mitten
    lot(s); f=outside_leo(s,0,-24); p=K.get("phone",id="ph",picture=SCR%"sleep"); p.scale=(1.6,)*3
    for t,z in ((0,0),(1.8,.05)): A.zero(f); f.head.rotation_euler=RD(12,0,-4); A.upd(); hand(f,"R",loc(f,.60,-1.32,2.35+z),(-.5,-.2,.8),(.8,-.2,.2)); hand(f,"L",loc(f,-.9,-.9,1.9),(0,-1,0)); s.pose(f,t)
    s.hooks.append(lambda t:(setattr(p,"location",loc(f,.05,-1.62,2.02+.05*sm(t/1.8))),setattr(p,"rotation_euler",RD(-6,0,-3)))); s.face(f,-9,"sad",None,(0,-2)); eye=(0,-31,4); s.light(eye,(0,-24,3.4)); s.face_light(f,eye,60); s.camk(0,(.12,-28.9,3.5),(.05,-24,3.2),42); s.camk(1.6,(.06,-28.2,3.3),(.05,-24,3.1),42)
def cards(at_,n=26,rot=0,pic_="bio",name="cd"):
    g=SK.empty(name,at_); g.rotation_euler.z=rad(rot); w=FS.pmat("s12_card","#FBFAF4",.8,0); r=random.Random(1)
    for i in range(n): SK.block(name+"_c",(1.15,.82,.035),(r.uniform(-.03,.03),r.uniform(-.03,.03),.02+i*.042),w,g,.005).rotation_euler.z=rad(r.uniform(-4,4))
    z=.02+n*.042+.02; SK._mesh(name+"_t",[(-.57,-.40,z),(.57,-.40,z),(.57,.40,z),(-.57,.40,z)],[(0,1,2,3)],K.pic(SCR%pic_,.85,.6),g,None,[(0,0),(1,0),(1,1),(0,1)])
    q=SK.empty(name+"_f",(0,-.62,0),g); q.rotation_euler.x=rad(-14); SK._mesh(name+"_fr",[(-.62,0,0),(.62,0,0),(.62,0,.88),(-.62,0,.88)],[(0,1,2,3)],K.pic(SCR%pic_,.85,.6),q,None,[(0,0),(1,0),(1,1),(0,1)]); return g
def b1(s):      # OPEN behind the snowbanks, sixty AP Bio cards in front, Leo beside them on his shovel
    lot(s); SK.block("crate",(2.2,1.5,1.5),(2.0,-22.4,.75),FS.pmat("e11_crate","#9A6B3C",.8,.05),None,.05); cards((1.62,-22.5,1.52),30,6); cards((2.62,-22.3,1.52),16,-10,"dna","ce"); f=outside_leo(s,-.45,-22.0,8); q=shovel(); W0=loc(f,-1.42,-.72,2.62)
    for t,z in ((0,0),(.8,.05),(1.6,0),(2.4,.05),(3.4,0)): A.zero(f); f.torso.rotation_euler=RD(5,0,0); f.head.rotation_euler=RD(2,0,-6 if t<1.2 else 16); f.root.location.z=.04+z; A.upd(); hand(f,"L",loc(f,-1.42,-.72,2.62),(0,-1,.1)); hand(f,"R",loc(f,1.02,-.35,1.75),(0,-.6,-.6)); s.pose(f,t)
    s.hooks.append(lambda t:(A.upd(),grip(q,eul(-6,4,8),fist(f,"L")+V(0,-.10,0),(0,0,.35)))); s.face(f,-9,"exhausted"); eye=(1.0,-33,4); s.light(eye,(.6,-20,3)); s.face_light(f,eye,60); s.camk(0,(.75,-33.8,3.9),(.55,-20,3.1),36); s.camk(3.4,(.65,-32.6,3.7),(.45,-20,3.0),36)
def c1(s):      # out of the door with two stockpots, smirking
    lot(s); PL.door_open(s.S["rest"],86); f=outside_leo(s,-6.7,-13.4); P_=[pot("pa"),pot("pb")]
    for i in range(14):
        t=i*.13; A.zero(f); a=math.sin(2*math.pi*t/.52); f.root.location=V(-6.7,mix(-13.6,-19.6,min(1,t/1.6)),.04+.08*abs(math.cos(2*math.pi*t/.52))); f.torso.rotation_euler=RD(5,3*a,0); f.legs["L"].rotation_euler.x=rad(-26*a); f.legs["R"].rotation_euler.x=rad(26*a); A.upd(); [hand(f,q,loc(f,x*1.45,-.55,2.35),(0,-.7,-.7)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    def go(t): A.upd(); [grip(o,eul(5*math.sin(2*math.pi*t/.52),0,0),fist(f,q)+V(.05*x,-.08,-.06),(0,0,1.93)) for o,q,x in zip(P_,"RL",(1,-1))]
    s.hooks.append(go); puffs(s,lambda t:P_[0].location+V(0,-.2,1.2),6,-2,name="sa"); puffs(s,lambda t:P_[1].location+V(0,-.2,1.2),6,-2,name="sb"); s.face(f,-9,"smirk"); eye=(-6.0,-28,3.6); s.light(eye,(-6.7,-17,2.6)); s.face_light(f,eye,80); s.camk(0,(-6.1,-26.5,3.1),(-6.7,-15,2.9),36); s.camk(1.8,(-6.2,-29.4,3.0),(-6.7,-18.5,2.6),36)
def wave_mesh(s,t0,x0=-6.5,y0=-20.6):
    """a tidal wave of soup: a curling sheet that runs over the lot and flattens"""
    m=FS.pmat("s12_wave","#E3A03A",.12,.6); b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*hexc("#E09A30"),1); b.inputs["Emission Strength"].default_value=.18; n,k=26,16; me=bpy.data.meshes.new("wave"); F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(k-1) for i in range(n-1)]
    F+=[tuple(q+n*k for q in f[::-1]) for f in F]; me.from_pydata([(0,0,0)]*(2*n*k),[],F); [setattr(p,"use_smooth",True) for p in me.polygons]; o=bpy.data.objects.new("wave",me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); md=o.modifiers.new("d","CAST"); md.factor=0; D=PL.balls("wdrop",[((0,0,0),.12)],m,None).data; Q=random.Random(6); dr=[]
    for i in range(46): d=bpy.data.objects.new("wdrop",D); bpy.context.scene.collection.objects.link(d); dr.append((d,Q.uniform(-1,1),Q.uniform(.2,1),Q.uniform(.6,1.4),Q.uniform(.6,1.9),Q.uniform(0,.25)))
    def go(t):
        u=max(0,t-t0); L_=min(13,.8+11*u); H=2.7*math.sin(math.pi*min(1,u/1.05))**.7 if u<1.05 else 0; W_=1.2+min(1,u/.7)*6.5; vs=[]
        for j in range(k):
            v=j/(k-1)
            for i in range(n): a=2*i/(n-1)-1; e=1-abs(a)**3; h=H*e*math.exp(-((v-.82)/.20)**2)*(1+.18*math.sin(a*9+u*9)); cu=1.1*h*max(0,(v-.70))*2; vs.append((a*W_*(.45+.55*v)*(1 if u else 0),-(L_*v*(.85+.15*e)+cu),.075+h if u else -9))
        co=[c for q in vs for c in (x0+q[0],y0+q[1],q[2])]+[c for q in vs for c in (x0+q[0],y0+q[1]+.10,q[2]-.05)]; me.vertices.foreach_set("co",co); me.update(); o.hide_render=u<=0
        for d,a,q,v,w_,ph in dr: z=max(-.2,2.0+5*w_*(u-ph)-9*(u-ph)**2); d.location=(x0+a*W_*.9,y0-(1+10*v*(u-ph)),z); d.hide_render=not 0<u-ph<1.2 or z<0; d.scale=(1.4*q,)*3
    s.hooks.append(go); return go
def c2(s):      # the tidal wave of soup over the lot; the pots are empty after it
    lot(s); f=outside_leo(s,-6.5,-19.0); P_=[pot("pa",False),pot("pb",False)]; T=s.b.get("splash",.40); wave_mesh(s,T)
    for t,l,z,y,h in ((0,-14,3.0,-.7,8),(T-.12,-18,3.4,-.6,8),(T+.06,18,2.9,-1.4,-10),(T+.35,22,2.6,-1.3,-14),(T+.8,6,2.4,-.9,-4),(T+1.2,-4,3.5,-.6,-10),(T+1.45,2,3.1,-.6,-4),(T+1.75,-5,3.6,-.6,-10),(T+2.2,0,3.2,-.6,-6),(3.5,-3,3.4,-.6,-8)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(h,0,0); A.upd(); [hand(f,q,loc(f,x*1.12,y,z),(0,-1,0)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    def go(t):
        A.upd(); k=sm((t-T+.12)/.2); a=mix(mix(0,96,k),18,sm((t-T-.5)/.5))
        for o,q,x in zip(P_,"RL",(1,-1)): grip(o,eul(a,0,0),fist(f,q)+V(.06*x,-.06,0),(-.93*x,0,.86)); [setattr(c,"hide_render",t>T+.02) for c in o.children_recursive if c.name.startswith(("pa_l","pb_l"))]
    s.hooks.append(go); mist(s,lambda t:V(-6.5,-26,.06),8,T+.35,2.4,2.6,3.6,"sw"); talk(s,f,"proud"); eye=(-7,-40,5); s.light(eye,(-6.5,-24,1.5)); s.face_light(f,(-6.5,-28,4),80); s.camk(0,(-5.4,-35.5,3.6),(-6.4,-20,2.6),32); s.camk(1.6,(-5.4,-38.0,4.4),(-6.4,-21,2.2),32)
def thermometer(name="thermo"):
    g=SK.empty(name,(0,0,0)); SK.block(name+"_b",(2.0,.22,4.9),(0,0,0),FS.pmat("s12_board","#F4F1E6",.6,.1),g,.12); SK.block(name+"_r",(2.2,.16,5.1),(0,.06,0),FS.pmat("s12_navy","#1D3E8A",.5,.2),g,.14); dk=FS.pmat("e11_dark","#33363D",.4,.2); [SK.block(name+"_t",(.34 if i%2 else .55,.03,.05),(-.62,-.12,-1.2+i*.33),dk,g,.005) for i in range(11)]
    gl=FS.pmat("s12_tube","#D9E2EA",.2,.4); SK.block(name+"_g",(.34,.12,3.9),(.0,-.12,.25),gl,g,.15); E.sphere(name+"_o",.42,(0,-.14,-1.85),own("s12_merc","#E8121C",.5,"#D3141C"),g,seg=30); bar=SK.block(name+"_m",(.20,.10,1.0),(0,0,.5),own("s12_merc","#E8121C",.5,"#D3141C"),SK.empty(name+"_mg",(0,-.17,-1.75),g),.04).parent
    im=Image.new("RGBA",(900,420),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((450,210),"11°F",(29,62,138,255),ImageFont.truetype(IX,330),anchor="mm"); im2=Image.new("RGB",(900,420),(244,241,230)); im2.paste(im,(0,0),im); im2.save(SCR%"eleven")
    return g,lambda u:setattr(bar,"scale",(1,1,mix(3.4,.62,u)))
def d1(s):      # the thermometer drops to 11 degrees
    lot(s); g,setm=thermometer(); g.location=(-1.2,-24,2.7); g.rotation_euler=RD(0,-4,0); T=s.b.get("drop",.25); q=SK._mesh("lab",[(-1.05,0,0),(1.05,0,0),(1.05,0,.98),(-1.05,0,.98)],[(0,1,2,3)],K.pic(SCR%"eleven",.9,.5),SK.empty("labg",(0,-.16,2.50),g),None,[(0,0),(1,0),(1,1),(0,1)]); q.parent.scale=(1.05,)*3; SK.block("labb",(2.35,.14,1.18),(0,-.06,3.0),FS.pmat("s12_navy","#1D3E8A",.5,.2),g,.10)
    def go(t): u=max(0,min(1,(t-T)/.22)); setm(u*u if u<1 else 1); q.hide_render=t<T+.20; g.location.z=2.7+(.10*math.exp(-(t-T-.22)*8)*math.sin((t-T-.22)*40) if t>T+.22 else 0)
    s.hooks.append(go); eye=(-1.1,-32,3.4); s.light(eye,(-1.2,-24,3)); s.camk(0,(-1.0,-32.4,3.7),(-1.2,-24,3.85),36); s.camk(1.4,(-1.1,-31.8,3.6),(-1.2,-24,3.95),36)
def d2(s):      # the freeze races across the soup, Leo slips in the middle
    lot(s); ice=ice_sheet(s); T=s.b.get("freeze",.10); A.upd(); Q=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith("crk")]; cx,cy=-2.5,-21.5; r=random.Random(9); m=FS.pmat("s12_ice","#A9D4EE",.06,.8); SH=[]
    so=random.Random(3); n_=60; P=[(cx,-27.5,.055)]+[(cx+math.cos(k*math.tau/n_)*13.0*j,-27.5+math.sin(k*math.tau/n_)*11.0*j,.055) for k,j in ((k,1+.05*math.sin(k*.9)+.03*math.sin(k*2.3)) for k in range(n_))]; me=bpy.data.meshes.new("pool"); me.from_pydata(P,[],[(0,k+1,(k+1)%n_+1) for k in range(n_)]); me.materials.append(FS.pmat("s12_soupm","#D9902F",.25,.4)); pool=bpy.data.objects.new("pool",me); bpy.context.scene.collection.objects.link(pool)
    for i in range(46):
        a=r.uniform(0,6.28); q=r.uniform(.4,12.5); o=SK.block("shard",(r.uniform(.12,.3),r.uniform(.12,.3),r.uniform(.5,1.2)),(cx+q*math.cos(a),cy+q*math.sin(a)*.8,0),m,None,.02,taper=(.1,.1)); o.rotation_euler=RD(r.uniform(-25,25),r.uniform(-25,25),0); SH.append((o,q,o.location.copy()))
    f=outside_leo(s,-2.5,-21.0); W_=((0,0,3,3,2.4,2.4,0),(14,-10,28,-10,4.0,2.2,-.25),(-8,12,-20,24,2.3,4.0,.30),(20,-6,24,24,3.6,3.6,.05),(-12,-14,-26,14,2.2,4.1,-.30),(10,14,12,-28,4.1,2.4,.28))
    for i in range(14):
        t=i*.24; A.zero(f); x_,y_,l,q_,zr,zl,dx=W_[0 if i==0 else 1+(i-1)%5]; f.root.location=V(-2.5+dx,-21.0,.05); f.root.rotation_euler.y=rad(y_*.5); f.torso.rotation_euler=RD(x_,y_*.6,0); f.head.rotation_euler=RD(-x_*.5,-y_*.6,0); f.legs["L"].rotation_euler.x=rad(l); f.legs["R"].rotation_euler.x=rad(q_); A.upd(); [hand(f,q,loc(f,x*1.65,-.4,z),(x,-.3,.2)) for q,x,z in (("R",1,zr),("L",-1,zl))]; s.pose(f,t)
    im=ice.data.materials[0]; jr=random.Random(4); JG=[(1. if k%2 else .74)*jr.uniform(.86,1.12) for k in range(72)]; FZ=[]      # the freeze has a jagged edge: one flat star per picture, never past the edge of the lot
    for n in range(31):
        R_=1.32*13.5*sm(n/30/.95)+.02; P=[(cx,cy,.082)]+[(max(-16,min(10,cx+R_*j*math.cos(k*math.tau/72))),max(-38,min(-16.3,cy+R_*j*math.sin(k*math.tau/72))),.08) for k,j in enumerate(JG)]
        me=bpy.data.meshes.new(f"frz{n}"); me.from_pydata(P,[],[(0,k+1,(k+1)%72+1) for k in range(72)]); me.materials.append(im); o=bpy.data.objects.new(f"frz{n}",me); bpy.context.scene.collection.objects.link(o); FZ.append(o)
    def go(t):
        R_=13.5*sm((t-T)/.95); n=round((t-T)*30); ice.hide_render=n<=30
        for k,o in enumerate(FZ): o.hide_render=k!=n and t>.02; o.location.z=0 if k==n else -3      # all under the ground in the first picture: the exporter leaves out what it never sees there
        for o,p in Q: o.hide_render=(p.xy-V(cx,cy,0).xy).length>R_*.95
        for o,q,p in SH: k=max(0,min(1,(R_-q)/1.2)); d=max(0,min(1,(R_-q-3)/5)); o.scale=(1,1,max(.01,k*(1-d*.75))); o.hide_render=k<=0
    s.hooks.append(go); s.face(f,-9,"uhoh"); s.face(f,T+.5,"terrified_shout"); s.face(f,T+1.0,"terrified"); eye=(-2,-38,5); s.light(eye,(-2.5,-22,2)); s.face_light(f,(-2.5,-30,4),80); s.camk(0,(-1.6,-35.0,5.4),(-2.5,-21,1.9),32); s.camk(2.8,(-1.8,-32.0,4.6),(-2.5,-21,2.3),32)
def spin_path(t,T=2.2):
    u=min(1,t/T); return mix(12,1.9,1-(1-u)**1.4),mix(-31,-25.0,u),180*0+360*(1-(1-u)**1.4)+0
def e1(s):      # the green hatchback spins in
    lot(s,ice=1); C,d=hatch(s,20,-31,0)
    [setattr(o,"hide_render",False) for o in []]; hd=d.head; d.root.location.z+=0; 
    for i in range(10): t=i*.24; hand(d,"R",P7.at(C,.1,-.6,5.6+.3*(i%2)),(0,.3*(1 if i%2 else -1),1),(-1,0,0)); s.pose(d,t)
    s.hooks.append(lambda t:(lambda p:(P7.place(C,p[0],p[1],p[2]),C["obj"].location.__setitem__(2,.08),P7.roll(C,-t*6,0)))(spin_path(t))); s.face(d,-9,"huge_joy"); eye=(-6,-40,8); s.light(eye,(4,-24,1.5)); s.camk(0,(-4.0,-39.5,8.2),(8.0,-27,1.8),27); s.camk(2.2,(-3.0,-39.0,7.4),(3.9,-23.5,2.2),27)
def e2(s):      # he waves through the sunroof
    lot(s,ice=1); C,d=hatch(s,0,0,0,False); d=CK.make("customer2"); A.place(d,dict(pos=(.42,-.45,2.80),rot=0,seated=False)); nolegs(d); A.upd(); P7.ride(C,d); P7.place(C,3,-25,-60); A.upd()
    for i in range(12): t=i*.2; a=1 if i%2 else -1; A.zero(d); d.head.rotation_euler=RD(-4,6*a,38-76*sm(t/2.2)); A.upd(); hand(d,"R",loc(d,1.35+.40*a,-.35,4.3),(.3*a,0,1),(0,1,0)); hand(d,"L",loc(d,-1.35,-.25,2.75),(-.3,-1,0)); s.pose(d,t)
    s.hooks.append(lambda t:(P7.place(C,mix(6.0,3.4,min(1,t/2)),mix(-26.5,-25.2,min(1,t/2)),-55+110*sm(t/2.2)),C["obj"].location.__setitem__(2,.08),P7.roll(C,-t*6,0))); talk(s,d,"huge_joy","1205"); eye=(-3,-36,6); s.light(eye,(4,-25,4)); s.face_light(d,(3,-36,7),90); s.camk(0,(1.5,-37.4,7.0),(5.6,-26,4.5),33); s.camk(2.2,(1.2,-36.0,6.8),(3.6,-25.2,4.7),33)
def bucket(f,q="R"):
    b=SK.empty("salt",(0,0,0)); m=FS.pmat("s12_red","#D3141C",.35,.3); K.lathe("salt_b",[(0,0),(.34,0),(.46,.80),(.42,.80),(.32,.05),(0,.05)],m,b); E.sphere("salt_t",.40,(0,0,.70),SN(),b,seg=20).scale=(1,1,.35); bail(b,"salt_h",.44,.74,.62); o=bpy.data.objects.get("salt_h"); return b
def salt(s,src,t0,n=46,dirn=(0,-1,.6),seed=5,rate=.03,sp=6.):
    r=random.Random(seed); m=FS.pmat("s12_salt","#FFFFFF",.5,.2); me=SK.block("grain",(.10,.10,.10),(0,0,-90),m,None,.01); O=[]
    for i in range(n): o=bpy.data.objects.new("grain",me.data); bpy.context.scene.collection.objects.link(o); O.append((o,t0+i*rate,V(*dirn)*sp*r.uniform(.6,1.2)+V(r.uniform(-2,2),r.uniform(-1,1),r.uniform(-.5,1.8)),r.uniform(0,6)))
    pos={}
    def go(t):
        for i,(o,tt,v,a) in enumerate(O):
            u=t-tt; o.hide_render=u<0
            if u>=0: p=src(tt); z=p.z+v.z*u-9*u*u; o.location=(p.x+v.x*u,p.y+v.y*u,z) if z>.1 else o.location; o.rotation_euler=(a+u*9 if z>.1 else a,a,0)
    s.hooks.append(go)
def sprint(s,cam=0,cards_=True,x0=-9,x1=1.5,y=-20.0,T=1.9,rot=78):
    lot(s,ice=1); f=outside_leo(s,x0,y,rot); b=bucket(f); g=K.get("paper",id="fc",picture=SCR%"mito",w=1.15,h=.82,bow=0,curl=0) if 0 else SK._mesh("fc",[(-.62,0,0),(.62,0,0),(.62,0,.88),(-.62,0,.88)],[(0,1,2,3)],K.pic(SCR%"mito",.85,.6),SK.empty("fcg",(0,0,0)),None,[(0,0),(1,0),(1,1),(0,1)]).parent; bk=SK.block("fcb",(1.26,.03,.90),(0,.03,.44),FS.pmat("s12_card","#FBFAF4",.8,0),g,.004); return f,b,g
def f1(s):      # sprints out, the salt bucket swings from his left hand, cards in the right
    f,b,g=sprint(s); n=34
    for i in range(n):
        t=i*.09; a=swing(t,.72); A.zero(f); run(f,t,(-6.7,-15.0,.05),(-1.6,-27.0,.05),2.6,per=.44); f.root.rotation_euler.z=rad(18); f.head.rotation_euler=RD(-8,0,-10+6*a); A.upd(); hand(f,"L",loc(f,-1.5,-.75-.55*a,2.65+.55*a),(-.3,-.8,.2)); hand(f,"R",loc(f,1.22,-.85,4.0+.15*a),(0,0,1),(0,1,0)); s.pose(f,t)
    def go(t): A.upd(); a=swing(t,.72); card_in(g,f,"R",6*a,8); grip(b,eul(0,20+38*a,108),fist(f,"L")+V(0,-.05,-.04),(0,0,1.36))
    s.hooks.append(go); salt(s,lambda t:V(mix(-6.7,-1.6,t/2.6)-1.35,mix(-15,-27,t/2.6)-1.9,2.25),.15,64,(-.25,-1,.75),rate=.038); talk(s,f,"shouting"); eye=(-3,-38,4); s.light(eye,(-4,-21,2.5)); s.face_light(f,(-3,-34,4),100); s.camk(0,(-4.6,-33.0,3.0),(-6.4,-15,3.0),32); s.camk(2.7,(-3.6,-40.2,3.2),(-1.9,-26,2.9),32)
def f2(s):      # flash cards up, the bucket in the other hand, the car comes sliding from behind
    f,b,g=sprint(s); C,d=hatch(s,9,-26,0)
    for i in range(16):
        t=i*.17; a=1 if i%2 else -1; A.zero(f); f.torso.rotation_euler=RD(8,4*a,-8); f.head.rotation_euler=RD(-4,0,-12); f.root.rotation_euler.z=rad(24); f.root.location=V(-3.6,-24.2,.05+.10*(i%2)); f.legs["L"].rotation_euler.x=rad(20*a); f.legs["R"].rotation_euler.x=rad(-20*a); A.upd(); hand(f,"R",loc(f,1.22,-.85,4.05+.12*a),(0,0,1),(0,1,0)); hand(f,"L",loc(f,-1.30,-1.0+.35*a,2.45+.4*a),(-.3,-.8,.2)); s.pose(f,t)
    def go(t): A.upd(); a=-math.cos(math.pi*t/.17); card_in(g,f,"R",5*a,14); grip(b,eul(0,18+32*a,114),fist(f,"L")+V(0,-.05,-.04),(0,0,1.36)); P7.place(C,mix(14,5.6,sm(t/2)),mix(-27.5,-22,sm(t/2)),mix(-30,40,t/2)); C["obj"].location.z=.08; P7.roll(C,-t*6,0)
    s.hooks.append(go); salt(s,lambda t:V(-4.9,-26.0,2.0),.0,56,(-.25,-1,.75)); talk(s,f,"shouting","1206"); s.face(d,-9,"huge_joy"); eye=(-3,-35,4); s.light(eye,(-3,-24,3)); s.face_light(f,(-3.4,-32,4),90); s.camk(0,(-3.3,-34.6,3.9),(-3.15,-24,3.2),34); s.camk(2.5,(-3.4,-33.2,3.8),(-3.2,-24,3.3),34)
def f3(s):      # the bumper stops two inches from the glass
    lot(s,bank=False,ice=1); C,d=hatch(s,1.9,-24,-90); T=s.b.get("stop",.95); r=random.Random(4); m=SN(); [setattr(E.sphere("mound",1,(x,-14.9,0),m,None,seg=24),"scale",(1.6,.9,1.0)) for x in (-3.2,7.2,10,13)]; f=outside_leo(s,5.0,-14.6,-66); b=bucket(f); g=SK._mesh("fc",[(-.62,0,0),(.62,0,0),(.62,0,.88),(-.62,0,.88)],[(0,1,2,3)],K.pic(SCR%"mito",.85,.6),SK.empty("fcg",(0,0,0)),None,[(0,0),(1,0),(1,1),(0,1)]).parent; SK.block("fcb",(1.26,.03,.90),(0,.03,.44),FS.pmat("s12_card","#FBFAF4",.8,0),g,.004)
    for t,l,a in ((0,14,0),(T-.1,18,0),(T+.05,-12,1),(T+.35,-4,1),(T+.7,-9,1),(T+1.0,-4,1),(2.4,-6,1)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(-4,0,8); A.upd(); hand(f,"R",loc(f,1.25,-.7,3.7+.25*a),(0,-.2,1),(0,1,0)); hand(f,"L",loc(f,-1.62,-.75,2.75+.30*a),(-.4,-.8,.1)); s.pose(f,t)
    Y0=-13.42-.28-4.46; s.hooks.append(lambda t:(P7.place(C,1.9,mix(Y0-9.5,Y0,1-(1-min(1,t/T))**2),-90-(8*(1-min(1,t/T)))),C["obj"].location.__setitem__(2,.05),P7.roll(C,-min(t,T)*5,0),setattr(C["body"].rotation_euler,"y",rad(3*math.exp(-max(0,t-T)*4)*math.cos((t-T)*14)) if t>T else 0.),A.upd(),card_in(g,f,"R",0,-55),grip(b,eul(14*math.exp(-max(0,t-T)*2)*math.sin((t-T)*9),0,-66),fist(f,"L")+V(0,0,-.04),(0,0,1.36)))); s.face(f,-9,"terrified_shout"); s.face(f,T+.95,"disbelief"); s.face(d,-9,"huge_joy"); salt(s,lambda t:V(3.5,-14.0,2.5),0,40,(-1,-.35,.3)); eye=(-6,-22,3); s.light(eye,(0,-16,2.5)); s.face_light(f,(-7,-24,4),80); s.camk(0,(-9.4,-20.5,3.1),(-.4,-16.6,2.5),30); s.camk(T,(-8.6,-17.3,3.3),(-.2,-15.5,2.55),31); s.camk(2.4,(-7.9,-16.9,3.2),(-.1,-15.3,2.55),31)
def g1(s):      # Mom hands the bag through the car window, Grandpa sips
    lot(s,bank=False,ice=1); hide("front_lanB"); PL.door_open(s.S["rest"],86); C,d=hatch(s,-10.0,-18.1,-90,False); d=CK.make("customer2"); q_=P7.seat(C); q_["pos"]=(q_["pos"][0]+1.75,q_["pos"][1],q_["pos"][2]); q_["rot"]-=35; A.place(d,q_); nolegs(d); A.upd(); d.head.rotation_euler=RD(0,0,-60); P7.ride(C,d); s.pose(d,0); P7.window(C,1,"passenger"); P7.window(C,1,"driver"); m=CK.make("mom"); A.place(m,dict(pos=(-6.3,-18.4,.04),rot=-48,seated=False)); gp=CK.make("grandpa"); A.place(gp,dict(pos=(-4.75,-14.6,.04),rot=6,seated=False)); cp=P7.tea_cup("cup"); cp.scale=(1.35,)*3; T=s.b.get("give",.55); G=bag("bg",(0,0,0),0,.82,False,"57"); f=outside_leo(s,-3.0,-17.7,-14); q=shovel(); q.scale=(.84,)*3
    P7.place(C,-10.0,-18.1,-90); C["obj"].location.z=.05; A.upd(); tgt=P7.at(C,-.2,2.0,3.1)
    for t,u in ((0,0),(T,1),(T+.9,1),(T+1.3,.2),(T+1.9,0),(T+2.4,.08),(4,0)): A.zero(m); m.torso.rotation_euler=RD(3+10*u,0,-14*u); m.head.rotation_euler=RD(0,0,-20*u+ (30 if t>T+1 else 0)); A.upd(); h=loc(m,-.7,-1.0,2.6).lerp(tgt+V(.35,0,.25),u); hand(m,"L",h,(-1,-.4,0)); hand(m,"R",loc(m,1.0,-.3,1.9),(0,-.6,-.6)); s.pose(m,t)
    for i in range(11):
        t=i*.4; k=.9<=t%2.0<=1.7; A.zero(gp); gp.head.rotation_euler=RD(-9 if k else 4,0,0); A.upd(); z=2.92 if k else 2.15; hand(gp,"R",loc(gp,.44,-.86,z),(-.7,-.6,0),(1,0,.4)); hand(gp,"L",loc(gp,-.44,-.86,z),(.7,-.6,0),(-1,0,.4)); s.pose(gp,t)
    def sho(t): k=(1+math.cos(math.pi*t/.24))/2; return eul(10-8*k,15,-14),loc(f,.42,-1.22,2.05+.50*k)
    for i in range(36):
        t=i*.12; Q,L_=sho(t); k=(1+math.cos(math.pi*t/.24))/2; A.zero(f); f.torso.rotation_euler.x=rad(14-18*k); f.head.rotation_euler=RD(4*(1-k),0,8); A.upd(); hand(f,"R",L_+Q@V(0,0,.55),(-.2,-.8,.1)); hand(f,"L",L_+Q@V(0,0,-.35),(.3,-.8,.1)); s.pose(f,t)
    def go(t):
        A.upd(); h=fist(m,"L"); G.location=h+V(-.25,-.10,-.95) if t<T+.5 else (h+V(-.25,-.10,-.95)).lerp(tgt+V(-1.1,-.1,-1.35),sm((t-T-.5)/.35)); [setattr(o,"hide_render",t>T+1.15) for o in G.children_recursive if o.type=="MESH"]
        c=(fist(gp,"R")+fist(gp,"L"))/2; cp.location=c+V(0,-.10,-.22); cp.rotation_euler=RD(-14 if .9<=t%2.0<=1.7 else 0,0,0)
        Q,L_=sho(t); grip(q,Q,L_,(0,0,0))
    s.hooks.append(go); talk(s,m,"deadpan","1207"); s.face(gp,-9,"serene"); s.face(f,-9,"exhausted"); s.face(d,-9,"huge_joy"); eye=(-5.4,-29,4); s.light(eye,(-7,-15,3)); [s.face_light(x,eye,70) for x in (m,gp,f)]; s.camk(0,(-3.4,-29.6,4.5),(-5.2,-17.2,2.8),32); s.camk(3.9,(-3.7,-28.6,4.4),(-4.7,-17.2,2.8),32)
def h1(s):      # Booth Four, the steaming cup goes up to his lips
    f=seat(s); cp=P7.tea_cup("cup"); cards((-.95,.35,TZ),24,10,"rink"); cards((1.45,.35,TZ),24,-14,"dna","ce"); K_=K.get("steam",id="ts",loc=(.15,.72,TZ+.55),w=.7,h=1.2,a=.7); cp.scale=(1.35,)*3; T=s.b.get("lift",.85); C0,C1=V(.15,.60,TZ),V(.15,.72,2.62); U=lambda t:sm((t-T)/.55)
    for i in range(26):
        t=i*.1; u=U(t); A.zero(f); f.torso.rotation_euler.x=rad(12-6*u); f.head.rotation_euler.x=rad(-3+3*u); A.upd(); c=C0.lerp(C1,u); [hand(f,q,c+V(x*.66,.10,.24),(-x*.8,-.35,0),(x*.2,0,1)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    s.hooks.append(lambda t:(setattr(cp,"location",C0.lerp(C1,U(t))),setattr(K_,"location",C0.lerp(C1,U(t))+V(.04*math.sin(t*2),-.06,.50)),setattr(K_,"scale",(1+.08*math.sin(t*3),1,1+.10*math.sin(t*2.3)))))
    talk(s,f,"satisfied","1208"); eye=(.3,-6,4.2); s.light(eye,(.15,2,3.4),[(.15,1.9,3.8)]); s.camk(0,(-.35,-4.9,4.0),(-.05,1.5,3.50),36); s.camk(2.4,(-.25,-4.3,3.9),(-.05,1.5,3.55),36)
def plow(s,x,y):
    g=SK.empty("plow",(x,y,.05)); yl=FS.pmat("s12_yellow","#F2B40C",.4,.3); dk=FS.pmat("e11_dark","#33363D",.4,.2); st=FS.pmat("s12_steel","#B5B8BD",.28,.2,metallic=.7); gl=FS.pmat("s12_glass","#9CC4DE",.1,.5)
    for a,b,m,v in (((9,4.6,1.0),(2.0,0,2.0),dk,.1),((4.4,4.8,3.6),(-2.0,0,4.3),yl,.3),((6.4,4.8,4.4),(4.0,0,4.8),yl,.25),((.10,4.0,1.5),(-4.22,0,5.1),gl,.04),((2.4,.10,1.4),(-2.2,-2.42,5.1),gl,.04),((2.4,.10,1.4),(-2.2,2.42,5.1),gl,.04),((1.4,4.0,1.4),(-4.6,0,2.9),yl,.25),((.4,3.6,.22),(-2.0,0,6.25),dk,.05)): SK.block("plow_b",a,b,m,g,v)
    [E.cyl("plow_w",1.15,.8,(q,w,1.10),FS.pmat("p7_tyre","#1A1A1D",.72,.08),g,rot=(rad(90),0,0),seg=36,bevel=.12) for q in (-3.0,2.8,5.6) for w in (-2.1,2.1)]; [E.sphere("plow_l",.42,(q,w,6.5),own("s12_amber","#FF9A10",1.4,"#FF9A10"),g,seg=20) for q,w in ((-2,-1.3),(-2,1.3))]; [E.cyl("plow_h",.36,.12,(-5.32,w,2.9),own("s12_lamp","#FFF2CC",1.2,"#FFF2CC"),g,rot=(0,rad(90),0),seg=24) for w in (-1.4,1.4)]
    b=SK.empty("plow_bl",(-6.6,0,0),g); b.rotation_euler.z=rad(-14); K_=[(-.55*math.sin(a),2.6*(i/8)) for i,a in enumerate([math.pi*i/8 for i in range(9)])]; n=len(K_); vs=[(x_+q,w,z) for q in (0,.14) for w in (-3.6,3.6) for x_,z in K_]; F=[]
    for i in range(n-1): F+=[(i,n+i,n+i+1,i+1),(2*n+i,2*n+i+1,3*n+i+1,3*n+i)]
    SK._mesh("plow_blade",vs,F,yl,b); SK.block("plow_edge",(.16,7.2,.22),(0,0,.10),st,b,.03); return g
def i1(s):      # the city plow buries the lot
    lot(s,clear=True,n=120); hide("lot"); SK.block("lotc",(120,70,.5),(0,-48.7,-.22),FS.pmat("s12_wet","#59616E",.55,.1),None,0); g=plow(s,0,-27); T=s.b.get("pass",.2); m=FS.pmat("s12_slush","#DCE4EE",.8,0,bump=.2,bscale=4); r=random.Random(8); W_=[]; X=lambda t:mix(16,-26,(t-T)/1.3)
    for i in range(34): x=14-i*1.05; o=E.sphere("slush",1,(x,-22.6+r.uniform(-.8,.8),0),m,None,seg=18); W_.append((o,x,r.uniform(1.3,1.9),r.uniform(4.4,5.6),r.uniform(1.7,2.3),6.6,2.4))
    for y,h in ((-26.2,4.0),(-29.6,3.0),(-32.8,2.0)):      # behind the truck the whole lot fills up
        for i in range(18): x=14-i*2.0+r.uniform(-.4,.4); o=E.sphere("slush",1,(x,y+r.uniform(-.5,.5),0),m,None,seg=18); W_.append((o,x,r.uniform(1.8,2.5),h*r.uniform(.85,1.2),r.uniform(1.8,2.3),-9.6,3.0))
    D=[]
    for i in range(70): o=E.sphere("slb",r.uniform(.12,.42),(0,0,-90),m,None,seg=10) if i<8 else bpy.data.objects.new("slb",D[i%8][0].data); i<8 or bpy.context.scene.collection.objects.link(o); D.append((o,r.uniform(0,1.7),r.uniform(1.5,6),r.uniform(3,9),r.uniform(-4,1)))
    def go(t):
        x=X(t); g.location=(x,-27.4,.05)
        for o,q,a,h,b,e,w in W_: k=sm((q-(x-e))/w); o.scale=(a,b*(.3+.7*k),max(.01,h*k)); o.hide_render=k<=.01
        for o,u,vy,vz,vx in D: tt=T+u; k=t-tt; z=.8+vz*k-9*k*k; o.location=(X(tt)-6.4+vx*k,-24.6+vy*k,z); o.hide_render=not(k>0 and z>0)
    s.hooks.append(go); s.kind="street"; eye=(-5,-46,8); s.light(eye,(-4,-22,2)); s.camk(0,(-2.5,-47,7.2),(-3.6,-20,4.4),30); s.camk(2.2,(-3.0,-44.5,6.8),(-4.0,-20,4.0),30)
def i2(s):      # the same red shovel, the blade flat into his face
    m=CK.make("mom"); A.place(m,dict(pos=(-1.45,-2.6,0),rot=36,seated=False)); f=CK.make("leo"); A.place(f,dict(pos=(1.35,-2.7,0),rot=-36,seated=False)); q=shovel(); K=.84; q.scale=(K,)*3; T=s.b.get("shove",1.8); A.zero(f); A.upd(); qa=eul(0,4,216)
    S0=loc(m,.62,-1.25,2.75*K); B1=loc(f,-.10,-1.08,2.62); H1=loc(m,-1.22,-1.02,2.30); Z=(H1-B1).normalized(); Y=(loc(f,0,1,0)-loc(f,0,0,0)); Y=(Y-Z*Y.dot(Z)).normalized(); X=Y.cross(Z); qb=Matrix((X,Y,Z)).transposed().to_quaternion(); R1=B1+Z*1.62*K; U=lambda t:sm((t-T+.30)/.30)
    def sho(t):
        u=U(t); k=.10*math.exp(-(t-T)*7)*math.cos((t-T)*30) if t>T else 0; return qa.slerp(qb,u),S0.lerp(R1,u)+V(.10*math.sin(math.pi*u),-1.0*math.sin(math.pi*u),-.25*math.sin(math.pi*u))+Z*k
    for t in (0,.35,.9,1.6,2.4,3.2,T-.45,T-.30,T-.24,T-.18,T-.12,T-.06,T,T+.1,T+.25,6):
        if t!=0 and t<=0: continue
        u=U(t); p=.35<=t<=T-.45; w=sm((t-T+.02)/.08); Q,L_=sho(t); A.zero(m); m.torso.rotation_euler=RD(2+10*u,0,0); m.head.rotation_euler=RD(0,0,-34 if p and t<2 else 0); A.upd(); hand(m,"R",L_+Q@V(0,0,mix(.40,.20,u)),(-.3,-.8,.2))
        if p and t<2: A.point_hand(m,"L"); m.set_hand("L","point"); m.reach("L",loc(m,-1.75,-.75,3.1)); m.orient_hand("L",m.root.matrix_world.to_3x3()@V(-1,-.4,.05),(0,0,1))
        else: hand(m,"L",L_+Q@V(0,0,mix(-.30,1.95*K,u**.5)),(.3,-.8,.2))
        s.pose(m,t); A.zero(f); f.torso.rotation_euler.x=rad(2-12*w); f.head.rotation_euler=RD(-6*w,0,20 if p and t<2 else 0); A.upd(); [hand(f,k,loc(f,x*mix(1.1,1.62,w),mix(-.4,-.15,w),mix(1.9,2.7,w)),(0,-.5,-.5) if w<.5 else (x*.4,-.3,.7)) for k,x in (("R",1),("L",-1))]; s.pose(f,t)
    def go(t): Q,L_=sho(t); grip(q,Q,L_,(0,0,0))
    s.hooks.append(go); talk(s,m,"deadpan","1209"); s.face(f,-9,"exhausted"); s.face(f,.5,"disbelief"); s.face(f,T-.22,"terrified"); eye=(0,-9.6,4); s.light(eye,(0,-2.6,3.2),[(-1.4,-2.9,3.8),(1.3,-3.0,4)]); s.camk(0,(.2,-12.6,4.1),(.05,-2.6,2.95),37); s.camk(5,(.3,-11.8,4.0),(.22,-2.6,3.0),37)
ALL={k:v for k,v in globals().items() if len(k)==2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__==__name__}
KIND={k:"street" for k in ALL}; KIND.update(b3="room",h1="room",h2="room",i2="room")
if __name__=="__main__":
    n,fr=sys.argv[1],[int(x) for x in sys.argv[2].split(",")]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 60; s=Shot(KIND.get(n,"room")); s.len=plan.info(n)[0]/plan.FPS; s.off,s.b=plan.info(n)[1:]; ALL[n](s); s.render(n,fr,pct)
