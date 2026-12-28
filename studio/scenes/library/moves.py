"""moves.py: the moves, props and effects that were written for single episodes, ready to use again. `from moves import *` also gives everything of base.py.
Measured words for talk(): W.update(json.load(open(HERE + "/words11.json"))). Look here before writing a new helper; when an episode makes a good new one, add it here."""
from base import *
import bpy
W = {}      # line -> measured words
VS = ["AH", "EH", "OH", "EH", "AH", "EE"]


# ---------------------------------------------------------------- made for Episode 11
def talk(s,f,mood,line=None,gaze=(0,0),lid=0.,frm=-9,upto=99):
    """mouth from the measured words; s.off = second of this shot at which the line starts"""
    s.face(f,frm,mood,None,gaze,lid)
    ws=W.get(line,{}).get("words",[])
    for k,(w,a,b) in enumerate(ws):
        n=max(1,round((b-a)/.13)); nx=ws[k+1][1] if k+1<len(ws) else 99
        for j in range(n):
            t=s.off+a+(b-a)*j/n
            if frm<=t<upto: s.face(f,t,mood,VS[(k*2+j)%len(VS)],gaze,lid)
        if nx-b>.05 and frm<=s.off+b<upto: s.face(f,s.off+b,mood,None,gaze,lid)
def drop(o,t0,p0,p1,g=26.,spin=(0,0,0),bounce=.0,rot=(0,0,0)):
    p0,p1=V(*p0),V(*p1); T=math.sqrt(2*max(.01,p0.z-p1.z)/g)
    def go(t):
        u=max(0,min(1,(t-t0)/T)); q=p0.lerp(p1,u); q.z=p0.z-(p0.z-p1.z)*u*u; v=t-t0-T
        if 0<v<.22: q.z+=bounce*math.sin(math.pi*v/.22)
        o.location=q; o.rotation_euler=[rad(r+k*(1-u)) for r,k in zip(rot,spin)]
    return go
def hand(f,q,p,fwd=None,up=(0,0,1),kind="mitt"):
    f.set_hand(q,kind); f.reach(q,p)
    if fwd: f.orient_hand(q,fwd,up)
def loc(f,x,y,z): return f.root.matrix_world@V(x,y,z)
def shake(f,s,t0,t1,amp=.03,step=1/12,seed=1):
    """trembling: small random offsets of the whole figure"""
    r=random.Random(seed); K_=[(r.uniform(-amp,amp),r.uniform(-amp,amp)) for _ in range(99)]
    def go(t):
        t=round(t*30)/30      # nearest picture: its two moments must not land in different steps (doubled face)
        if t0<=t<t1: a=K_[int((t-t0)/step+1e-6)]; f.root.location=f.root.location+V(a[0],a[1],0)
    s.hooks.append(go)
def own(n,c,e,base): return P7.own_glow(n,c,e,base)
def bag(name,loc,rot=0,s=1.,white=True,order="14"):
    g=K.get("takeout_bag",id=name,order=order,loc=loc,rot=rot,stamp="THANK YOU",col="#EFEDE6" if white else "#A97842"); g.scale=(s,s,s); return g
def clone(g,loc,rot=0,s=None,tilt=0):
    """same meshes again, no extra memory"""
    def c(o,par):
        n=o.copy(); bpy.context.scene.collection.objects.link(n); n.parent=par
        if par is not None: n.matrix_parent_inverse=o.matrix_parent_inverse.copy()
        for k in o.children: c(k,n)
        return n
    n=c(g,None); n.location=loc; n.rotation_euler=(rad(tilt),0,rad(rot))
    if s: n.scale=(s,s,s)
    return n
def rows(P,name="wb",s=.80,seed=3):
    r=random.Random(seed); G=[bag(f"{name}{i}",(0,0,-60),0,s,True,o) for i,o in enumerate(("388","396","401"))]; O=[]
    for i,p in enumerate(P): O.append(clone(G[i%3],p[:3],(p[3] if len(p)>3 else 0)+r.uniform(-20,20),s*r.uniform(.94,1.06)))
    return O
def lap(pic="closes",at_=(.15,.60,TZ),rot=180,open=106,pics=(),id="lap"):
    """laptop with several pictures: returns g, setp(name)"""
    g=K.get("laptop",id=id,loc=at_,rot=rot,picture=SCR%pic,open=open); lid=bpy.data.objects[id+"_lid"]; O={pic:None}
    for i,p in enumerate(pics): y=-.024; O[p]=SK._mesh(f"{id}_p{i}",[(-.775,y,.115),(.775,y,.115),(.775,y,1.025),(-.775,y,1.025)],[(0,1,2,3)],K.pic(SCR%p,.95,.4),lid,None,[(0,0),(1,0),(1,1),(0,1)])
    def setp(n): [setattr(o,"hide_render",k!=n) for k,o in O.items() if o]
    setp(pic); return g,setp
def blink(s,setp,a,b,per=.42,on=.26): s.hooks.append(lambda t:setp(a if (t%per)<on else b))
def smooth(P,k=7):
    """Catmull-Rom: cables without corners"""
    P=[V(*p) for p in P]; Q=[P[0]*2-P[1],*P,P[-1]*2-P[-2]]; O=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(k): u=j/k; O.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
    return O+[tuple(P[-1])]
def tube(name,P,r,mat,parent=None,seg=60):
    P=smooth(P); return PA.tube(name,P,[r]*len(P),mat,parent,seg,10)
def brick(cord=True,name="brick"):
    """white laptop charger: brick, two prongs, short coiled cable"""
    g=SK.empty(name,(0,0,0)); g["prop"]="brick"; w=FS.pmat("e11_white","#F3F3F0",.35,.25); SK.block(name+"_b",(.62,.34,.62),(0,0,.31),w,g,.09); SK.block(name+"_l",(.20,.012,.20),(0,-.172,.33),FS.pmat("e11_grey","#C9CBCF",.5,.1),g,.05)
    st=FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8); [SK.block(name+"_p",(.05,.20,.12),(x,.26,.36),st,g,.012) for x in (-.12,.12)]
    if cord: tube(name+"_c",[(.30,0,.10),(.46,0,.04),(.55,.05,.18),(.47,.02,.34),(.40,-.05,.18),(.50,-.10,.02),(.66,-.05,.10),(.80,0,.02)],.032,w,g)
    K.grip(g,(-.31,0,.31),(0,0,1),(1,0,0),"palm"); K.grip(g,(.31,0,.31),(0,0,1),(-1,0,0),"palm"); return g
def cord(name="cord",L_=2.2):
    """loose cable that hangs from the hand: root = the plug end in the hand, swings around it"""
    g=SK.empty(name,(0,0,0)); w=FS.pmat("e11_white","#F3F3F0",.35,.25); dk=FS.pmat("e11_dark","#33363D",.4,.2)
    SK.block(name+"_plug",(.26,.17,.36),(0,0,-.22),w,g,.05); SK.block(name+"_tip",(.14,.09,.16),(0,0,-.46),FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8),g,.02)
    [setattr(o,"location",o.location+V(0,0,-.95)) for o in g.children]; tube(name+"_c",[(0,0,-1.0),(.03,0,-.5),(0,0,-.1),(0,0,.15),(-.10,.05,.38),(-.42,.08,.30),(-.58,.08,-.4),(-.50,.08,-1.3),(-.66,.08,-L_)],.045,w,g); return g
