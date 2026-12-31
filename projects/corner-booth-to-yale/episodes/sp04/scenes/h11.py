from lib import *
import plan
from set_kit import hexc
PA=P7.PA
W=json.load(open(HERE+"/words11.json")) if os.path.exists(HERE+"/words11.json") else {}
TZ=1.84; CT=2.16      # table top of the booth, counter top
VS=["AH","EH","OH","EH","AH","EE"]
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
        if t0<=t<t1: k=(t-t0)/step; i=int(k)%98; u=(1-math.cos(math.pi*(k-int(k))))/2; a=[x+(y-x)*u for x,y in zip(K_[i],K_[i+1])]; f.root.location=f.root.location+V(a[0],a[1],0)      # glides, never jumps: a jump inside one picture doubles the face
    s.hooks.append(go)
# ---------------------------------------------------------------- props
def own(n,c,e,base): return P7.own_glow(n,c,e,base)
def bag(name,loc,rot=0,s=1.,white=True,order="14"):
    g=K.get("takeout_bag",id=name,order=order,loc=loc,rot=rot,stamp="THANK YOU",col="#EFEDE6" if white else "#A97842"); g.scale=(s,s,s); sl=next(o for o in g.children if "_slip" in o.name); sl.location=(.10,-.24,.60); sl.rotation_euler=(rad(-17),rad(3),0); return g      # slip in front of the crumpled paper: both lines can be read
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
    P=smooth(P); return PA.tube(name,P,[r]*len(P),mat,parent,seg,len(P)*2)
def brick(cord=True,name="brick"):
    """white laptop charger: brick, two prongs, short coiled cable"""
    g=SK.empty(name,(0,0,0)); g["prop"]="brick"; w=FS.pmat("e11_white","#F3F3F0",.35,.25); SK.block(name+"_b",(.62,.34,.62),(0,0,.31),w,g,.09); SK.block(name+"_l",(.20,.012,.20),(0,-.172,.33),FS.pmat("e11_grey","#C9CBCF",.5,.1),g,.05)
    st=FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8); [SK.block(name+"_p",(.05,.20,.12),(x,.26,.36),st,g,.012) for x in (-.12,.12)]
    if cord: tube(name+"_c",[(.30,0,.10),(.46,0,.04),(.55,.05,.18),(.47,.02,.34),(.40,-.05,.18),(.50,-.10,.02),(.66,-.05,.10),(.80,0,.02)],.032,w,g)
    K.grip(g,(-.31,0,.31),(0,0,1),(1,0,0),"palm"); K.grip(g,(.31,0,.31),(0,0,1),(-1,0,0),"palm"); return g
def cord(name="cord",L_=2.2):
    """loose cable that hangs from the hand: root = the plug end in the hand, swings around it"""
    g=SK.empty(name,(0,0,0)); w=FS.pmat("e11_white","#F3F3F0",.35,.25); dk=FS.pmat("e11_dark","#33363D",.4,.2)
    SK.block(name+"_plug",(.20,.15,.34),(0,0,-.22),dk,g,.05); SK.block(name+"_tip",(.13,.07,.18),(0,0,-.46),FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8),g,.02)
    [setattr(o,"location",o.location+V(0,0,-.35)) for o in g.children]; tube(name+"_c",[(0,0,-.39),(.03,0,-.25),(0,0,-.05),(0,0,.14),(-.12,.03,.36),(-.34,.05,.40),(-.52,.06,.18),(-.60,.07,-.25),(-.48,.08,-.75),(-.44,.08,-1.25),(-.56,.08,-1.75),(-.72,.08,-L_)],.045,w,g); return g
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
    """party glasses: two round golden frames with a pink bridge (stars made Mei look angry)"""
    g=SK.empty("specs",(0,-f.hd/2-.07,f.CH+f.hh*.46),f.head); m=FS.pmat("e11_gold","#FFC42E",.3,.4,metallic=.2); p=FS.pmat("e11_pink","#FF4FA0",.4,.3)
    for x in (-.32,.32):
        P=[]
        for i in range(17): r=.285; a=rad(22.5*i); P.append((x+r*math.cos(a),0,.03+r*1.08*math.sin(a)))
        for a,b in zip(P,P[1:]): c=(V(*a)+V(*b))/2; d=V(*b)-V(*a); o=SK.block("specs_s",(d.length+.05,.06,.065),c,m,g,.02); o.rotation_euler=(0,-math.atan2(d.z,d.x),0)
    for x in (-1,1):      # a small star on each outer corner: party glasses
        for i in range(5): o=SK.block("specs_r",(.075,.07,.17),(x*.56+.075*math.sin(math.radians(72*i)),-.02,.30+.075*math.cos(math.radians(72*i))),p,g,.012,taper=(.15,1)); o.rotation_euler=(0,math.radians(72*i),0)
    SK.block("specs_b",(.22,.06,.06),(0,0,.02),p,g,.02); [SK.block("specs_a",(.05,f.hd*.7,.06),(q*(f.hw/2+.05),f.hd*.35,.0),m,g,.02) for q in (-1,1)]; return g
def stapler(name="stap"):
    g=SK.empty(name,(0,0,0)); r=FS.pmat("e11_red","#D3222A",.35,.3); dk=FS.pmat("e11_dark","#33363D",.4,.2); SK.block(name+"_b",(.30,.95,.09),(0,0,.045),dk,g,.03); t=SK.empty(name+"_t",(0,.42,.14),g); SK.block(name+"_u",(.27,.95,.20),(0,-.45,.06),r,t,.06); g["top"]=1
    return g,lambda u:setattr(t,"rotation_euler",(rad(-16*(1-u)),0,0))
def beads(name,B,m,parent):
    """round beads in one small mesh (162 points each): the older blobs had ten times as many and made the film files huge"""
    import bmesh; b=bmesh.new()
    for p,r in B: bmesh.ops.create_icosphere(b,subdivisions=3,radius=r,matrix=Matrix.Translation(p))
    for f in b.faces: f.smooth=True
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(m); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.parent=parent; return o
def rocket_burst(name,col,at_,t0,R=1.6,n=15,life=1.15,face_=(0,1,0),e=1.4):
    """firework: glowing beads fly out from one point, fall a little and shrink; seen from any side"""
    m=own("fw_"+col[1:],col,e,col); g=SK.empty(name,at_); O=[]; r=random.Random(name)
    for k,(rr,s_) in enumerate(((1.,.085),(.72,.065),(.44,.05))):
        q=SK.empty(f"{name}_r{k}",(0,0,0),g); vs=[]
        for i in range(n):
            a=2*math.pi*(i+.5*k)/n; f_=V(*face_).normalized(); u=V(0,0,1); v=u.cross(f_).normalized(); d=(u*math.sin(a)+v*math.cos(a)+f_*r.uniform(-.35,.35)); vs.append((d*rr*R,s_*R*1.05))
        o=beads(f"{name}_b{k}",[(tuple(p),z) for p,z in vs],m,q); o.visible_shadow=False; O.append(q)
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
# ---------------------------------------------------------------- shots 1 to 9
def seat(s): f=CK.make("leo"); A.place(f,s.S["marks"]["booth4_leo"]); return f
FACE_="disbelief"
OP=dict(a1=0.,a2=24/30,b1=59/30)      # the first three shots are one scene: second of the scene at which each starts
def blank(O):
    """paper bags without their slips and stamps: the laptop is the only text of the opening"""
    [setattr(q,"hide_render",True) or setattr(q,"hide_viewport",q.type=="MESH") for o in O for q in o.children_recursive if any(k in q.name for k in ("_stamp","_st","_txt")) and "_stp" not in q.name]
    rd=FS.pmat("op_red","#C8202A",.6,.1); wh=FS.pmat("op_slip","#FFFFFF",.8,.05); gy=FS.pmat("op_line","#8C8C90",.8,.05)
    for o in O:      # the order slip of the film's bags, with lines instead of words
        for q in o.children_recursive:
            if q.type=="MESH" and "_sl" in q.name and "_slip" not in q.name:
                q.data=q.data.copy(); q.data.materials.clear(); q.data.materials.append(wh); C=[V(*c) for c in q.bound_box]; x0,x1=min(c.x for c in C),max(c.x for c in C); z0,z1=min(c.z for c in C),max(c.z for c in C); y=min(c.y for c in C)
                [SK.block("op_ln",((x1-x0)*w,.008,(z1-z0)*.075),((x0+x1)/2,y-.008,z1-(z1-z0)*h),gy,q,0) for w,h in ((.62,.16),(.74,.36),(.74,.52),(.66,.68),(.40,.84))]
    for o in O:      # a red seal and red cord handles: takeout, without a word
        E.cyl("op_seal",.12,.03,(0,-.43,.33),rd,o,rot=(rad(90),0,0),seg=26,bevel=.008)
        PA.tube("op_h",[(.20*math.cos(a),-.05,1.20+.26*math.sin(a)) for a in [math.pi*q/10 for q in range(11)]],[.022]*11,rd,o,11,6)
def room11(s):
    night_window(1.05,3.9,2.7,6.3,3.35,s,-.9); hide("pen","banner","yale","nw_frame_pic")
def buried(s,k):
    """New Year's Eve at Booth Four: takeout bags rain on Leo while his laptop dies. Three angles of one scene, face and laptop in every picture"""
    t0=OP[k]; f=seat(s); room11(s); up=k=="b1"; HIT=(-.07,.62,1.15,2.95,4.15)
    g,sp=lap("closes" if up else "batt2a",at_=(.12,-.30,TZ),rot=0,open=112 if up else 104,pics=("batt2a","batt2b") if up else ("batt2b",))
    s.hooks.append((lambda t:sp("closes" if t<2.28 else "batt2a" if (t-2.28)%.5<.34 else "batt2b")) if up else (lambda t:sp("batt2a" if (t+t0)%.5<.34 else "batt2b"))); A.upd(); base=A.snap(f)
    LZ=lambda t: 4.80+.07*math.sin((t+t0)*7.5)*(1 if up else 0)      # held over his head, shaking
    K_=[(-.3,3,-6,0),(HIT[0]+.03,20,12,4),(HIT[0]+.28,2,-9,0),(HIT[1]+.03,20,-12,-4),(HIT[1]+.28,2,9,0),(HIT[2]+.03,18,9,3),(HIT[2]+.30,3,-4,0),(1.95,3,5,0)]+[(2.0+.21*q,2+3*math.sin(q*2.1),7*math.sin(q*1.7),2*math.sin(q)) for q in range(20)]
    for t,l,z,r in K_:
        A.load(f,base); f.torso.rotation_euler.x=rad(l*.6); f.head.rotation_euler=RD(l*.7-5,r*2,z); A.upd()
        [hand(f,q,V(.12+x*1.25,.62,LZ(t-t0)-.12) if up else V(.12+x*1.40,.12,TZ+.42),(-x*.7,-.4,.5) if up else (-x*.7,-.6,.2)) for q,x in (("R",1),("L",-1))]; s.pose(f,t-t0)
    if up: g.scale=(1.35,)*3; hide("beam.003")
    if up: s.hooks.append(lambda t:(setattr(g,"location",V(.12,1.0,LZ(t)-.20)),setattr(g,"rotation_euler",RD(14,3*math.sin((t+t0)*5),0))))
    #   x, y, z, second it lands (-9: lies there already)
    P=[(-1.45,.75,TZ,-9),(1.72,.75,TZ,-9),(-1.50,-.15,TZ,-9),(1.75,-.2,TZ,.05),(-1.42,.95,TZ+.93,.12),(1.66,.95,TZ+.93,.30),(-1.52,.10,TZ+.93,.45),(1.78,.05,TZ+.93,.60),(-1.36,-.95,TZ,.70),(1.62,-.95,TZ,.80),(-1.45,.95,TZ+1.86,.95),(1.72,.95,TZ+1.86,1.05),(-1.42,-.85,TZ+.93,1.20),(1.66,-.85,TZ+.93,1.32)]
    if up: P+=[(-.80,-.50,TZ-.13,-9),(.20,-.62,TZ-.13,-9),(1.18,-.50,TZ-.13,-9),(-.98,-.10,TZ+.60,-9),(1.20,-.10,TZ+.60,-9),(-1.75,.2,TZ+1.86,2.5),(1.95,.2,TZ+1.86,3.1),(-1.30,-1.25,TZ+.93,3.5),(1.45,-1.3,TZ+.93,3.9)]
    O=rows([p[:3] for p in P],s=.80,seed=6); blank(O)
    for o,p in zip(O,P):
        if p[3]>-5: s.hooks.append((lambda go:lambda t:go(t+t0))(drop(o,p[3]-.42,(p[0]*.92,p[1]+.1,p[2]+3.6),p[:3],34,(40,30,80),.08,(0,0,random.Random(p[0]).uniform(-14,14)))))
    H=rows([(0,0,0)]*len(HIT),s=.82,seed=11,name="hb"); blank(H)
    def rain(t):      # bags that bounce off his head (or off the laptop over it)
        A.upd(); t=t+t0; top=V(.12,.62,5.80) if up else f.head.matrix_world@V(0,0,1.45)
        for i,(o,h) in enumerate(zip(H,HIT)):
            x=(-1,1,-1,1,-1)[i]; u=t-h
            if u<0: o.location=top+V(.10*x,-.1,-11*u+4*u*u); o.rotation_euler=RD(40*u,60*u*x,20)
            else: o.location=top+V(.1*x+x*2.7*u,-.1-1.6*u,2.4*u-11*u*u); o.rotation_euler=RD(-80*u,190*u*x,20)
            o.location.z=max(o.location.z,-3)
    s.hooks.append(rain); eye=(.6,-6.5,2.9) if up else (.9,-6.5,4.5); s.light(eye,(.12,1.2,3.4),[(.15,1.7,3.9),(2.6,3.2,4.4)])
    if up: s.face_light(f,(.2,-5.4,2.4),150)
    return f
def a1(s):      # first picture: a bag lands on his head behind the dying laptop, fireworks outside
    f=buried(s,"a1"); s.face(f,-9,FACE_); s.camk(0,(-1.5,-4.9,3.9),(.55,1.0,3.42),35); s.camk(.8,(-1.4,-4.5,3.85),(.52,1.0,3.40),35)
def a2(s):      # closer, from the other side: the avalanche
    f=buried(s,"a2"); s.face(f,-9,"disbelief"); s.face(f,.36,"terrified"); s.face(f,.62,"disbelief"); s.camk(0,(1.25,-3.5,3.3),(.16,1.0,3.10),35); s.camk(1.2,(1.15,-3.1,3.35),(.14,1.0,3.12),35)
def b1(s):      # buried to the chest he holds the laptop over his head: YALE SCHOLARSHIP CLOSES 12:00 AM, then 2%
    f=buried(s,"b1"); s.face(f,-9,"disbelief"); s.face(f,1.0,"terrified"); s.face(f,1.4,"disbelief"); s.face(f,2.2,"terrified"); s.face(f,2.6,"disbelief"); s.camk(0,(.55,-5.4,2.95),(.17,.9,3.86),37); s.camk(3.7,(.35,-5.0,3.0),(.15,.9,3.86),37)
def b3(s):      # the wall of white bags comes down on Booth Four, fireworks in the window
    f=seat(s); g,sp=lap("batt2a",rot=180); night_window(1.62,4.3,2.7,6.3,3.35,s,0.); A.upd(); base=A.snap(f)
    for t,l,a in ((0,4,0),(.18,-6,1),(.50,-10,1),(.9,-6,1),(1.4,-4,1)):
        A.load(f,base); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler.x=rad(-4)
        if a: [hand(f,q,loc(f,x*1.25,-.75,3.55+.1*math.sin(t*9)),(x*.2,-.2,1),(0,1,0)) for q,x in (("R",1),("L",-1))]
        s.pose(f,t)
    s.face(f,-9,"disbelief"); r=random.Random(4); P=[(-1.35,.1,TZ),(-.55,-.75,TZ),(.45,-.85,TZ),(1.35,-.1,TZ),(-1.05,-.5,TZ+.95),(-.1,-.75,TZ+.95),(.95,-.6,TZ+.95),(-1.45,.6,TZ+.92),(1.5,.7,TZ),(-.6,-.62,TZ+1.88),(.5,-.75,TZ+1.88),(1.45,.25,TZ+.95)]
    for i,(o,p) in enumerate(zip(rows(P,s=.82),P)): s.hooks.append(drop(o,-.95+.10*i,(p[0]*1.25,p[1]-.1,p[2]+3.4+.2*(i%3)),p,30,(r.uniform(-50,50),r.uniform(-40,40),r.uniform(-60,60)),.07,(0,0,r.uniform(-18,18))))
    eye=(.5,-7.2,4.6); s.light(eye,(.6,1.6,3.3),[(.15,1.7,3.9),(2.6,3.2,4.4)]); s.camk(0,(.9,-7.4,4.7),(1.05,1.5,3.7),31); s.camk(1.2,(.75,-6.7,4.6),(1.05,1.5,3.75),31)