def tenner(name="ten"):
    im=Image.new("RGB",(1290,600),(222,236,214)); d=ImageDraw.Draw(im); d.rounded_rectangle([18,18,1271,581],24,outline=(38,110,62),width=22); d.ellipse([430,90,860,510],outline=(38,110,62),width=14); f=ImageFont.truetype(IX,300); d.text((645,300),"$10",(24,92,48),f,anchor="mm")
    f=ImageFont.truetype(IX,120); [d.text(p,"10",(24,92,48),f,anchor="mm") for p in ((130,110),(1160,110),(130,490),(1160,490))]; p=SCR%"ten"; im.save(p)
    return K.get("money",id=name,value=10,picture=p) if 0 else _note(name,p)
def _note(name,p,w=1.25,h=.58):
    g=SK.empty(name,(0,0,0)); g["prop"]="note"; m=K.pic(p,.35,.7); n=6; q=lambda i:(w*(i/n-.5),.06*math.sin(math.pi*i/n))
    for k,y0 in enumerate((0,.012)):
        vs=[];uv=[]
        for i in range(n+1): x,y=q(i); vs+=[(x,y+y0,0),(x,y+y0,h)]; uv+=[(i/n if k==0 else 1-i/n,0),(i/n if k==0 else 1-i/n,1)]
        SK._mesh(f"{name}_{k}",vs,[(2*i,2*i+2,2*i+3,2*i+1) if k==0 else (2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],m,g,None,uv)
    return g
def specs(f):
    """party glasses: two golden stars with a pink bridge"""
    g=SK.empty("specs",(0,-f.hd/2-.07,f.CH+f.hh*.46),f.head); m=FS.pmat("e11_gold","#FFC42E",.3,.4,metallic=.2); p=FS.pmat("e11_pink","#FF4FA0",.4,.3)
    for x in (-.32,.32):
        P=[]
        for i in range(11): r=.33 if i%2==0 else .20; a=rad(90+36*i); P.append((x+r*math.cos(a),0,r*math.sin(a)))
        for a,b in zip(P,P[1:]): c=(V(*a)+V(*b))/2; d=V(*b)-V(*a); o=SK.block("specs_s",(d.length+.05,.06,.065),c,m,g,.02); o.rotation_euler=(0,-math.atan2(d.z,d.x),0)
    SK.block("specs_b",(.22,.06,.06),(0,0,.02),p,g,.02); [SK.block("specs_a",(.05,f.hd*.7,.06),(q*(f.hw/2+.05),f.hd*.35,.0),m,g,.02) for q in (-1,1)]; return g
def stapler(name="stap"):
    g=SK.empty(name,(0,0,0)); r=FS.pmat("e11_red","#D3222A",.35,.3); dk=FS.pmat("e11_dark","#33363D",.4,.2); SK.block(name+"_b",(.30,.95,.09),(0,0,.045),dk,g,.03); t=SK.empty(name+"_t",(0,.42,.14),g); SK.block(name+"_u",(.27,.95,.20),(0,-.45,.06),r,t,.06); g["top"]=1
    return g,lambda u:setattr(t,"rotation_euler",(rad(-16*(1-u)),0,0))
def rocket_burst(name,col,at_,t0,R=1.6,n=15,life=1.15,face_=(0,1,0),e=1.4):
    """firework: glowing beads fly out from one point, fall a little and shrink; seen from any side"""
    m=own("fw_"+col[1:],col,e,col); g=SK.empty(name,at_); O=[]; r=random.Random(name)
    for k,(rr,s_) in enumerate(((1.,.085),(.72,.065),(.44,.05))):
        q=SK.empty(f"{name}_r{k}",(0,0,0),g); vs=[]
        for i in range(n):
            a=2*math.pi*(i+.5*k)/n; f_=V(*face_).normalized(); u=V(0,0,1); v=u.cross(f_).normalized(); d=(u*math.sin(a)+v*math.cos(a)+f_*r.uniform(-.35,.35)); vs.append((d*rr*R,s_*R*1.05))
        o=PL.balls(f"{name}_b{k}",[(tuple(p),z) for p,z in vs],m,q); o.visible_shadow=False; O.append(q)
    def go(t):
        u=(t-t0)/life; on=0<=u<1; k=1-(1-min(1,max(0,u)))**3
        for q in O:
            q.scale=(max(.02,k),)*3; q.location=(0,0,-.55*R*u*u if on else 0)
            for c in q.children: c.hide_render=not on
    go(t0-1); return go
FW=("#FF3B5C","#FFD23C","#3CC8FF","#9BFF5A","#FF7AF0")
def night_window(x0,x1,z0,z1,y,s,t0=0.,seed=2,every=.34,depth=1.2):
    """wooden window towards the night in the back wall, fireworks behind it (front = -y)"""
    g=SK.empty("nwin",(0,0,0)); wd=FS.pmat("e11_frame","#4A2414",.5,.15); w,h=x1-x0,z1-z0; cx,cz=(x0+x1)/2,(z0+z1)/2; SK.block("nw_sky",(w,.05,h),(cx,y+depth,cz),own("nw_night","#0B1440",.55,"#0B1440"),g,0)
    [SK.block("nw_side",a,b,own("nw_night","#0B1440",.55,"#0B1440"),g,0) for a,b in (((.05,depth,h),(x0,y+depth/2,cz)),((.05,depth,h),(x1,y+depth/2,cz)),((w,depth,.05),(cx,y+depth/2,z0)),((w,depth,.05),(cx,y+depth/2,z1)))]
    for a,b in (((w+.36,.24,.2),(cx,y-.08,z0-.04)),((w+.36,.24,.2),(cx,y-.08,z1+.04)),((.2,.24,h),(x0-.06,y-.08,cz)),((.2,.24,h),(x1+.06,y-.08,cz)),((.10,.10,h),(cx,y-.05,cz)),((w,.10,.10),(cx,y-.05,cz))): SK.block("nw_fr",a,b,wd,g,.03)
    r=random.Random(seed)
    for i in range(6): s.hooks.append(rocket_burst(f"nfw{i}",FW[i%5],(x0+w*(.25+.5*((i*.618)%1)),y+depth-.35,z0+h*(.3+.4*((i*.37+.2)%1))),t0+i*every-.25,min(w,h)*.50,12))
    return g
def hide(*names):
    for n in names:
        for o in bpy.data.objects:
            if o.name.startswith(n) and o.type!="LIGHT": o.hide_render=o.hide_viewport=True
def signal(s,x=SX,hz=9.2):
    """four sided traffic light on a mast arm over the lane, set("red"|"green")"""
    g=SK.empty("signal",(x,0,0)); dk=FS.pmat("e11_mast","#3A3F45",.5,.1,metallic=.2); yl=FS.pmat("e11_sig","#E9A81C",.5,.1); y0=-20.6; E.cyl("sig_p",.17,11.4,(0,y0,5.6),dk,g,seg=20); E.cyl("sig_a",.12,9.5,(0,y0-4.6,10.9),dk,g,rot=(rad(90),0,0),seg=16); h=SK.empty("sig_h",(0,RY,hz),g); SK.block("sig_b",(1.25,1.25,3.3),(0,0,0),yl,h,.12); SK.block("sig_t",(.12,.12,.5),(0,0,1.8),dk,h,.02); L_={}
    for n,c,z in (("red","#FF2A1E",1.02),("yellow","#FFC21E",0),("green","#22E86A",-1.02)):
        on=own("sig_"+n,c,1.1,c); off=FS.pmat("sig_off_"+n,{"red":"#4A1010","yellow":"#4A3A10","green":"#0E3F20"}[n],.4,.3); L_[n]=[]
        for i,(dx,dy) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
            for m,b in ((on,1),(off,0)): o=E.cyl(f"sig_{n}{i}{b}",.42,.07,(dx*.645,dy*.645,z),m,h,rot=(0,rad(90),0) if dx else (rad(90),0,0),seg=28); L_[n].append((o,b))
            K_=PA.tube(f"sig_v{n}{i}",[(dx*.66+(0 if dx else .47*math.cos(a)),dy*.66+(0 if dy else .47*math.cos(a)),z+.47*math.sin(a)) for a in [math.pi*k/12 for k in range(13)]],[.05]*13,dk,h,13,8); K_.scale=(1,1,1)
    def setc(c): [setattr(o,"hide_render",(n==c)!=bool(b)) for n,Q in L_.items() for o,b in Q]
    setc("red"); g["x"]=x; [SK.block("zebra",(4.2,.75,.02),(x-1.5,RY+4.6-1.5*i,-.425),FS.pmat("e11_zebra","#E8E4D6",.7,0),None,0) for i in range(8)]; return g,setc
def red_car(s,x,y=RY,rot=0,driver=True):
    C=s.S["red"]; P7.place(C,x,y,rot); P7.head(C,1.); P7.brake(C,.4); A.upd(); C["glass"]["ws"].hide_render=True; P7.window(C,1,"passenger"); P7.window(C,1,"driver"); d=None
    if driver:
        d=CK.make("customer1",hat=None) if 0 else CK.make("customer1"); A.place(d,P7.seat(C)); [hand(d,q,P7.at(C,-.72,-1.12+x_*.42,2.35),(-1,0,.2),(0,0,1)) for q,x_ in (("R",1),("L",-1))]; A.upd(); P7.ride(C,d); s.pose(d,0); s.face(d,-9,"smile")
    return C,d
def run(f,t,p0,p1,T,arms=True,per=.34):
    """one moment of a run from p0 to p1"""
    u=t/T; a=math.sin(2*math.pi*t/per); f.root.location=V(*p0).lerp(V(*p1),u)+V(0,0,.16*abs(math.cos(2*math.pi*t/per))); f.torso.rotation_euler.x=rad(14); f.legs["L"].rotation_euler.x=rad(-44*a); f.legs["R"].rotation_euler.x=rad(44*a)
def sky_fire(s,x0,x1,y,z,n=5,t0=-.3,every=.32,R=4.5,seed=1,face_=(0,-1,0)):
    r=random.Random(seed)
    for i in range(n): s.hooks.append(rocket_burst(f"sf{seed}_{i}",FW[i%5],(mix(x0,x1,(i*.618+.15)%1),y,z+r.uniform(-1,1)*R*.5),t0+i*every,R*r.uniform(.8,1.1),16,1.3,face_,1.6))


# ---------------------------------------------------------------- made for Episode 12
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
def pot(name="pot"):
    g=SK.empty(name,(0,0,0)); st=FS.pmat("s12_steel","#B5B8BD",.28,.2,metallic=.7); K.lathe(name+"_b",[(0,0),(.70,0),(.74,.05),(.74,1.12),(.80,1.15),(.80,1.20),(.68,1.20),(.66,.96),(0,.96)],st,g); SK.block(name+"_l",(1.0,1.0,.02),(0,0,.98),own("s12_soup","#E8A23C",.12,"#D98E2B"),g,.0) if 0 else E.cyl(name+"_l",.655,.04,(0,0,.99),FS.pmat("s12_soupm","#D9902F",.25,.4),g,seg=36)
    [SK.block(name+"_h",(.14,.44,.12),(x,0,.86),FS.pmat("e11_dark","#33363D",.4,.2),g,.04) for x in (-.82,.82)]; return g
def puffs(s,at_,n=10,t0=0,size=.55,rise=1.9,spread=.5,name="st12"):
    """steam: soft clouds that rise and fade; at_(t) gives the source"""
    O=[K.get("steam",id=f"{name}{i}",loc=(0,0,-90),w=size*2.2,h=size*2.6,a=.8) for i in range(n)]; r=random.Random(name); Q=[(r.uniform(-1,1),r.uniform(-1,1),r.random()) for _ in O]
    def go(t):
        for i,(o,(a,b,p)) in enumerate(zip(O,Q)):
            u=((t-t0)/1.3+i/n)%1; on=t>=t0 and t-t0>u*1.3-1.3*(1-0); q=at_(t); o.location=q+V(a*spread*(1+u),b*spread*.5,rise*u-.1); k=.35+.9*u; o.scale=(k,k,k*(1-.5*u)); 
            for c in [o,*o.children_recursive]: c.hide_render=not on or u>.93 or u<.03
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
    SK.block("hat_back",(1.6,3.9,1.75),(3.35,0,3.05),g,C["body"],.22); SK.block("hat_bw",(.06,2.9,1.0),(4.17,0,3.35),FS.pmat("e11_dark","#33363D",.4,.2),C["body"],.05); SK.block("hat_sun",(1.25,1.7,.05),(.25,-.55,4.70),FS.pmat("e11_dark","#33363D",.4,.2),C["body"],.03)
    [setattr(o,"hide_render",True) for o in C["obj"].children_recursive if "_plate" in o.name]; P7.head(C,1.); P7.brake(C,.4); d=None; A.upd()
    if driver:
        d=CK.make("customer2"); q=P7.seat(C); v=P7.at(C,0,.42)-V(*C["obj"].location); q["pos"]=(q["pos"][0]+v.x,q["pos"][1]+v.y,*q["pos"][2:]); A.place(d,q); A.upd(); P7.ride(C,d); nolegs(d); s.pose(d,0)
    return C,d
def cards(at_,n=26,rot=0,pic_="bio",name="cd"):
    g=SK.empty(name,at_); g.rotation_euler.z=rad(rot); w=FS.pmat("s12_card","#FBFAF4",.8,0); r=random.Random(1)
    for i in range(n): SK.block(name+"_c",(1.15,.82,.035),(r.uniform(-.03,.03),r.uniform(-.03,.03),.02+i*.042),w,g,.005).rotation_euler.z=rad(r.uniform(-4,4))
    z=.02+n*.042+.02; SK._mesh(name+"_t",[(-.57,-.40,z),(.57,-.40,z),(.57,.40,z),(-.57,.40,z)],[(0,1,2,3)],K.pic(SCR%pic_,.85,.6),g,None,[(0,0),(1,0),(1,1),(0,1)])
    q=SK.empty(name+"_f",(0,-.62,0),g); q.rotation_euler.x=rad(-14); SK._mesh(name+"_fr",[(-.62,0,0),(.62,0,0),(.62,0,.88),(-.62,0,.88)],[(0,1,2,3)],K.pic(SCR%pic_,.85,.6),q,None,[(0,0),(1,0),(1,1),(0,1)]); return g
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
def thermometer(name="thermo"):
    g=SK.empty(name,(0,0,0)); SK.block(name+"_b",(2.0,.22,4.9),(0,0,0),FS.pmat("s12_board","#F4F1E6",.6,.1),g,.12); SK.block(name+"_r",(2.2,.16,5.1),(0,.06,0),FS.pmat("s12_navy","#1D3E8A",.5,.2),g,.14); dk=FS.pmat("e11_dark","#33363D",.4,.2); [SK.block(name+"_t",(.34 if i%2 else .55,.03,.05),(-.62,-.12,-1.2+i*.33),dk,g,.005) for i in range(11)]
    gl=FS.pmat("s12_tube","#D9E2EA",.2,.4); SK.block(name+"_g",(.34,.12,3.9),(.0,-.12,.25),gl,g,.15); E.sphere(name+"_o",.42,(0,-.14,-1.85),own("s12_merc","#E8121C",.5,"#D3141C"),g,seg=30); bar=SK.block(name+"_m",(.20,.10,1.0),(0,0,.5),own("s12_merc","#E8121C",.5,"#D3141C"),SK.empty(name+"_mg",(0,-.17,-1.75),g),.04).parent
    im=Image.new("RGBA",(900,420),(0,0,0,0)); d=ImageDraw.Draw(im); d.text((450,210),"11°F",(29,62,138,255),ImageFont.truetype(IX,330),anchor="mm"); im2=Image.new("RGB",(900,420),(244,241,230)); im2.paste(im,(0,0),im); im2.save(SCR%"eleven")
    return g,lambda u:setattr(bar,"scale",(1,1,mix(3.4,.62,u)))
def bucket(f,q="R"):
    b=SK.empty("salt",(0,0,0)); m=FS.pmat("s12_red","#D3141C",.35,.3); K.lathe("salt_b",[(0,0),(.34,0),(.46,.80),(.42,.80),(.32,.05),(0,.05)],m,b); E.sphere("salt_t",.40,(0,0,.70),SN(),b,seg=20).scale=(1,1,.35); return b
def salt(s,src,t0,n=46,dirn=(0,-1,.6),seed=5,rate=.03,sp=6.):
    r=random.Random(seed); m=FS.pmat("s12_salt","#FFFFFF",.5,.2); me=SK.block("grain",(.10,.10,.10),(0,0,-90),m,None,.01); O=[]
    for i in range(n): o=bpy.data.objects.new("grain",me.data); bpy.context.scene.collection.objects.link(o); O.append((o,t0+i*rate,V(*dirn)*sp*r.uniform(.6,1.2)+V(r.uniform(-2,2),r.uniform(-1,1),r.uniform(-.5,1.8)),r.uniform(0,6)))
    pos={}
    def go(t):
        for i,(o,tt,v,a) in enumerate(O):
            u=t-tt; o.hide_render=u<0
            if u>=0: p=src(tt); z=p.z+v.z*u-9*u*u; o.location=(p.x+v.x*u,p.y+v.y*u,z) if z>.1 else o.location; o.rotation_euler=(a+u*9 if z>.1 else a,a,0)
    s.hooks.append(go)
def plow(s,x,y):
    g=SK.empty("plow",(x,y,.05)); yl=FS.pmat("s12_yellow","#F2B40C",.4,.3); dk=FS.pmat("e11_dark","#33363D",.4,.2); st=FS.pmat("s12_steel","#B5B8BD",.28,.2,metallic=.7); gl=FS.pmat("s12_glass","#9CC4DE",.1,.5)
    for a,b,m,v in (((9,4.6,1.0),(2.0,0,2.0),dk,.1),((4.4,4.8,3.6),(-2.0,0,4.3),yl,.3),((6.4,4.8,4.4),(4.0,0,4.8),yl,.25),((.10,4.0,1.5),(-4.22,0,5.1),gl,.04),((2.4,.10,1.4),(-2.2,-2.42,5.1),gl,.04),((2.4,.10,1.4),(-2.2,2.42,5.1),gl,.04),((1.4,4.0,1.4),(-4.6,0,2.9),yl,.25),((.4,3.6,.22),(-2.0,0,6.25),dk,.05)): SK.block("plow_b",a,b,m,g,v)
    [E.cyl("plow_w",1.15,.8,(q,w,1.10),FS.pmat("p7_tyre","#1A1A1D",.72,.08),g,rot=(rad(90),0,0),seg=36,bevel=.12) for q in (-3.0,2.8,5.6) for w in (-2.1,2.1)]; [E.sphere("plow_l",.42,(q,w,6.5),own("s12_amber","#FF9A10",1.4,"#FF9A10"),g,seg=20) for q,w in ((-2,-1.3),(-2,1.3))]; [E.cyl("plow_h",.36,.12,(-5.32,w,2.9),own("s12_lamp","#FFF2CC",1.2,"#FFF2CC"),g,rot=(0,rad(90),0),seg=24) for w in (-1.4,1.4)]
    b=SK.empty("plow_bl",(-6.6,0,0),g); b.rotation_euler.z=rad(-14); K_=[(-.55*math.sin(a),2.6*(i/8)) for i,a in enumerate([math.pi*i/8 for i in range(9)])]; n=len(K_); vs=[(x_+q,w,z) for q in (0,.14) for w in (-3.6,3.6) for x_,z in K_]; F=[]
    for i in range(n-1): F+=[(i,n+i,n+i+1,i+1),(2*n+i,2*n+i+1,3*n+i+1,3*n+i)]
    SK._mesh("plow_blade",vs,F,yl,b); SK.block("plow_edge",(.16,7.2,.22),(0,0,.10),st,b,.03); return g


# ---------------------------------------------------------------- made for Episode 13
def zs(o): return [o,*o.children_recursive]
def gone(*n):      # props of the set that stand in the way
    for o in bpy.data.objects:
        if o.name.startswith(n) and o.type!="LIGHT": [setattr(q,"hide_render",True) or setattr(q,"hide_viewport",q.type=="MESH") for q in zs(o) if q.type!="LIGHT"]
def card(name,w,h,pic_,parent=None,glow=.55,y=0): return SK._mesh(name,[(-w/2,y,0),(w/2,y,0),(w/2,y,h),(-w/2,y,h)],[(0,1,2,3)],K.pic(SCR%pic_,glow,.6),parent,None,[(0,0),(1,0),(1,1),(0,1)])
def env(name="env",pic_="env",s=1.,parent=None):
    """red envelope with a gold stamp, stands upright, front to -y"""
    g=SK.empty(name,(0,0,0),parent); SK.block(name+"_b",(.62,.035,1.0),(0,0,.5),FS.pmat("s13_red","#C80F19",.55,.15),g,.012); card(name+"_f",.62,1.0,pic_,g,y=-.0195); k=card(name+"_k",.62,1.0,pic_,g); k.rotation_euler.z=math.pi; k.location.y=.0195; g.scale=(s,)*3; return g
def fan(name,n=12,s=.7,w=.95,parent=None,tilt=34):
    g=SK.empty(name,(0,0,0),parent)
    for i in range(n): u=i/(n-1)-.5; e=env(f"{name}{i}","env",s,g); e.location=(u*w,.030*i*s-.17*s,0); e.rotation_euler=(0,rad(u*tilt),0)
    return g
def ice(name="ice",s=1.):
    """the frozen brick: clear ice with twelve red envelopes in it, frost on the edges"""
    g=SK.empty(name,(0,0,0)); m=FS.pmat("s13_ice","#D6EEFF",.12,.5); b=m.node_tree.nodes["Principled BSDF"].inputs; b["Alpha"].default_value=.16; b["Emission Color"].default_value=(.6,.85,1,1); b["Emission Strength"].default_value=.04
    fr=FS.pmat("s13_frost","#F4FAFF",.9,0); W_,D_,H_=1.75,.72,1.12
    o=SK.block(name+"_i",(W_,D_,H_),(0,0,H_/2),m,g,.10); o.visible_shadow=False
    for j,y in enumerate((-.24,-.08,.08,.22)):
        for i in range(3): e=env(f"{name}e{j}{i}","env",.80,g); e.location=((i-1)*.53+(j%2)*.05,y,.13+.02*((i+j)%3)); e.rotation_euler=(0,rad((i-1)*5+(-3,4,-2,3)[j]),0)
    r=random.Random(2)
    for a,b_ in (((-W_/2,H_),(W_/2,H_)),((-W_/2,0),(W_/2,0)),((-W_/2,0),(-W_/2,H_)),((W_/2,0),(W_/2,H_))):
        for k in range(17): u=min(1,max(0,k/16+r.uniform(-.03,.03))); q=r.uniform(.03,.085); E.sphere(name+"_fr",q,(mix(a[0],b_[0],u),-D_/2+r.uniform(-.02,.05),mix(a[1],b_[1],u)),fr,g,seg=10)
    g.scale=(s,)*3; return g
def apron(f,n=12):
    """red apron over his jacket, twelve red envelopes bulge out of the pocket"""
    g=SK.empty("apr",(0,0,0),f.torso); m=FS.pmat("s13_apron","#A3202C",.75,.05); dk=FS.pmat("s13_apron2","#7C1620",.75,.05); A.upd(); y=min((f.torso.matrix_world.inverted()@o.matrix_world@v.co).y for o in f.torso.children_recursive if o.type=="MESH" and o.parent==f.torso for v in list(o.data.vertices)[::9])-.03
    zb=(f.root.matrix_world@V(0,0,1.55)); z=(f.torso.matrix_world.inverted()@zb).z; SK.block("apr_b",(1.10,.07,1.55),(0,y,z+.72),m,g,.05); SK.block("apr_s",(1.34,.06,.75),(0,y+.01,z-.20),m,g,.05); SK.block("apr_p",(.98,.12,.50),(0,y-.09,z+.25),dk,g,.05)
    if n: e=fan("pk",n,.62,.55,g,40); e.location=(0,y-.10,z+.16)
    return g
def frost(n=26,box=(-3.6,3.6,1.2,2.6,0,6),seed=3,rz=.5):
    r=random.Random(seed); m=FS.pmat("s13_frost","#F4FAFF",.9,0)
    for i in range(n): o=E.sphere("frost",1,(r.uniform(*box[:2]),r.uniform(*box[2:4]),r.uniform(*box[4:])),m,None,seg=12); k=r.uniform(.10,.30); o.scale=(k*1.6,k,k*rz)
def rtable(x,y,seed,n=5,skip=()):
    """round table with a red cloth and a turning Lazy Susan"""
    r=random.Random(seed); red=FS.pmat("s13_cloth","#B3141E",.8,.05,mottle=.05); gd=FS.pmat("s13_gold","#E8B63A",.35,.4,metallic=.4); wd=FS.pmat("s13_wood","#7A3E1E",.4,.3); E.cyl("rt_c",1.62,1.0,(x,y,1.34),red,None,seg=36,bevel=.06); E.cyl("rt_g",1.64,.05,(x,y,.90),gd,None,seg=36,bevel=.01); E.cyl("rt_f",.45,.85,(x,y,.42),wd,None,seg=20,bevel=.03)
    z=1.86; g=SK.empty("lazy",(x,y,z)); E.cyl("rt_l",.92,.07,(0,0,.06),wd,g,seg=36,bevel=.02)
    for i,(nm,k) in enumerate((("bowl",.8),("plate",.75),("teapot",.75),("bowl",.7),("plate",.75))): a=i*TAU_/5; p=K.get(nm,parent=g,loc=(.58*math.cos(a),.58*math.sin(a),.10),id=f"lz{x:.0f}{y:.0f}{i}"); p.scale=(k,)*3; nm=="plate" and [E.sphere("fd",.10,(.58*math.cos(a)+r.uniform(-.12,.12),.58*math.sin(a)+r.uniform(-.12,.12),.18),FS.pmat("s13_f"+str(j%3),("#E3A33A","#6FA23A","#D8602E")[j%3],.6,.2),g,seg=10) for j in range(6)]
    G=[]
    for i in range(n):
        if i in skip: continue
        a=TAU_*i/n+seed*.7; px,py=x+2.25*math.cos(a),y+2.25*math.sin(a); E.cyl("rt_s",.42,1.25,(px,py,.62),wd,None,seg=16,bevel=.03); f=CK.extra(seed*10+i); A.place(f,dict(pos=(px,py,1.3),rot=math.degrees(math.atan2(math.cos(a),-math.sin(a)))*0+(math.degrees(a)-90),seated=True,seat=1.3)); f.show("smile" if i%2 else "huge_grin"); G.append(f)
    return g,G
TAU_=2*math.pi
def lanterns(P):
    for i,(x,y,z,k) in enumerate(P):
        m=own("s13_lan","#D8201C",.55,"#FF3A20"); o=E.sphere("lan",1,(x,y,z),m,None,seg=20); o.scale=(.55*k,.55*k,.46*k); gd=FS.pmat("s13_gold","#E8B63A"); [E.cyl("lan_c",.26*k,.10*k,(x,y,z+q*.45*k),gd,None,seg=16,bevel=.01) for q in (1,-1)]; E.cyl("lan_t",.03*k,.55*k,(x,y,z-.75*k),gd,None,seg=8); E.cyl("lan_w",.012,3,(x,y,z+1.9),gd,None,seg=6)
def spin(s,L,v=70): s.hooks.append(lambda t:[setattr(g,"rotation_euler",(0,0,rad(v*t*(1 if i%2 else -1)))) for i,g in enumerate(L)])
def bob(s,G):
    Z=[(f,f.torso.rotation_euler.copy(),f.head.rotation_euler.copy()) for f in G]; s.hooks.append(lambda t:[(setattr(f.torso.rotation_euler,"x",a.x+rad(4*math.sin(t*6+i*1.7))),setattr(f.head.rotation_euler,"z",b.z+rad(12*math.sin(t*3.1+i*2.3)))) for i,(f,a,b) in enumerate(Z)])
def duck(name="duck"):
    g=SK.empty(name,(0,0,0)); st=FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8); d=FS.pmat("s13_duck","#9C4A16",.22,.6); gn=FS.pmat("s13_green","#5F9A3A",.7,.1); o=E.sphere("dk_p",1,(0,0,.05),st,g,seg=32); o.scale=(1.15,.80,.07)
    for a,b in (((.62,.40,.34),(0,0,.36)),((.24,.20,.20),(.62,0,.62)),((.20,.17,.17),(.80,0,.86))): o=E.sphere("dk_b",1,b,d,g,seg=24); o.scale=a
    o=E.sphere("dk_bk",1,(1.02,0,.86),FS.pmat("s13_beak","#E0A03A",.5,.2),g,seg=14); o.scale=(.14,.09,.05); [setattr(E.sphere("dk_l",1,(-.28,y*.36,.30),d,g,seg=18),"scale",(.30,.13,.15)) for y in (1,-1)]; [setattr(E.sphere("dk_g",1,(.92*math.cos(a),.62*math.sin(a),.13),gn,g,seg=10),"scale",(.16,.12,.07)) for a in [TAU_*i/11 for i in range(11)]]; return g
def ladle(name="ladle"):
    g=SK.empty(name,(0,0,0)); w=FS.pmat("s13_wood2","#B9783F",.55,.15); E.cyl(name+"_s",.055,1.7,(0,0,.65),w,g,seg=14,bevel=.02); o=E.sphere(name+"_b",1,(0,0,1.62),w,g,seg=22); o.scale=(.27,.27,.17); o=E.sphere(name+"_d",1,(0,0,1.74),FS.pmat("s13_wood3","#7E4B22",.6,.1),g,seg=18); o.scale=(.20,.20,.07); return g


# ---------------------------------------------------------------- made for Episode 10
def shine(m,c,k): b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value=(*hexc(c),1); b.inputs["Emission Strength"].default_value=k; return m
def desktimer(loc,rot=0,w=1.02):
    """red digital countdown 04:58; the digits flash"""
    from PIL import Image,ImageDraw
    P=[]
    for nm,c in (("on",(255,46,40)),("dim",(120,14,14))):
        im=Image.new("RGB",(1000,440),(18,6,8)); d=ImageDraw.Draw(im); seg={"0":"abcdef","4":"bcfg","5":"acdfg","8":"abcdefg"}
        def dig(x,ch):
            q=dict(a=(20,0,150,34),g=(20,143,150,177),d=(20,286,150,320),f=(0,20,34,150),b=(136,20,170,150),e=(0,170,34,300),c=(136,170,170,300))
            for k in "abcdefg": d.rounded_rectangle([q[k][0]+x,q[k][1]+60,q[k][2]+x,q[k][3]+60],14,fill=c if k in seg[ch] else (38,10,12))
        for x,ch in ((60,"0"),(270,"4"),(560,"5"),(770,"8")): dig(x,ch)
        for y in (150,270): d.ellipse((474,y,516,y+42),fill=c)
        p=f"/tmp/e10/scr/tm_{nm}.png"; im.save(p); P.append(p)
    g=SK.empty("dtimer",loc); g.rotation_euler=(0,0,rad(rot)); q=SK.empty("dtimer_t",(0,0,0),g); q.rotation_euler=(rad(-16),0,0); h=w*.44
    SK.block("dtimer_box",(w+.12,.30,h+.13),(0,.15,h/2+.07),FS.pmat("e10_tmbox","#1B1C21",.4,.2),q,.05); fs=[]
    for i,p in enumerate(P):
        o=SK._mesh(f"dtimer_f{i}",[(-w/2,-.012,.07),(w/2,-.012,.07),(w/2,-.012,.07+h),(-w/2,-.012,.07+h)],[(0,1,2,3)],K.pic(p,1.0,.3),q,None,[(0,0),(1,0),(1,1),(0,1)]); fs.append(o)
    def flash(t): on=(t%.5)<.30; fs[0].hide_render=not on; fs[1].hide_render=on
    return g,flash