def b2(s):      # friends partying on the phone in his hand
    f=seat(s); p=K.get("phone",id="ph",picture=SCR%"party"); p.scale=(1.5,)*3; f.torso.rotation_euler.x=rad(4); f.head.rotation_euler=RD(12,0,-4)
    for t,z in ((0,.0),(1.8,.05)): hand(f,"R",V(.66,.64,2.32+z),(-.5,-.2,.8),(.8,-.2,.2)); hand(f,"L",loc(f,-.95,-1.05,2.0),(0,-1,0)); s.pose(f,t)
    s.hooks.append(lambda t:(setattr(p,"location",V(.16,.36,2.02+.05*sm(t/1.8))),setattr(p,"rotation_euler",RD(-6,0,-3)))); s.face(f,-9,"uhoh",None,(0,-2)); eye=(.2,-5,4); s.light(eye,(.15,1.2,3.4),[(.15,1.9,3.9)]); s.camk(0,(.25,-3.0,3.5),(.15,1,3.35),46); s.camk(1.6,(.2,-2.3,3.35),(.15,1,3.2),46)
MP=(-9.35,3.05); LP=(-11.7,1.35)
def pair(s):
    f=CK.make("leo"); A.place(f,dict(pos=(LP[0],LP[1],0),rot=82,seated=False)); m=CK.make("mei"); A.place(m,dict(pos=(MP[0],MP[1],.55),rot=38,seated=False)); SK.block("stool_box",(1.5,1.3,.55),(MP[0],MP[1],.275),FS.pmat("e11_crate","#9A6B3C",.8,.05),None,.05); specs(m); return f,m