def cans(f):
    """big headphones: root follows the head; mode 'ears' or 'neck'"""
    g=SK.empty("cans",(0,0,0)); dk=FS.pmat("e10_cans","#23262D",.35,.35); ac=FS.pmat("e10_cansa","#E9EAEE",.35,.3); r=f.hw/2+.10; H=f.CH+f.hh*.40; top=f.hh*.40+.62
    K.bar("cans_arc",[(r*math.cos(rad(a)),0,(top if a not in (0,180) else 0)*math.sin(rad(a))) for a in range(0,181,12)],.075,dk,g,12,48)
    for sx in (-1,1): E.cyl(f"cans_c{sx}",.36,.20,(sx*(r+.03),0,0),dk,g,rot=(0,rad(90),0),seg=32,bevel=.06); E.cyl(f"cans_d{sx}",.25,.05,(sx*(r+.14),0,0),ac,g,rot=(0,rad(90),0),seg=28,bevel=.02)
    def put(mode,u=1.):
        """u: 0 = neck, 1 = ears (in the head's space)"""
        A.upd(); u=dict(neck=0.,ears=1.).get(mode,u); m=f.head.matrix_world@Matrix.Translation((0,mix(-.30,0,u),mix(f.CH+.02,H,u)))@Matrix.Rotation(rad(mix(-66,0,u)),4,"X")
        g.matrix_world=m
    g["r"]=r; return g,put
def bottle(name="bottle"):
    g=SK.empty(name,(0,0,0)); g["prop"]="bottle"; m=FS.pmat("e10_bot","#8FD0F2",.12,.3); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.55
    K.lathe(f"{name}_b",[(0,0),(.17,0),(.19,.03),(.19,.62),(.16,.72),(.075,.84),(.07,.92),(0,.92)],m,g); K.lathe(f"{name}_c",[(0,.90),(.095,.90),(.095,1.02),(0,1.02)],FS.pmat("e10_cap","#2C6FD6",.4,.2),g); K.lathe(f"{name}_l",[(.195,.26),(.197,.27),(.197,.50),(.195,.51)],FS.pmat("e10_lab","#F4F7FB",.5,.1),g)
    K.grip(g,(0,0,.38),(0,0,1),(1,0,0),"rod",.19); K.grip(g,(0,0,.38),(0,0,1),(-1,0,0),"rod",.19); K.grip(g,(0,0,.38),(0,0,1),(0,1,0),"rod",.19); return g
def sponge():
    g=SK.empty("sponge",(0,0,0)); y=shine(FS.pmat("e10_sponge","#FFD21F",.85,0),"#FFC400",.18); SK.block("sponge_y",(.74,.44,.26),(0,0,.20),y,g,.06); SK.block("sponge_g",(.74,.44,.08),(0,0,.04),FS.pmat("e10_spg","#2F8F4E",.9,0),g,.03)
    dk=FS.pmat("e10_sph","#C99A10",.9,0); K.boxes("sponge_h",[(x,-.222,z,.05,.012,.05) for x,z in ((-.24,.24),(-.05,.17),(.16,.26),(.28,.15),(-.13,.29))]+[(x,y_,.331,.06,.06,.012) for x,y_ in ((-.2,.1),(.1,-.08),(.25,.1),(-.05,.02))],dk,g,.004); return g