def c1(s):      # $10 slapped into Mei's hand
    f,m=pair(s); n=tenner(); T=s.b.get("slap",.30); H=V(-10.15,1.95,2.95); f.torso.rotation_euler.x=rad(3); hand(f,"R",loc(f,1.0,-.9,3.7),(1,0,.6)); hand(f,"L",loc(f,-1.0,-.8,2.6),(1,0,0)); s.pose(f,0); hand(m,"R",loc(m,.85,-.35,1.5),(0,-.4,-1),(0,-1,0)); hand(m,"L",H+V(.34,.20,-.36),(-.3,-.9,0),(0,0,1),"flat"); m.head.rotation_euler=RD(-8,0,-10); s.pose(m,0)
    for t,dz,l in ((T,0,14),(T+.10,.04,13),(T+.7,.02,14),(2.4,.03,13)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler.x=rad(-6); A.upd(); hand(f,"R",H+V(-.05,-.50,.02+dz),(.3,.95,-.2),(-.2,0,1)); hand(f,"L",loc(f,-1.3,-.7,2.5+.4*(t>T+.2)),(-.6,-.5,0)); s.pose(f,t)
    hand(m,"L",H+V(.34,.20,-.50),(-.3,-.9,0),(0,0,1),"flat"); s.pose(m,T+.03); hand(m,"L",H+V(.34,.20,-.36),(-.3,-.9,0),(0,0,1),"flat"); s.pose(m,T+.18); s.pose(m,2.4)
    def note(t):
        A.upd(); a=f.props["handR"].matrix_world.translation; b=m.props["handR"].matrix_world.translation; n.matrix_world=Matrix.Translation(a+V(.70,.24,-.30 if t<T else -.24))@Matrix.Rotation(rad(90),4,"Z")@Matrix.Rotation(rad(-14),4,"X")
    s.hooks.append(note); talk(s,f,"frantic","1103"); s.face(m,-9,"smile"); s.face(m,T,"surprised" if "surprised" in CF.MOODS else "shock"); s.face(m,T+.35,"huge_grin")
    rows([(-10.75,-.35,CT,90),(-10.75,-1.3,CT,90),(-10.75,-.8,CT+.93,90),(-10.75,-2.2,CT,90)],s=.8); eye=(-4.4,2.0,4.4); s.light(eye,(-10.6,2.1,3.4),[(-11.4,1.4,4.3),(-9.5,3,3.8)]); s.camk(0,(-3.9,2.3,4.3),(-10.4,2.42,3.35),35); s.camk(2.2,(-4.7,2.3,4.25),(-10.4,2.42,3.42),35)
def c2(s):      # points at the wall of bags
    f,m=pair(s); P=[(-10.75,y,CT+.93*k,90) for k in range(3) for y in (-.25,-1.12,-2.0)]; rows(P,s=.80)
    SK._mesh('daysoff',[(-13.40,y,z) for y,z in ((2.62,3.80),(3.80,3.80),(3.80,4.85),(2.62,4.85))],[(0,1,2,3)],K.pic(SCR%'daysoff',.35,.7),None,None,[(0,0),(1,0),(1,1),(0,1)])      # background joke on the kitchen wall
    for i in range(12):
        t=i*.18; A.zero(f); f.torso.rotation_euler=RD(10+4*(i%2),0,-10); f.head.rotation_euler=RD(-4,0,22 if i%4<2 else -16); A.upd(); A.point_hand(f,"L"); f.set_hand("L","point"); f.reach("L",V(-10.35,.55-.25*(i%2),3.0+.10*(i%2))); f.orient_hand("L",(.1,-1,-.1),(0,0,1)); hand(f,"R",loc(f,1.25,-.55,2.5),(0,-1,0)); s.pose(f,t)
    A.zero(m); hand(m,"R",loc(m,.95,-.45,1.9),(0,-.2,1),(0,1,0)); hand(m,"L",loc(m,-.95,-.45,1.9),(0,-.2,1),(0,1,0)); s.pose(m,0); s.pose(m,3); s.face(m,-9,"huge_grin"); talk(s,f,"shouting","1103"); eye=(-4.6,1.2,4.2); s.light(eye,(-10.8,.6,3.4),[(-11.4,1.4,4.3),(-9.5,3,3.8)]); s.camk(0,(-3.7,.75,4.35),(-10.7,.95,3.45),36); s.camk(2.4,(-4.2,.75,4.3),(-10.7,.95,3.5),36)
def d1(s):      # the brick goes in, CLACK
    m=CK.make("mei"); A.place(m,dict(pos=(-11.85,1.75,1.75),rot=90,seated=False)); specs(m); G=bag("b412",(-10.72,1.75,CT),90,.86,False,"412"); b=brick(); st,cl=stapler(); T0=s.b.get("in",.42); T=s.b.get("clack",1.0); top=CT+.99
    for t,y,z,h in ((0,2.72,.72,0),(.22,2.70,.86,-4),(.45,2.72,.74,0),(T0-.34,2.68,.74,0),(T0-.15,1.88,.76,-6),(T0-.08,1.88,.72,-4),(T0+.04,1.88,.34,6),(T0+.14,2.35,.62,2),(T0+.22,2.10,.70,2),(T,1.95,.30,12),(T+.10,1.95,.46,2),(2.2,1.95,.42,0)):
        A.zero(m); m.torso.rotation_euler.x=rad(4+(h if h>0 else 2.2*h)*.5); m.head.rotation_euler=RD(4+h*.6,0,14 if t<T0-.3 else 0); A.upd(); hand(m,"R",V(-10.88,y,top+z),(1,0,-.4)); hand(m,"L",V(-10.9,1.15,CT+.95),(1,.3,0),(0,-1,0)); s.pose(m,t)
    def go(t):
        A.upd(); p=m.props["handR"].matrix_world.translation; 
        if t<T0: b.location=(mix(-10.86,-10.70,min(1,max(0,(p.y-1.9)/.6))),p.y-.10,p.z-.60); st.location=(-10.7,3.1,CT); st.rotation_euler=(0,0,rad(70)); b.rotation_euler=RD(0,0,90)
        else: b.location=(-10.86,1.76,max(CT+.2,p.z-.6-9*(t-T0)))
        [setattr(o,"hide_render",t>T0+.10 or ("_c" in o.name and b.location.z<top+.12)) for o in b.children]
        if t>T0+.10: st.location=(-10.72,1.95,max(top-.03,p.z-.42)); st.rotation_euler=RD(0,0,180)
        cl(1 if T-.02<=t<T+.12 else 0)
    s.hooks.append(go); talk(s,m,"huge_grin","1104"); rows([(-10.75,3.5,CT,90),(-10.75,0,CT,90)],s=.8); eye=(-5.6,1.7,4.6); s.light(eye,(-11,1.7,3.6),[(-11.4,1.75,4.6)]); s.camk(0,(-5.2,1.0,5.4),(-11,1.75,3.85),38); s.camk(1.6,(-5.9,1.3,5.3),(-11,1.75,3.85),38)
def d2(s):      # out of the door into the customer's hands, seen from the pavement
    sw=FS.pmat("e11_pave","#8E8A86",.85,.03); [SK.block(f"pave{i}",(3.92,3.62,.05),(-15.4+4*(i%4),-15.24-3.7*(i//4),.012),sw,None,.015) for i in range(8)]; SK.block("pave_r",(24,7,.03),(-8,-24.4,.008),FS.pmat("e11_asph","#3B3D44",.9,.02),None,0)      # concrete instead of the diner floor
    PL.front_door(s.S); PL.outside(s.S); PL.door_open(s.S,112); m=CK.make("mei"); A.place(m,dict(pos=(-6.30,-15.0,0),rot=-52,seated=False)); specs(m); c=CK.make("customer1"); A.place(c,dict(pos=(-9.40,-15.1,0),rot=58,seated=False)); G=bag("b412",(0,0,0),0,.92,False,"412"); T=s.b.get("give",.45)
    P0,P1=V(-7.30,-15.7,1.9),V(-7.90,-15.85,2.2)
    for t,u in ((0,-1.),(T,1.),(T+.12,1.),(T+.5,2.),(2.4,2.)):
        A.zero(m); m.root.location=V(-6.30,-15.0,0)+V(.75,.35,0)*max(0,-u); m.torso.rotation_euler.x=rad(6 if 0<u<2 else 0); A.upd(); q0=P0.lerp(P1,max(0,min(1,(u+1)/2)))+V(.75,.35,0)*max(0,-u)
        if u<2: [hand(m,q,q0+V(.50,.16*x,.12-.10*(x<0)),(-1,-.3,0),(0,0,1)) for q,x in (("R",1),("L",-1))]
        else: hand(m,"R",loc(m,.55,-.75,3.1),(0,0,1),(0,1,0),"flat"); hand(m,"L",loc(m,-.9,-.2,1.5))
        s.pose(m,t); A.zero(c); [hand(c,q,(P1 if u>-1 else P1+V(-.35,0,-.4))+V(-.55,.12*x,.45-.2*(x<0))+(V(-.45,.05,.1) if u==2 else V(0,0,0)),(1,-.3,0),(0,0,1)) for q,x in (("R",1),("L",-1))]; s.pose(c,t)
    s.hooks.append(lambda t:(setattr(G,"location",(P0+V(.75,.35,0)).lerp(P1,sm(t/T)) if t<T+.12 else P1.lerp(P1+V(-.45,.05,.1),sm((t-T-.12)/.38))),setattr(G,"rotation_euler",RD(0,0,12))))
    talk(s,m,"huge_grin","1104"); s.face(c,-9,"smile"); eye=(-5.6,-22.0,3.7); s.kind="street"; s.S["rest"]=s.S; s.light(eye,(-7.7,-15,3),[]); s.face_light(m,eye,60); s.face_light(c,eye,60); s.camk(0,(-7.5,-25.6,3.7),(-7.8,-15,2.75),40); s.camk(1.6,(-7.7,-24.6,3.6),(-7.8,-15,2.75),40)
def d3(s):      # two thumbs up
    m=CK.make("mei"); A.place(m,dict(pos=(-6.5,-6.4,0),rot=12,seated=False)); specs(m)
    for i,(t,z) in enumerate(((0,1.3),(.16,2.15),(.26,2.0),(.6,2.08),(.8,2.0),(1.0,2.08),(1.8,2.02))): A.zero(m); m.head.rotation_euler=RD(-4,5*(1 if i%2 else -1),0); m.root.location.z=.18 if i==1 else 0; A.upd(); [hand(m,q,loc(m,x*.80,-1.0,z),(-x*1,-.25,0),(0,-1,0)) for q,x in (("R",1),("L",-1))]; s.pose(m,t)
    talk(s,m,"huge_grin","1104"); sk=m.hands["R"]["mitt"].data.materials[0]; ln=FS.pmat("e11_fold","#B9774F",.8,0); TH=[]      # real thumbs-up fists: folded fingers in front, the thumb stands on the outer top edge
    for q,x in (("R",1),("L",-1)):
        g=SK.empty("fist"+q,(0,0,0)); SK.block("fist_b",(.58,.50,.62),(0,0,0),sk,g,.13); [SK.block("fist_l",(.40,.02,.022),(-x*.06,-.252,z),ln,g,.004) for z in (.15,0,-.15)]; o=SK.block("fist_t",(.24,.26,.40),(x*.13,-.02,.42),sk,g,.10); o.rotation_euler=(0,rad(x*16),0); TH.append((g,q))
        for h in m.hands[q].values(): h.scale=(.02,.02,.02)
    def th(t): A.upd(); [(setattr(g,"location",m.props["hand"+q].matrix_world.translation+V(0,-.06,.02)),setattr(g,"rotation_euler",RD(0,0,12))) for g,q in TH]
    s.hooks.append(th); eye=(-6.2,-11.6,3.0); s.light(eye,(-6.5,-6.4,2.5),[(-6.5,-6.6,3)]); s.camk(0,(-6.1,-12.0,2.9),(-6.5,-6.4,2.25),44); s.camk(1.4,(-6.2,-11.2,2.9),(-6.5,-6.4,2.35),46)
def e1(s):      # the cord comes up: nothing on its end
    f=seat(s); c=cord(); g,sp=lap("batt1a",at_=(-.75,.55,TZ),rot=150,pics=("batt1b",)); T=s.b.get("yank",.30); H=V(1.10,-.05,3.0)
    for t,p,l in ((0,V(1.2,.75,2.1),12),(.12,V(1.2,.75,2.05),14),(T,H,-4),(T+.1,H-V(0,0,.12),-2),(1.0,H+V(0,0,.02),0),(2.4,H,2)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(4,0,-10 if t>=T else 0); A.upd(); hand(f,"R",p,(-.3,-.4,.8),(0,-1,.2)); hand(f,"L",V(-.95,.95,2.15),(0,-1,0)); s.pose(f,t)
    def go(t): A.upd(); c.location=f.props["handR"].matrix_world.translation+V(-.10,-.22,-.02); u=max(0,t-T); a=22*math.exp(-u*1.6)*math.sin(u*9); c.rotation_euler=RD(a*.4,a,0)
    s.hooks.append(go); s.face(f,-9,"confused"); s.face(f,T+.05,"terrified_shout"); talk(s,f,"terrified_shout","1105",frm=T+.05); eye=(.6,-4.6,3.9); s.light(eye,(.3,1,3.4),[(.15,1.9,3.9),(.7,.1,3)]); s.camk(0,(.55,-4.4,3.9),(.35,1,3.05),44); s.camk(.5,(.50,-3.7,3.75),(.42,1,3.28),44); s.camk(1.6,(.5,-3.4,3.7),(.42,1,3.28),44)
def e2(s):      # 1%
    g,sp=lap("batt1a",pics=("batt1b",)); blink(s,sp,"batt1a","batt1b",.30,.18); s.light((.15,3.6,3.3),(.15,.6,2.4),[]); s.camk(0,(-.05,2.75,3.0),(.15,.45,2.42),46); s.camk(.9,(.12,2.5,2.9),(.15,.45,2.42),44)
def e3(s):      # screams, both hands in his hair
    f=seat(s); A.zero(f); f.torso.rotation_euler.x=rad(8); f.head.rotation_euler=RD(-7,0,0); A.upd(); M=f.head.matrix_world
    for q,x in (("R",1),("L",-1)): hand(f,q,M@V(x*(f.hw/2+.42),.10,f.CH+f.hh*.80),(-x*.55,.1,1),(x,-.3,0),"flat")
    A.upd(); base=A.snap(f)      # the arms are set once, only head and body tremble: set for every pose, an elbow flips in front of the jaw
    for i in range(10): A.load(f,base); f.torso.rotation_euler.x=rad(7+2*(i%2)); f.head.rotation_euler=RD(-7,0,(5,-5)[i%2]); s.pose(f,i*.2)
    talk(s,f,"terrified_shout","1105"); eye=(.3,-4,4); s.light(eye,(.15,2,3.9),[(.15,1.8,3.9)]); s.camk(0,(.3,-4.2,4.0),(.15,2,3.85),42); s.camk(.25,(.25,-2.9,4.0),(.15,2,3.9),42); s.camk(2,(.2,-2.3,4.0),(.15,2,3.92),42)
# ---------------------------------------------------------------- kitchen
def fire(s,pw): bpy.data.objects["p6_k_top"].data.energy=620; s.hooks.append(lambda t:(P6.flame_at(s.S,t,pw(t)),P6.steam_at(s.S,t,.5)))
def f1(s):      # Mom points out of the window
    m=CK.make("mom"); A.place(m,dict(pos=(1.75,1.7,0),rot=-14,seated=False)); fire(s,lambda t:.85+.25*sm((t-.6)/.3))
    for i in range(9):
        t=i*.22; A.zero(m); m.torso.rotation_euler=RD(6+3*(i%2),0,-10); m.head.rotation_euler=RD(-2,0,(-26 if i%4<2 else 12)); A.upd(); A.point_hand(m,"L"); m.set_hand("L","point"); m.reach("L",loc(m,-1.75-.14*(i%2),-1.2,3.55+.10*(i%2))); m.orient_hand("L",loc(m,-6,-3.2,4.0)-loc(m,-1.75,-1.2,3.55),(0,0,1)); s.pose(m,t)      # the other arm hangs straight: bent, its sleeve looks torn off
    talk(s,m,"shouting","1106"); eye=(.9,-6.0,4.3); s.face_light(m,eye,130); s.camk(0,(.9,-6.0,4.4),(1.95,1.6,3.5),36); s.camk(1.4,(1.0,-5.5,4.3),(2.0,1.6,3.55),36)
def f3(s):      # grabs his sleeve, the wok shoots up
    b0=bpy.data.objects['k8_bowl0']; b0.location.x+=.12; b0.location.y-=.5      # out of the way of Mom's forearm
    m=CK.make("mom"); A.place(m,dict(pos=(1.55,1.7,0),rot=-30,seated=False)); f=CK.make("leo"); A.place(f,dict(pos=(-1.15,1.55,0),rot=-58,seated=False)); T=s.b.get("grab",.22); fire(s,lambda t:.5+.7*sm((t-.35)/.2))
    for t,x,l,k in ((0,-.75,8,0),(T,-1.05,16,1),(T+.14,-.99,12,1),(T+.5,-1.05,17,1),(T+.8,-.99,12,1),(1.5,-1.05,17,1),(2.4,-1.0,13,1)):
        A.zero(f); f.root.location.x=x; f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(-3,0,62 if k and t>T else 34); A.upd(); hand(f,"L",loc(f,-1.15,-1.0,2.8),(0,-1,.2)); e=V(x+.98,.62,2.90); hand(f,"R",e+V(.05,0,0) if k else loc(f,1.3,.25,2.35),(1,-.1,-.1) if k else (.2,0,-1)); s.pose(f,t)
        A.zero(m); m.torso.rotation_euler=RD(8 if k else 2,0,-8); m.head.rotation_euler=RD(2,0,-8); A.upd(); hand(m,"L",e+V(-.16,-.34,.12),(-1,.25,-.25),(0,-1,.4)); s.pose(m,t)
    talk(s,m,"shouting","1106"); s.face(f,-9,"frantic"); s.face(f,T+.05,"terrified"); eye=(.8,-6.4,4.3); [s.face_light(q,eye,140) for q in (m,f)]; s.camk(0,(1.0,-6.2,4.5),(.22,1.5,3.2),27); s.camk(2,(.9,-5.9,4.4),(.22,1.5,3.25),27.5)
# ---------------------------------------------------------------- street
RY=-28.6; SX=-17.5      # the lane, and where the traffic light hangs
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
def red_car(s,x,y=RY,rot=0,driver=True,small=1.):
    C=s.S["red"]; P7.place(C,x,y,rot); P7.head(C,1.); P7.brake(C,.4); A.upd(); C["glass"]["ws"].hide_render=True; P7.window(C,1,"passenger"); P7.window(C,1,"driver"); d=None
    if driver:
        d=CK.make("customer1",hat=None) if 0 else CK.make("customer1"); A.place(d,P7.seat(C)); d.root.scale=(small,)*3; [hand(d,q,P7.at(C,-.72,-1.12+x_*.42,2.35),(-1,0,.2),(0,0,1)) for q,x_ in (("R",1),("L",-1))]; A.upd(); P7.ride(C,d); s.pose(d,0); s.face(d,-9,"smile")
    return C,d
def run(f,t,p0,p1,T,arms=True,per=.34):
    """one moment of a run from p0 to p1"""
    u=t/T; a=math.sin(2*math.pi*t/per); f.root.location=V(*p0).lerp(V(*p1),u)+V(0,0,.16*abs(math.cos(2*math.pi*t/per))); f.torso.rotation_euler.x=rad(14); f.legs["L"].rotation_euler.x=rad(-44*a); f.legs["R"].rotation_euler.x=rad(44*a)
def sky_fire(s,x0,x1,y,z,n=5,t0=-.3,every=.32,R=4.5,seed=1,face_=(0,-1,0)):
    r=random.Random(seed)
    for i in range(n): s.hooks.append(rocket_burst(f"sf{seed}_{i}",FW[i%5],(mix(x0,x1,(i*.618+.15)%1),y,z+r.uniform(-1,1)*R*.5),t0+i*every,R*r.uniform(.8,1.1),16,1.3,face_,1.6))
def low_end():
    """the house across the end of the street becomes a low shop, so that there is sky for the fireworks above it"""
    A.upd()
    for o in bpy.data.objects:
        if o.name.startswith("nbE-1_") and o.type=="MESH":
            if o.name=="nbE-1_b": o.scale.z*=.36; o.location.z*=.36
            elif o.matrix_world.translation.z>5.8: o.hide_render=True
def f2(s):      # red tail lights pull away
    C,d=red_car(s,9.7,-23.6,small=.80); hide("post2","hyd","suv"); tl=own("tail_on","#F0100A",.9,"#E0120C"); dk=FS.pmat("e11_dark","#33363D",.4,.2)
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("red_tl","red_tr"): o.hide_render=o.hide_viewport=True      # round lamps read as headlights: wide red clusters instead
    am=own("tail_am","#FF8A1E",.8,"#F07A12"); wh=FS.pmat("e11_rev","#E9E6DE",.4,.2); rd=C["body"]
    for q in (1,-1):
        SK.block("tl_f",(.10,.86,.50),(4.40,q*1.17,1.52),dk,rd,.05); SK.block("tl_r",(.12,.50,.40),(4.43,q*1.33,1.52),tl,rd,.03); SK.block("tl_a",(.12,.24,.18),(4.43,q*.91,1.63),am,rd,.02); SK.block("tl_w",(.12,.24,.18),(4.43,q*.91,1.41),wh,rd,.02)
    SK.block("spoil",(.50,2.7,.10),(3.95,0,2.42),dk,rd,.04); [SK.block("spoil_s",(.20,.12,.42),(3.95,q*1.0,2.20),dk,rd,.02) for q in (1,-1)]      # a rear wing: nobody takes this for a bonnet
    E.cyl("exh",.11,.5,(4.35,-.95,.62),wh,rd,rot=(0,rad(90),0),seg=18)
    SK.block("boot",(.03,2.6,.05),(4.36,0,1.98),dk,C["body"],.01); SK.block("boot_h",(.10,.55,.10),(4.40,0,1.72),dk,C["body"],.03)

    def go(t): u=sm(t/1.6); P7.place(C,9.7-17*(t/1.15)**1.5,mix(-23.6,RY,sm(t/1.0)),20*math.sin(math.pi*min(1,t/1.0))); P7.brake(C,.4); P7.roll(C,-17*(t/1.15)**1.5,0)
    s.hooks.append(go); s.light((22,-24,4),(6,-25,1.5)); s.camk(0,(19.5,-25.0,3.2),(8.5,-24.4,1.7),40); s.camk(1.4,(18.5,-25.5,3.0),(2,-27,1.8),44)
def g1(s):      # bursts out into the traffic, laptop in his arms
    PL.door_open(s.S["rest"],86); hide("post1","plant1","hyd"); f=CK.make("leo"); A.place(f,dict(pos=(-6.6,-15,0),rot=6,seated=False)); L_=K.get("laptop",id="glap",picture=SCR%"batt1a",open=4); A.hold(f,L_,"both",at="chest"); A.upd(); base=A.snap(f); p0,p1=(-6.4,-17.0,0),(-4.9,-28.5,-.43)
    Z=s.len+.1
    for i in range(int(Z/.085)+1): t=i*.085; A.load(f,base); run(f,t,p0,p1,Z); f.head.rotation_euler=RD(-8,0,-24 if .5<t<1.1 else 10); s.pose(f,t)
    V_=s.S["suv"]; P7.head(V_,1); P7.brake(V_,1); s.hooks.append(lambda t:(P7.place(V_,2.6+6*math.exp(-t*2.6),RY+.4,0),P7.roll(V_,-6*(1-math.exp(-t*2.6)),0))); P7.place(s.S["sedan"],-15.5,-31.4,180); hide("sedan_wiper"); s.hooks.append(lambda t:P7.place(s.S["sedan"],-17.5+2.2*min(1,t/.8),-33.2,180)) if 0 else P7.place(s.S["sedan"],-40,-33,180)
    talk(s,f,"terrified_shout"); eye=(-6.0,-37.5,3.2); s.light(eye,(-5.5,-22,2.5)); s.face_light(f,(-6,-34,3),90); sky_fire(s,-13,1,-8,14.5,5); s.camk(0,(-6.2,-33.6,2.5),(-5.8,-18,3.4),32); s.camk(s.len,(-5.2,-37.4,2.7),(-4.6,-27,3.0),30)
def g2(s):      # slides over the bonnet at the red light
    C,d=red_car(s,-9.5); sg,setc=signal(s,-14.2,8.0); hide("post3","post4","post1"); P7.place(s.S["suv"],3.2,RY,0); f=CK.make("leo"); A.place(f,dict(pos=(-12.6,-33,0),rot=180,seated=False)); L_=K.get("laptop",id="glap",picture=SCR%"batt1a",open=4); A.hold(f,L_,"R",at="chest"); A.upd(); base=A.snap(f)
    for i in range(13):
        q_=max(1,(s.len+.05)/1.9); t=i*.15*q_; u=t/q_/1.7; A.load(f,base); y=mix(-34.5,-24.4,min(1,u)); f.root.location.y=y; k=sm((y+33)/1.6)*(1-sm((y+26.6)/1.4)); f.root.location.x=-12.35; f.root.location.z=-.43+k*.95
        if k<.25: a=math.sin(t*18); f.legs["L"].rotation_euler.x=rad(-40*a); f.legs["R"].rotation_euler.x=rad(40*a); f.torso.rotation_euler.x=rad(12)
        else: f.legs["L"].rotation_euler.x=rad(-84*k); f.legs["R"].rotation_euler.x=rad(-70*k); f.torso.rotation_euler.x=rad(-26*k); f.head.rotation_euler.x=rad(16*k)
        A.upd(); hand(f,"L",loc(f,-1.35,.2,3.2+.5*k),(-.7,.2,.6)); k>.02 and hand(f,"R",f.torso.matrix_world@V(.72,-.95,mix(1.0,.42,k)),(-.5,-.8,0)); f.head.rotation_euler.z=rad(34); s.pose(f,t)
    talk(s,f,"terrified_shout"); s.face(d,-9,"surprised" if "surprised" in CF.MOODS else "shock"); eye=(-21,-24.5,3.4); s.light(eye,(-11,-28,2)); s.face_light(f,(-20,-27,4),90,-1); s.face_light(d,(-20,-28,4),60); s.camk(0,(-22.6,-26.2,3.0),(-11.2,-28.7,4.35),27.5); s.camk(1.9,(-21.8,-25.4,3.0),(-11.2,-28.3,4.35),27.5)
def g3(s):      # through the passenger window: rips bag #412 open
    C,d=red_car(s,-9.5,driver=False); [setattr(o,"hide_render",True) for o in [C["doors"]["driver"],*C["doors"]["driver"].children_recursive]]; hide("red_pb-1","red_pa-1","red_gr-1","red_wheel","red_rimw","red_hubw","red_spw"); G=bag("b412",tuple(P7.at(C,.55,.75,.86)),0,.95,False,"412"); f=CK.make("leo"); p=P7.at(C,.55,3.15,0); A.place(f,dict(pos=(p.x,p.y,-.43),rot=0,seated=False)); T=s.b.get("rip",.45); R_=[o for o in G.children_recursive if o.name.endswith("_roll") or "_slip" in o.name or "_sl" in o.name or "_stp" in o.name]; b=brick(); c=G.location+V(0,0,1.05)
    for t,q,w,l in ((0,V(0,.06,.26),.46,30),(.2,V(0,.05,.1),.35,31),(T,V(0,.0,.12),.38,32),(T+.12,V(0,.05,.50),.9,29),(T+.4,V(0,0,.40),.5,28),(2.4,V(0,.05,.85),.42,24)):
        A.zero(f); f.torso.rotation_euler.x=rad(l); f.root.location.z=-.75; f.head.rotation_euler.x=rad(-l*.6); A.upd(); [hand(f,k,c+q+V(x*w,0,0),(-x*.5,-1,-.3),(0,0,1)) for k,x in (("R",1),("L",-1))]; s.pose(f,t)
    hm={o:o.matrix_world.copy() for o in R_ if o.parent==G}; 
    def go(t):
        for i,o in enumerate(hm): u=max(0,t-T); o.location=o.location if 0 else V(*home[o])+V((.9 if i%2 else -.8)*u*2.2,-.6*u,2.6*u-5*u*u); o.rotation_euler=(3*u,5*u*(1 if i%2 else -1),0)
        A.upd(); h=(f.props["handR"].matrix_world.translation+f.props["handL"].matrix_world.translation)/2; u=sm((t-T-.14)/.26); q=V(h.x,h.y-.36,h.z-.05); b.location=(c+V(0,0,-.75)).lerp(q,u); b.rotation_euler=RD(0,0,0); [setattr(o,"hide_render",t<T+.14 or "_c" in o.name) for o in b.children]
    home={o:tuple(o.location) for o in hm}; s.hooks.append(go); talk(s,f,"frantic"); s.face(f,T+.6,"huge_grin"); eye=(-8.95,-34.5,3.0); s.light(eye,(-8.9,-27,2.4)); s.face_light(f,eye,120); s.camk(0,(-9.1,-36.6,3.4),(-8.95,-27,2.85),52); s.camk(2,(-9.0,-35.6,3.3),(-8.95,-27,2.85),54)
def inside(s,pic,pics=()):
    """Leo on the passenger seat, laptop on the dashboard, no windscreen so that the fireworks read"""
    C,d=red_car(s,-9.5); hide("suv","red_ms","red_mb","red_mg","post3","post4","red_wiper"); f=CK.make("leo"); q=P7.at(C,.55,1.12); A.place(f,dict(pos=(q.x,q.y,-.43),rot=-90,seated=True,seat=-.43+.82)); p=P7.at(C,-1.02,.95,2.60); g,sp=lap(pic,at_=tuple(p),rot=90,pics=pics,open=100); out=P7.at(C,-.525,.95,2.16)
    SK.block("outl",(.05,.62,.46),out,FS.pmat("e11_grey","#C9CBCF",.5,.1),None,.04); [SK.block("outs",(.03,.05,.16),out+V(.03,y,0),FS.pmat("e11_dark","#33363D",.4,.2),None,.01) for y in (-.12,.12)]; b=brick(False); [o.data.materials.__setitem__(0,FS.pmat('e11_white_night','#A9ABB0',.45,.15)) for o in b.children if o.name.startswith('brick_b')]; b.rotation_euler=RD(0,0,90); b.location=out+V(.42,0,-.36); return C,d,f,g,sp,b,out
def arm_only(s,f,d,q):
    """close-up from behind the seats: only his one arm comes into the picture"""
    own_={o for o in [f.arms[q],*f.arms[q].children_recursive]}
    for o in [*[o for o in f.root.children_recursive if o not in own_],*d.root.children_recursive]: o.hide_render=True; o.hide_viewport=o.type=="MESH"
    f.show=lambda *a,**k:None; d.show=lambda *a,**k:None; s.F={}; hide("red_fh","red_fb","red_fs","red_hp","red_rs","red_bback","red_bench","red_lining","red_dome")
def cable(b0,p,name="cab"): tube(name,[b0,b0+V(.25,.30,.05),V((b0.x+p.x)/2+.35,p.y+.75,(b0.z+p.z)/2),p+V(.15,.45,.0),p],.035,FS.pmat("e11_white","#F3F3F0",.35,.25))
def cab2(b,g,name="cab"):
    """white cable from the plugged brick, around its right side and up into the side of the laptop, in front of everything so that it is seen"""
    b0=b+V(.05,.27,.30); p=g.location+V(.34,.80,.05); return tube(name,[b0,b0+V(.10,.16,-.10),V(max(b0.x,p.x)+.10,(b0.y+p.y)/2+.08,b0.z+.02),V(max(b0.x,p.x)+.10,p.y-.07,(b0.z+p.z)/2+.04),p+V(.16,.03,-.10),p+V(.08,.06,.02),p],.045,FS.pmat("e11_white","#F3F3F0",.35,.25))
def h1(s):      # the brick goes into the outlet
    C,d,f,g,sp,b,out=inside(s,"batt59a",("batt59b","wake")); T=s.b.get("plug",.55); 
    for t,x in ((0,1.25),(T-.14,.95),(T,.42),(T+.12,.47),(T+.32,.42),(T+.65,1.7),(9,1.9)): A.zero(f); A.upd(); f.torso.rotation_euler.x=rad(14); A.upd(); hand(f,"L",out+V(x+.30,.16,.02),(-1,0,0),(0,0,1)); s.pose(f,t)
    def go(t): A.upd(); h=f.props["handL"].matrix_world.translation; b.location=(out.x+.42,out.y,out.z-.36) if t>=T else (max(out.x+.42,h.x-.28),out.y,out.z-.36+(h.z-out.z)*.3); sp("wake" if t>T+.02 else "batt59a" if t%.3<.18 else "batt59b")
    s.hooks.append(go); K_=int(T*30)+2; CAB=[]
    for k in range(K_+1): s.at(min(k/30,T+.01)) if k<K_ else None; CAB.append(cab2(b.location.copy() if k<K_ else V(out.x+.42,out.y,out.z-.36),g,f"cab{k:02d}"))      # one cable for every picture until the brick is in
    s.hooks.append(lambda t:[setattr(o,"hide_render",i!=min(K_,round(t*30-.25)) ) for i,o in enumerate(CAB)])
    arm_only(s,f,d,"L"); eye=P7.at(C,2.6,.4,4.0); s.light(eye,out); s.C=[]; s.camk(0,P7.at(C,2.3,.55,3.75),out+V(0,.05,.42),30); s.camk(1.4,P7.at(C,1.9,.6,3.55),out+V(0,.05,.36),30); low_end(); [s.hooks.append(rocket_burst(f'sfp{i}',FW[i%5],(-72,RY+y,z),-.3+i*.42,3.1,16,1.3,(1,0,0),1.6)) for i,(y,z) in enumerate(((1.5,11),(9,12),(-3,12.2),(5,10.5)))]
def h3(s):      # wakes up, the finger slams SUBMIT
    C,d,f,g,sp,b,out=inside(s,"wake",("submit","press","sent")); cab2(b.location,g); T0=s.b.get("wake",.45); T=s.b.get("submit",1.25); scr=g.location+V(.50,0,.52)
    for t,x,z in ((0,1.6,-.4),(T-.25,1.0,.25),(T-.08,.85,.30),(T,.18,.17),(T+.12,.20,.17),(T+.26,1.2,-.7),(3,1.8,-1.3)): A.zero(f); f.torso.rotation_euler.x=rad(12); A.upd(); A.point_hand(f,"L"); f.set_hand("L","point"); f.reach("L",scr+V(x+.42,.42,z-.30)); f.orient_hand("L",(-1,-.1,.05),(0,0,1)); s.pose(f,t)
    s.hooks.append(lambda t:sp("wake" if t<T0 else "submit" if t<T else "press" if t<T+.14 else "sent")); arm_only(s,f,d,"L"); hide("red_roof"); eye=P7.at(C,2.6,.4,4.4); s.light(eye,scr); low_end(); [s.hooks.append(rocket_burst(f'sfe{i}',FW[(i+1)%5],(-72,RY+y,z),-.7+i*.55,3.8,16,1.3,(1,0,0),1.6)) for i,(y,z) in enumerate(((2,13.5),(8,15),(-5,15)))]; [s.hooks.append(rocket_burst(f'sfh{i}',FW[i%5],(-72,RY+y,z),T-.1+i*.2,4.6,16,1.3,(1,0,0),1.6)) for i,(y,z) in enumerate(((-6,14.5),(5,16),(-1,11.5),(-9,16.5),(7,12.5),(0,16)))]; s.hooks.append(lambda t:None)
    s.camk(0,P7.at(C,2.2,.75,4.0),g.location+V(.2,0,.62),30); s.camk(3,P7.at(C,1.9,.85,3.8),g.location+V(.2,0,.72),30)
def h5(s):      # both arms up, the driver has no idea
    C,d,f,g,sp,b,out=inside(s,"sent"); g.location=V(0,0,-90); 
    for i in range(8): t=i*.2; A.zero(f); f.torso.rotation_euler.x=rad(4); f.head.rotation_euler=RD(-6,(6,-6)[i%2],0); A.upd(); [hand(f,q,loc(f,x*1.0,-.75,3.5+.18*(i%2)) if 0 else f.torso.matrix_world@V(x*1.05,-.75,2.0+.18*(i%2)),(0,0,1),(0,1,0)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    s.face(f,-9,"huge_joy" if "huge_joy" in CF.MOODS else "smile"); s.face(d,-9,"confused"); eye=P7.at(C,-8,.3,4.2); s.light(eye,P7.at(C,.5,0,3)); [s.face_light(q,eye,70) for q in (f,d)]; sky_fire(s,4,8,RY,13,6,every=.18,R=3.5,face_=(-1,0,0)); s.camk(0,P7.at(C,-9.3,.6,3.9),P7.at(C,0,.05,3.4),34); s.camk(1.6,P7.at(C,-8.2,.5,3.9),P7.at(C,0,.05,3.5),34)
def on_hood(C,f,fists=1.,crouch=0): f.root.location=P7.at(C,-2.6,.15,1.98)
def i1(s):      # on the bonnet, fists up, the light flips to green
    C,d=red_car(s,-11.0); sg,setc=signal(s,-17.6); hide("post3","post4","post1"); f=CK.make("leo"); p=P7.at(C,-2.55,0,1.98); A.place(f,dict(pos=tuple(p),rot=-82,seated=False)); T=s.b.get("green",1.55)
    for i in range(18):
        t=i*.21; A.zero(f); k=t<T+.10; f.root.location=p+V(0,0,.30*abs(math.sin(i*1.57)) if k else 0); f.torso.rotation_euler.x=rad(-4 if k else 8); f.head.rotation_euler=RD(-10 if k else -22,(7,-7)[i%2] if k else 0,0); A.upd()
        for q,x in (("R",1),("L",-1)): hand(f,q,f.torso.matrix_world@(V(x*.95,-.35,2.35) if k else V(x*1.25,-.55,.30)),(0,0,1) if k else (0,-1,-.3),(0,1,0) if k else (0,0,1))
        s.pose(f,t)
    s.hooks.append(lambda t:setc("red" if t<T else "green")); talk(s,f,"huge_joy" if "huge_joy" in CF.MOODS else "huge_grin","1109",upto=T+.08); talk(s,f,"uhoh","1109",frm=T+.08); s.face(d,-9,"smile"); eye=(-26,-31,4); s.light(eye,(-13,-28,4)); s.face_light(f,(-24,-30,5),130); s.face_light(d,P7.at(C,-5.0,-2.8,3.2),170); sky_fire(s,8,16,RY+3,21,8,every=.42,R=6,face_=(-1,-.3,0))
    s.camk(0,(-27.0,-32.6,2.4),(-14.6,-28.5,5.6),27); s.camk(3.5,(-25.6,-31.8,2.3),(-14.6,-28.5,5.6),27)
def flat_on_glass(s,C,f,d,step=.21,n=16,look=-12):
    """Leo pressed flat on the windscreen, both fists around the wipers; he travels with the car. The car has to stand at (0, RY)."""
    C["glass"]["ws"].hide_render=False; hide("red_wiper"); p=P7.at(C,-2.95,0,0); A.place(f,dict(pos=(p.x,p.y,-.43),rot=-90,seated=True,seat=-.43+2.02)); A.upd(); base=A.snap(f)
    G=lambda x:P7.at(C,-1.16,x*1.42,3.62)      # his fists hold on to the wipers (script: "clinging flat to windshield wiper")
    for i in range(n):
        t=i*step; j=(1,-1)[i%2]; A.load(f,base); f.torso.rotation_euler=RD(-50,4*j,0); f.head.rotation_euler=RD(38,9*j,look); a=20*math.sin(i*2.1); f.legs["L"].rotation_euler.x+=rad(-24+a); f.legs["R"].rotation_euler.x+=rad(-24-a); f.legs["L"].rotation_euler.y+=rad(7); f.legs["R"].rotation_euler.y-=rad(7); A.upd(); [hand(f,q,G(x),(.35,x*.6,.8),(-1,0,.1)) for q,x in (("R",-1),("L",1))]; s.pose(f,t)
    dk=FS.pmat("e11_blade","#0E0F12",.45,.1); sv=FS.pmat("e11_arm","#C2C7CE",.3,.2,metallic=.6); IV=C["body"].matrix_world.inverted()
    for x in (1,-1):      # the wipers sit on the car: hinge at the foot of the glass, blade up to his fist and a little past it
        h=P7.at(C,-1.62,x*1.60,2.50); g=G(x)+V(-.02,0,-.02); u=(g-h).normalized(); e=g+V(.62,-x*.10,.86); sd=u.cross(V(-1,0,.5)).normalized()
        for nm,P_,r,m in (("arm",[h,h.lerp(g,.45)+V(.20,x*.05,-.03),h.lerp(g,.8)+V(.05,0,0)],.05,sv),("blade",[h.lerp(g,.75)+V(.05,0,0),h.lerp(g,.85),g,g.lerp(e,.5)+V(-.10,0,.05),e],.075,dk),("spine",[h.lerp(g,.85),g+V(-.08,0,.06),g.lerp(e,.5)+V(-.18,0,.13),e+V(-.06,0,.08)],.04,sv),("hinge",[h-sd*.16,h,h+sd*.16],.11,dk)): w=tube(f"wip_{nm}{x}",P_,r,m); w.parent=C["body"]; w.matrix_parent_inverse=IV
    d.root.matrix_world=__import__("mathutils").Matrix.Translation(V(0,0,-.42))@d.root.matrix_world; s.P.pop(d.name,None)      # the driver sits lower, his hard hat stays under the roof; his legs would stick out below, his elbow through the door
    [setattr(o,"hide_render",True) for q in "LR" for l in (d.legs[q],d.arms[q]) for o in [l,*l.children_recursive]]
    A.upd(); f.root.parent=C["body"]; f.root.matrix_parent_inverse=C["body"].matrix_world.inverted(); s.face(d,-9,"confused")
def drive(s,C,f,d,X,x0,lights=((-10,-6,4.6,240),(-7,-1.2,3.4,80))):
    """X(t) = where the car is on the street; two face lights travel along"""
    s.hooks.append(lambda t:(P7.place(C,X(t),RY+.10*math.sin(t*9),1.2*math.sin(t*7)),P7.roll(C,X(t)-x0,0),P7.brake(C,0.))); A.upd()
    for q,(x,y,z,e) in zip((f,d),lights): o=P7.facelight(s.S,q,P7.at(C,x,y,z),e); o.parent=C["obj"]; o.matrix_parent_inverse=C["obj"].matrix_world.inverted()
def i2(s):      # full speed down the avenue, Leo flat on the windscreen
    C,d=red_car(s,24); hide("post3","post4","suv","sedan"); f=CK.make("leo"); P7.place(C,0,RY,0); A.upd(); X=lambda t:20-13.5*t
    flat_on_glass(s,C,f,d); talk(s,f,"terrified_shout","1110"); eye=(X(1)-10,-33,4); s.light(eye,(X(1),-28,3)); drive(s,C,f,d,X,20)
    [s.hooks.append(rocket_burst(f"if{i}",FW[i%5],(X(.4*i+.3)+17,RY+(6,-3,9,1,-6,4,8,0)[i],15+2*(i%3)),.4*i-.35,4.5,16,1.3,(-1,-.4,0),1.6)) for i in range(8)]
    for i in range(16): t=i*.2; x=X(t); k=sm(t/2.6); s.C.append((t,V(x-11.5-3*k,RY-5.6,3.6),V(x-1.2,RY,2.7),32))
def i3(s):      # the car shoots off through the green light towards the camera
    C,d=red_car(s,24); hide("post3","post4","post1","suv","sedan"); sg,setc=signal(s,-17.6); setc("green"); f=CK.make("leo"); P7.place(C,0,RY,0); A.upd(); X=lambda t:-11-9*t-14*t*t
    flat_on_glass(s,C,f,d,.17); s.face(f,-9,"disbelief"); s.light((-25,-33,4),(-13,-28,3)); drive(s,C,f,d,X,-11)
    [s.hooks.append(rocket_burst(f"ig{i}",FW[i%5],(12,RY+(4,-5,8,0,-3)[i],15+2.5*(i%3)),.36*i-.4,5.5,16,1.3,(-1,-.2,0),1.6)) for i in range(5)]
    for i in range(12): t=i*.2; s.C.append((t,V(-30.5,RY-5.0,1.9),V(X(t)-1.5,RY,mix(4.4,3.0,sm(t/.9))),mix(33,27,sm(t/.9))))
def i4(s):      # from high above in front: the road races away under him
    C,d=red_car(s,24); hide("post3","post4","suv","sedan"); f=CK.make("leo"); P7.place(C,0,RY,0); A.upd(); X=lambda t:24-15*t
    [setattr(o,"hide_render",True) for o in bpy.data.objects["CUSTOMER1_hat"].children_recursive]      # from above the hard hat pokes through the roof
    flat_on_glass(s,C,f,d,.15); talk(s,f,"disbelief","1110"); s.light((X(1.15)-9,-34,7),(X(1.15),-28,3)); drive(s,C,f,d,X,24,((-9,-4,9,420),(-5,-6,3.4,80)))
    for i in range(14): t=i*.17; x=X(t); q=.12*math.sin(t*13); s.C.append((t,V(x-8.6+1.2*t,RY-2.6+q,10.6-.5*t),V(x-1.2,RY+.1+q,2.5),32))
ALL={k:v for k,v in globals().items() if len(k)==2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v)}
KIND=dict(f1="kitchen",f3="kitchen",f2="street",g1="street",g2="street",g3="street",h1="street",h2="street",h3="street",h5="street",i1="street",i2="street",i3="street",i4="street")
if __name__=="__main__":
    n,fr=sys.argv[1],[int(x) for x in sys.argv[2].split(",")]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 60; s=Shot(KIND.get(n,"room")); s.len=plan.info(n)[0]/plan.FPS; s.off,s.b=plan.info(n)[1:]; ALL[n](s); s.render(n,fr,pct)