def drops(n,name,r=.10,col="#7CC8F2"):
    m=shine(FS.pmat("e10_drop",col,.08,.6),"#5DB8F0",.25); O=[]
    for i in range(n):
        o=K.lathe(f"{name}{i}",[(0,-1),(.55,-.83),(.92,-.38),(1,0),(.86,.5),(.5,1.05),(.2,1.6),(0,2.0)],m,SK.empty(f"{name}{i}_g",(0,0,-50))); o.scale=(r,r,r); O.append(o.parent)
    return O
def burst(f,O,t0,seed=3,rate=.055,life=.75,sp=3.2):
    """cartoon tears shoot out of both eyes in arcs, again and again"""
    Q=random.Random(seed); K_=[(Q.uniform(.55,1.25),Q.uniform(.6,1.25),Q.uniform(.7,1.35)) for _ in O]; L=len(O)*rate
    def go(t):
        A.upd(); M=f.head.matrix_world
        for i,o in enumerate(O):
            k=t-t0-i*rate; k=k%max(L,life+.05) if k>=0 else -1; s=1 if i%2 else -1; a,b,c=K_[i]
            if not 0<=k<=life: o.location=(0,0,-50); continue
            p=M@V(s*.30,-f.hd/2-.05,f.CH+f.hh*.42); d=(M.to_3x3()@V(s*a,-.55*b,0))*sp*.62; o.location=p+d*k+V(0,0,sp*.75*c*k-5.2*k*k); v=d+V(0,0,sp*.75*c-10.4*k); o.rotation_euler=(-v).to_track_quat("Z","Y").to_euler()
    return go
def stream(f):
    """two thick tear tracks down the cheeks"""
    m=shine(FS.pmat("e10_drop","#7CC8F2",.08,.6),"#5DB8F0",.25)
    for x in (-.30,.30):
        for z,rx,rz in ((.30,.075,.13),(.13,.095,.15)): bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); o=bpy.context.object; o.scale=(rx,.035,rz); o.parent=f.head; o.location=(x*1.05,-f.hd/2-.01,f.CH+f.hh*z); bpy.ops.object.shade_smooth(); o.data.materials.append(m)
def phone(d,side="R"): p=K.get("phone",picture=SCR%"feed"); A.hold(d,p,side,at="chest"); return p
HX,HY,HZ=1.10,-.05,.55
def hips(s,f,lean,tilt,yaw=0,z=0):      # C-hands on the hips, also while he leans
    A.zero(f); A.pose(f,"hands_on_hips"); f.torso.rotation_euler.x=rad(lean); f.head.rotation_euler=RD(-lean*.55+z,tilt,yaw); A.upd(); M=f.torso.matrix_world; R3=M.to_3x3()
    for q,k in (("L",-1),("R",1)): f.reach(q,M@V(HX*k,HY,HZ),R3@V(k,.25,.05)); f.orient_hand(q,R3@V(-k*.75,-.35,-.6),R3@V(k*.6,-.2,.6))
    A.upd()
def typing(s,d,L,T,lean=16,amp=1.):
    A.zero(d); d.torso.rotation_euler.x=rad(lean); A.upd(); A.pose(d,"type",prop=L,table=TZ); base=A.snap(d); k=0; t=0.
    while t<T: A.load(d,base); q="RL"[k%2]; d.arms[q].rotation_euler.x-=rad(20*amp); d.torso.rotation_euler.x+=rad(3 if k%2 else 7); d.head.rotation_euler.z+=rad(6 if k%2 else -6); s.pose(d,s.t0+t); t+=1/12; k+=1


# ---------------------------------------------------------------- made for Episode 14
def red(f):
    """faces whose name starts with red_ get bright red eyes, with redder_ the white around them is bloodshot too; everything else is painted as before"""
    show = f.show
    def go(ex="smile", *a, **k):
        r = ex.startswith(("red_", "redder_")); more = ex.startswith("redder_"); o = show(ex.split("_", 1)[1] if r else ex, *a, **k); o = o or f.faces[("shown", False)][0]
        if r:
            n = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"); p = bpy.path.abspath(n.image.filepath); q = p[:-4] + ("_red3.png" if more else "_red2.png")
            if not os.path.exists(q):
                im = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32).copy(); H, W = im.shape[:2]; k_ = W / 132; F = CF.REG.get(f.cid) or CF.TB.FACE[f.cid]; Y, X = np.mgrid[:H, :W]; u, v = X / k_ - 66, 118 - Y / k_
                for e in (-1, 1):
                    d = np.sqrt(((u - e * F["ex"]) / (F["rx"] * 1.45)) ** 2 + ((v - F["ey"]) / (F["ry"] * 1.32)) ** 2); lum = im[..., :3].mean(-1); m = np.clip((1 - d) * 8, 0, 1) * np.clip((120 - lum) / 50, 0, 1) * (im[..., 3] > 40)
                    im[..., :3] = im[..., :3] * (1 - m[..., None]) + np.array([238., 14, 22]) * m[..., None]
                    if more: m = np.clip((1.12 - d) * 8, 0, 1) * np.clip((im[..., 1] - 205) / 25, 0, 1) * (im[..., 3] > 40); im[..., :3] = im[..., :3] * (1 - m[..., None]) + np.array([255., 128, 118]) * m[..., None]
                z = f"{q}.{os.getpid()}.png"; Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(z); os.replace(z, q)
            n.image = bpy.data.images.load(q, check_existing=False)
        return o
    f.show = go; return f


# ---------------------------------------------------------------- made for The Voice Note (Episode 14 of the user's numbering) and Four Monsters
SKINC = "#F2B48A"
WHITE = lambda: own("vn_white", "#FFFFFF", .8, "#FFFFFF")
def sn(x): return (math.floor(x * 30) + .5) / 30      # a jump falls between two pictures, never inside one (doubled picture)
def qt(t): return round(t * 30) / 30
def txt(t, h, mat, parent, at=(0, 0, 0), depth=.02):
    """flat letters as a mesh, middle at `at`, readable from -y"""
    c = bpy.data.curves.new("txt", "FONT"); c.body = t; c.font = bpy.data.fonts.load(IX, check_existing=True); c.size = h; c.extrude = depth; c.align_x, c.align_y = "CENTER", "CENTER"; c.resolution_u = 4; o = bpy.data.objects.new("txt", c); bpy.context.scene.collection.objects.link(o); A.upd(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    q = bpy.data.objects.new("txtm", me); bpy.context.scene.collection.objects.link(q); me.materials.clear(); me.materials.append(mat); q.parent = parent; q.location = at; q.rotation_euler = RD(90, 0, 0); return q
class Phone:
    """a phone with several pictures. p(u, v, d) = world point over the screen: u 0..1 from the left, v 0..1 from the top, d in front of it"""
    def __init__(s, pics, at=(0, 0, 0), k=1., rot=(0, 0, 0), id="ph", case="#2B3140"):
        s.g = K.get("phone", id=id, picture=SCR % pics[0], case=case); s.g.location = at; s.g.scale = (k,) * 3; s.g.rotation_euler = RD(*rot); s.k = k; s.O = {pics[0]: [o for o in s.g.children_recursive if o.name.startswith(id + "_screen")]}; w, z0, h = .41, .055, .85
        for i, n in enumerate(pics[1:]): s.O[n] = [SK._mesh(f"{id}_p{i}", [(-w / 2, -.0415, z0), (w / 2, -.0415, z0), (w / 2, -.0415, z0 + h), (-w / 2, -.0415, z0 + h)], [(0, 1, 2, 3)], K.pic(SCR % n, .85, .3), s.g, None, [(0, 0), (1, 0), (1, 1), (0, 1)])]
        s.set(pics[0])
    def set(s, n): [setattr(o, "hide_render", k != n) for k, L_ in s.O.items() for o in L_]
    def l(s, u, v, d=0): return V((u - .5) * .41, -.042 - d, .905 - v * .85)
    def p(s, u, v, d=0): A.upd(); return s.g.matrix_world @ s.l(u, v, d)
def thumb(name="thumb", k=1., sweat=3, cuff=("vn_cuffw", "#F3EFE4"), sleeve=("vn_blue_s", "#1E56C8")):
    """Leo's thumb seen huge: tip at the zero point, runs down (-z), its pad looks to +y (towards the screen)"""
    g = SK.empty(name, (0, 0, 0)); m = FS.pmat("vn_skin", SKINC, .42, .15, sss=.1); SK.block(name + "_t", (.46, .40, .95), (0, 0, -.40), m, g, .19, 6); SK.block(name + "_h", (.62, .52, 1.3), (.04, -.02, -1.32), m, g, .20, 5); SK.block(name + "_n", (.27, .05, .30), (0, -.20, -.20), FS.pmat("vn_nail", "#FBD3B8", .25, .4), g, .024, 4); SK.block(name + "_c", (.92, .78, .40), (.05, -.02, -2.05), FS.pmat(*cuff, .6, .1), g, .10); SK.block(name + "_s", (1.02, .88, 2.2), (.06, -.02, -3.25), FS.pmat(*sleeve, .6, .1), g, .16)
    w = own("s16_sweat", "#7CC8F2", .25, "#9ED8F8"); r = random.Random(3)
    for i in range(sweat): o = E.sphere(name + "_d", .05, ((-.12, .15, -.02, .2)[i % 4], -.215 - .04 * (i % 2 == 0) * 0, (-.52, -.66, -.86, -1.1)[i % 4]), w, g, seg=14); o.scale = (.9, .5, 1.35)
    g.scale = (k,) * 3; return g
def drops_(f, n=3, seed=1):
    m = own("s16_sweat", "#7CC8F2", .25, "#9ED8F8"); r = random.Random(seed); O = []
    for i in range(n): x = (-1, 1)[i % 2] * r.uniform(.34, .50); o = E.sphere("sweat", .055, (x, -.63, .7), m, f.head, seg=12); o.scale = (.8, .5, 1.3); O.append((o, x, r.uniform(0, 1)))
    return lambda t: [setattr(o, "location", V(x, -.625, .74 - .55 * ((t * .8 + p) % 1))) for o, x, p in O]
def walk(f, t, per=.5, a=20): q = math.sin(2 * math.pi * t / per); f.legs["L"].rotation_euler.x = rad(a * q); f.legs["R"].rotation_euler.x = rad(-a * q); f.root.location.z += .05 * abs(q); return q
def inhand(s, f, P, q="R", off=(-.30, -.16, -.55), rot=(0, 0, 0)):
    """the phone goes with the hand"""
    s.hooks.append(lambda t: (A.upd(), setattr(P.g, "location", f.props["hand" + q].matrix_world.translation + V(*off)), setattr(P.g, "rotation_euler", RD(*rot))))
def holdup(s, f, P, at, sway=.03, w=.40):
    """he holds the big phone in front of him with both hands, screen to us"""
    P.g.location = at; k = P.k
    return lambda t: [hand(f, q, V(at[0] + x * (.25 * k + .30), at[1] + .10, at[2] + w * k + sway * math.sin(t * 5)), (-x, -.1, .25), (0, -.3, 1)) for q, x in (("R", 1), ("L", -1))]
KID = [dict(hair="messy", hair_color="ginger", skin="fair", freckles=True, outfit="hoodie", color="#2F7A74", accent="#F2C94C"), dict(hair="puffs", hair_color="black", skin="brown", lashes=True, outfit="hoodie", color="#E8B43A", accent="#F6F1E4", body="slim"), dict(hair="short", hair_color="black", skin="tan", glasses="square", outfit="tshirt", color="#F0EDE6", accent="#D9483B", pattern="stripes"),
       dict(hair="ponytail_fringe", hair_color="red", skin="porcelain", lashes=True, outfit="hoodie", color="#5E4B9A", accent="#F2C94C", body="slim"), dict(hair="hightop", hair_color="black", skin="dark", outfit="jersey", color="#E2712B", accent="#F6F1E4", text="7"), dict(hair="bob", hair_color="chestnut", skin="light", lashes=True, glasses="round", outfit="sweater", color="#C9466B", accent="#F3D9A8", under="#F6F1EA", body="slim"),
       dict(hair="buzz", hair_color="brown", skin="brown", outfit="hoodie", color="#2F6B4B", accent="#F6F1E4"), dict(hair="afro", hair_color="black", skin="dark", outfit="tshirt", color="#5FA7B8", accent="#F6F1E4"), dict(hair="long", hair_color="blond", skin="light", lashes=True, outfit="sweater", color="#8E6FC0", accent="#F6F1E4", under="#F6F1EA", body="slim"), dict(hair="tousled", hair_color="brown", skin="tan", hat="beanie", hat_color="#C9772B", outfit="jacket", color="#3E5F96", under="#F2E6C8", accent="#D8D2C4")]
def kid(i, pos, rot, mood="huge_grin", seated=False, seat_=1.3): f = CK.custom(dict(KID[i % 10], age="teen", height=(1., .95, 1.03, .97)[i % 4]), f"KID{i}", True); A.place(f, dict(pos=pos, rot=rot, seated=seated, seat=seat_)); f.show(mood); return f
def swayers(s, G, a=1., v=6.):
    Z = [(f, f.torso.rotation_euler.copy(), f.head.rotation_euler.copy()) for f in G]; s.hooks.append(lambda t: [(setattr(f.torso.rotation_euler, "x", p.x + rad(4 * a * math.sin(t * v + i * 1.7))), setattr(f.head.rotation_euler, "z", q.z + rad(9 * a * math.sin(t * v * .5 + i * 2.3)))) for i, (f, p, q) in enumerate(Z)])
def arc(name, R_, w=.05, span=70, col="#2FA8FF"):
    """one Wi-Fi wave: part of a ring that opens towards +x"""
    m = own("s15_wifi", col, 1.3, col); g = SK.empty(name, (0, 0, 0)); PA.tube(name + "_t", [(R_ * math.cos(rad(a)), 0, R_ * math.sin(rad(a))) for a in np.linspace(-span, span, 25)], [w] * 25, m, g, 60, 10); return g


# ---------------------------------------------------------------- made for The Unpaid Translator (Episode 15 of the user's numbering)
def rays(s, src, n=3, col="#FF4A3D", R1=1.0, on=lambda t: True, name="ry", w=.05):
    """angry sound waves to both sides"""
    m = own("ut_" + name, col, 1.2, col); O = [(SK.empty(f"{name}{i}{q}", (0, 0, -60)), i, q) for i in range(n) for q in (0, 180)]
    for g, i, q in O: PA.tube(g.name + "_t", [(math.cos(rad(a)), 0, math.sin(rad(a))) for a in np.linspace(-38, 38, 15)], [w] * 15, m, g, 40, 8)
    def go(t):
        for g, i, q in O: u = (t / .42 + i / n) % 1; k = mix(.55, R1, u); g.location = src(t) if on(t) else V(0, 0, -60); g.scale = (k * (1 - .0 * u),) * 3; g.rotation_euler = RD(0, q, 0); [setattr(c, "hide_render", u > .92) for c in g.children]
    s.hooks.append(go)
def rattle(o, at, rot=0, a=.03, on=lambda t: True):
    """a thing that jumps on the table while it rings or shouts (nearest picture, see studio/scenes/README.md)"""
    def go(t): t = qt(t); q = on(t); o.location = V(*at) + (V(a * math.sin(t * 47), 0, a * 1.6 * abs(math.sin(t * 31))) if q else V(0, 0, 0)); o.rotation_euler = RD(0, 60 * a * math.sin(t * 41) if q else 0, rot)
    return go
def ear(f, q, p, fwd, up, kind="mitt"):
    """a hand up at the head or higher: the elbow points outwards, not across the chest"""
    x = 1 if q == "R" else -1; hand(f, q, p, None, up, kind); f.reach(q, p, (x, -.35, -.55)); f.orient_hand(q, fwd, up)
