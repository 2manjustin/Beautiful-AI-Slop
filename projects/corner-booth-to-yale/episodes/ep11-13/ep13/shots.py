from h11 import *
import h11
SCR=HERE+"/scr/%s.png"
CK.PRESETS["auntie"]=dict(age="old",body="broad",build=1.08,height=.97,hair="curly",hair_color="#2C2024",skin="light",brows="arc",lashes=True,lips="#C2203A",blush=True,wrinkles=1,glasses="round",glasses_color="#B3282E",outfit="cardigan",color="#7A2E7E",under="#F2D9A8",bottom_color="#2B2638",shoes="#1B1716")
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
    fr=own("s13_frost","#EAF5FF",.30,"#F4FAFF"); W_,D_,H_=1.75,.72,1.12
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
    r=random.Random(seed); m=own("s13_frost","#EAF5FF",.30,"#F4FAFF")
    for i in range(n): o=E.sphere("frost",1,(r.uniform(*box[:2]),r.uniform(*box[2:4]),r.uniform(*box[4:])),m,None,seg=12); k=r.uniform(.10,.30); o.scale=(k*1.6,k,k*rz)
def cold(s,door=True):
    """inside the walk-in freezer. Camera at +y looks out to the door (-y); shelves on both sides"""
    st=FS.pmat("s13_steel","#AFC3D3",.38,.2,metallic=.25); fl=FS.pmat("s13_floor","#8FA6B8",.4,.2); sh=FS.pmat("s13_shelf","#6F8596",.35,.2,metallic=.4); w=bpy.context.scene.world; w.use_nodes=True; q=w.node_tree.nodes["Background"].inputs; q[0].default_value=(.40,.62,.92,1); q[1].default_value=.42
    SK.block("c_floor",(8.4,9,.2),(0,1,-.1),fl,None,0); SK.block("c_ceil",(8.4,9,.2),(0,1,7.1),st,None,0); [SK.block("c_side",(.2,9,7.2),(x*4.2,1,3.5),st,None,0) for x in (1,-1)]
    [SK.block("c_rib",(.06,.10,7),(x*4.06,-3+i*.9,3.5),sh,None,.02) for x in (1,-1) for i in range(10)]
    for z in (1.6,3.4,5.2):
        for x in (1,-1): SK.block("c_shelf",(1.3,6.0,.12),(x*3.35,1.2,z),sh,None,.02)
    r=random.Random(4); C_=("#E9F2FA","#C9D8E4","#D9B98C","#5E8FC4")
    for x in (1,-1):
        for z in (1.66,3.46,5.26):
            for k in range(4): h=r.uniform(.6,1.2); SK.block("c_box",(1.0,1.05,h),(x*3.35,-1.1+k*1.4,z+h/2),FS.pmat("s13_b"+str((k+int(z)+x)%4),C_[(k+int(z)+x)%4],.8,.05),None,.05)
    frost(40,(-4.0,-2.7,-2,4,1.7,6.6),5); frost(40,(2.7,4.0,-2,4,1.7,6.6),6)
    P5.lamp("cl_top","AREA",(0,1.4,6.8),330,(.72,.87,1),3.4,(0,1.0,1.5))
def talk13(*a,**k): talk(*a,**k)
# ---------------------------------------------------------------- hook
def clear(s,x0,x1,y0,y1,z1=3.6):
    """tables and chairs of the set out of the way inside this area (call it before figures and props come in)"""
    H=[]
    def world(o):      # by hand: Blender has not placed the parts of a fresh set yet
        m=o.matrix_basis.copy(); p=o.parent
        while p: m=p.matrix_basis@o.matrix_parent_inverse@m; o=p; p=p.parent
        return m
    for o in bpy.data.objects:
        if o.type!="MESH" or max(o.dimensions)>4: continue
        c=world(o)@(sum((V(*q) for q in o.bound_box),V(0,0,0))/8)
        if x0<c.x<x1 and y0<c.y<y1 and .04<c.z<z1: H.append(o)
    s.hooks.append(lambda t:[(setattr(o,"hide_render",True),setattr(o,"hide_viewport",True)) for o in H])      # the light rig shows hidden furniture again, so this runs for every picture
def aim_head(f,x,z): f.head.rotation_euler=RD(x,0,z)
def fist(f,q): return f.props["hand"+q].matrix_world.translation.copy()
OP=dict(a1=0.,a2=29/30)      # the first two shots are one scene: second of the scene at which each starts
def taxed(s,k):
    """banquet night: he hugs his red envelopes full of cash, Mom pulls one out of the bundle. Both faces and the envelopes in every picture"""
    t0=OP[k]; clear(s,-8.8,-3.4,-8.5,-2.4); lanterns([(-8.4,-.8,5.6,1.1),(-6.3,-.4,6.1,1.),(-4.3,-.8,5.5,1.1)]); X,Y=-5.75,-4.6; T=1.18
    f=CK.make("leo"); A.place(f,dict(pos=(X,Y,0),rot=-6,seated=False)); m=CK.make("mom"); A.place(m,dict(pos=(X-1.95,Y-.35,0),rot=48,seated=False)); G=fan("op",11,1.02,1.25,None,52); gr=FS.pmat("s13_bill","#3E8E4A",.7,.1); lt=FS.pmat("s13_bill2","#A9D8A0",.7,.1); e=env("tug","env",1.02)
    def cash(o,s_): SK.block("bill",(.34*s_,.012,.34*s_),(0,.012,.86*s_),gr,o,.004); E.cyl("bill_c",.09*s_,.014,(0,.004,.93*s_),lt,o,rot=(rad(90),0,0),seg=20)
    [cash(o,1.02) for o in list(G.children)[::2]]; cash(e,1.02)
    tug=lambda t: .16*math.sin(t*13)*(t<T)      # + = towards Mom
    Z0=3.06 if k=="a1" else 2.98      # from the low side camera her hand must not cover her face
    for q in range(34):
        t=-.2+q*.08; u=tug(t); w=sm((t-T)/.16); A.zero(f); f.torso.rotation_euler=RD(5-12*w*(1-sm((t-T-.2)/.4)),0,10*u*6-6*w); f.head.rotation_euler=RD(-2,0,20-10*w); A.upd(); hand(f,"R",loc(f,.66,-1.05,2.35),(-.7,-.5,.2)); hand(f,"L",loc(f,-.66+.0*u,-1.10,2.45),(.7,-.5,.2)); s.pose(f,t-t0)
        A.zero(m); m.torso.rotation_euler=RD(4-6*w,0,-8*u*6+10*w); m.head.rotation_euler=RD(0,0,6); A.upd(); p=V(X-.98-u-.32*w,Y-1.22-.30*w,mix(Z0,2.76,w)); hand(m,"L",p,(.8,-.5,.1)); hand(m,"R",loc(m,.95,-.45,1.9),(0,-.6,-.4)); s.pose(m,t-t0)
    def go(t):
        A.upd(); t=t+t0; w=sm((t-T)/.16); c=(fist(f,"R")+fist(f,"L"))/2; G.location=c+V(.05,-.10,-.30); G.rotation_euler=RD(-6,0,-6); h=fist(m,"L"); e.location=h+V(.20*(1-w)+.02,-.12,(-.80+3.42-Z0)*(1-w)-.42*w); e.rotation_euler=RD(-4,-26*(1-w)+6*w,0)
    s.hooks.append(go); s.face(m,-9,"satisfied"); eye=(-5.8,-11.5,3.9); s.light(eye,(X,Y,3.4),[(X,Y,3.9),(X-1.9,Y,3.8)]); return f,m
def a1(s):      # first picture: Mom has one of his envelopes by the corner already
    f,m=taxed(s,"a1"); s.face(f,-9,"disbelief"); s.camk(0,(-6.3,-10.3,3.75),(-6.42,-4.6,3.18),33); s.camk(1.0,(-6.3,-10.0,3.7),(-6.42,-4.6,3.2),33)
def a2(s):      # she has it, he clutches the rest
    f,m=taxed(s,"a2"); s.face(f,-9,"disbelief"); s.face(f,.24,"terrified"); s.face(f,.75,"disbelief"); s.camk(0,(-4.2,-9.6,2.7),(-6.45,-4.7,3.30),29); s.camk(1.4,(-4.3,-9.2,2.75),(-6.48,-4.7,3.32),29)
def b2(s):      # classmates show their holiday cash on the phone in his hand
    f=seat(s); p=K.get("phone",id="ph",picture=SCR%"cash"); p.scale=(1.5,)*3; f.torso.rotation_euler.x=rad(4); f.head.rotation_euler=RD(12,0,-4)
    for t,z in ((0,.0),(1.8,.05)): h11.hand(f,"R",V(.66,.64,2.32+z),(-.5,-.2,.8),(.8,-.2,.2)); h11.hand(f,"L",loc(f,-.95,-1.05,2.0),(0,-1,0)); s.pose(f,t)
    s.hooks.append(lambda t:(setattr(p,"location",V(.16,.36,2.02+.05*sm(t/1.8))),setattr(p,"rotation_euler",RD(-6,0,-3)))); s.face(f,-9,"sad",None,(0,-2)); eye=(.2,-5,4); s.light(eye,(.15,1.2,3.4),[(.15,1.9,3.9)]); s.camk(0,(.25,-3.0,3.5),(.15,1,3.35),46); s.camk(1.6,(.2,-2.3,3.35),(.15,1,3.2),46)
# ---------------------------------------------------------------- the banquet
def rtable(x,y,seed,n=5,skip=(),near=-99):
    """round table with a red cloth and a turning Lazy Susan"""
    r=random.Random(seed); red=FS.pmat("s13_cloth","#B3141E",.8,.05,mottle=.05); gd=FS.pmat("s13_gold","#E8B63A",.35,.4,metallic=.4); wd=FS.pmat("s13_wood","#7A3E1E",.4,.3); E.cyl("rt_c",1.62,1.0,(x,y,1.34),red,None,seg=36,bevel=.06); E.cyl("rt_g",1.64,.05,(x,y,.90),gd,None,seg=36,bevel=.01); E.cyl("rt_f",.45,.85,(x,y,.42),wd,None,seg=20,bevel=.03)
    z=1.86; g=SK.empty("lazy",(x,y,z)); E.cyl("rt_l",.92,.07,(0,0,.06),wd,g,seg=36,bevel=.02)
    for i,(nm,k) in enumerate((("bowl",.8),("plate",.75),("teapot",.75),("bowl",.7),("plate",.75))): a=i*TAU_/5; p=K.get(nm,parent=g,loc=(.58*math.cos(a),.58*math.sin(a),.10),id=f"lz{x:.0f}{y:.0f}{i}"); p.scale=(k,)*3; nm=="plate" and [E.sphere("fd",.10,(.58*math.cos(a)+r.uniform(-.12,.12),.58*math.sin(a)+r.uniform(-.12,.12),.18),FS.pmat("s13_f"+str(j%3),("#E3A33A","#6FA23A","#D8602E")[j%3],.6,.2),g,seg=10) for j in range(6)]
    G=[]
    for i in range(n):
        if i in skip: continue
        a=TAU_*i/n+seed*.7; px,py=x+2.25*math.cos(a),y+2.25*math.sin(a)
        if py<near: continue      # nobody sits with their back right in front of the camera
        E.cyl("rt_s",.42,1.25,(px,py,.62),wd,None,seg=16,bevel=.03); f=CK.extra(seed*10+i); A.place(f,dict(pos=(px,py,1.3),rot=math.degrees(math.atan2(math.cos(a),-math.sin(a)))*0+(math.degrees(a)-90),seated=True,seat=1.3)); f.show("smile" if i%2 else "huge_grin"); G.append(f)
    return g,G
TAU_=2*math.pi
def lanterns(P):
    for i,(x,y,z,k) in enumerate(P):
        m=own("s13_lan","#D8201C",.55,"#FF3A20"); o=E.sphere("lan",1,(x,y,z),m,None,seg=20); o.scale=(.55*k,.55*k,.46*k); gd=FS.pmat("s13_gold","#E8B63A"); [E.cyl("lan_c",.26*k,.10*k,(x,y,z+q*.45*k),gd,None,seg=16,bevel=.01) for q in (1,-1)]; E.cyl("lan_t",.03*k,.55*k,(x,y,z-.75*k),gd,None,seg=8); E.cyl("lan_w",.012,3,(x,y,z+1.9),gd,None,seg=6)
def spin(s,L,v=70): s.hooks.append(lambda t:[setattr(g,"rotation_euler",(0,0,rad(v*t*(1 if i%2 else -1)))) for i,g in enumerate(L)])
def bob(s,G):
    Z=[(f,f.torso.rotation_euler.copy(),f.head.rotation_euler.copy()) for f in G]; s.hooks.append(lambda t:[(setattr(f.torso.rotation_euler,"x",a.x+rad(4*math.sin(t*6+i*1.7))),setattr(f.head.rotation_euler,"z",b.z+rad(12*math.sin(t*3.1+i*2.3)))) for i,(f,a,b) in enumerate(Z)])
def b3(s):      # 200 guests under the red lanterns
    L_=[rtable(x,y,k,5,(0,) if k==1 else (),-6.9) for k,(x,y) in enumerate(((-6.0,-4.6),(-2.4,-7.0),(-7.4,1.0)),1)]; spin(s,[a for a,_ in L_]); bob(s,[f for _,G in L_ for f in G]); lanterns([(-6.6,-6.0,5.6,1.25),(-3.0,-5.0,5.9,1.15),(-5.0,-1.0,5.7,1.1),(-1.4,-2.0,5.6,1.),(-8.4,-2.4,5.8,1.)]); g=SK.empty("gs",(-4.2,-2.4,5.35)); SK.block("gs_b",(2.7,.10,1.45),(0,.06,.70),FS.pmat("s13_gold","#E8B63A"),g,.03); card("gs_f",2.6,1.35,"guests",g,.8).location.z=.03; [E.cyl("gs_w",.02,2.2,(x,.05,2.5),FS.pmat("s13_gold","#E8B63A"),g,seg=6) for x in (-1,1)]
    f=CK.make("leo"); apron(f); A.place(f,dict(pos=(-4.3,-7.4,0),rot=4,seated=False))      # Leo dodges through the middle, envelopes bulge out of his apron
    for i in range(28):
        t=i*.1; w=math.sin(t*12)*26; A.zero(f); f.root.location=V(-4.6+.45*math.sin(t*2.2),-7.9+.55*t,.10*abs(math.sin(t*12))); f.legs["R"].rotation_euler.x=rad(w); f.legs["L"].rotation_euler.x=rad(-w); f.torso.rotation_euler=RD(8,6*math.sin(t*2.2+1.2),0); f.head.rotation_euler=RD(0,0,26*math.sin(t*4)); A.upd(); hand(f,"R",loc(f,.85,-1.0,1.95),(-.6,-.4,.3),(.3,-1,.2)); hand(f,"L",loc(f,-.85,-1.0,1.95),(.6,-.4,.3),(-.3,-1,.2)); s.pose(f,t)
    s.face(f,-9,"uhoh"); s.face_light(f,(-4.4,-12.5,4.6),120)
    s.hooks.append(lambda t:setattr(g.rotation_euler,"y",rad(2*math.sin(t*4)))); eye=(-4.4,-12.9,5.6); s.light(eye,(-4.4,-3,2.6),[(-4.4,-4,3)]); s.camk(0,(-4.7,-12.9,5.4),(-4.4,-3.2,3.2),25); s.camk(2.6,(-4.2,-12.3,5.2),(-4.4,-3.2,3.2),26)
def lamp(at,to,e,size=1.6,col=(1,.93,.84)):
    """a plain lamp inside the room, near the face: the lamps behind the camera wall do not reach it when filmed"""
    l=bpy.data.lights.new("fill13","AREA"); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new("fill13",l); bpy.context.scene.collection.objects.link(o); o.location=at; o.rotation_mode="QUATERNION"; o.rotation_quaternion=(V(*to)-V(*at)).to_track_quat("-Z","Y"); return o
def b1(s):      # behind the register: FAFSA, due 11:59 PM, 12 percent
    [setattr(o,"hide_render",True) or setattr(o,"hide_viewport",True) for o in bpy.data.objects if o.name.startswith(("kit_soffit","hood"))]      # hangs right in front of the lens here
    f=CK.make("leo"); A.place(f,dict(pos=(-9.12,.55,.22),rot=-90,seated=False))
    for q,(l,z) in enumerate(((3,4),(5,-5),(3,4),(6,-4),(4,3))): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(6,0,z); A.upd(); [hand(f,h,V(-10.72,.55+y,CT+.55),(-.6,-.7*(1 if y>0 else -1),.2)) for h,y in (("R",-1.02),("L",1.02))]; s.pose(f,q*.6)
    s.face(f,-9,"uhoh",None,(0,-2)); s.face(f,1.2,"disbelief")
    g,sp=lap("fafsa12a",at_=(-10.95,.55,CT),rot=-90,pics=("fafsa12b",),open=106); blink(s,sp,"fafsa12a","fafsa12b",.46,.30); lanterns([(-8.2,-.7,4.4,.8),(-7.8,1.9,4.6,.8)]); eye=(-12.7,.55,3.5); s.light(eye,(-10.9,.55,2.7),[(-11,.55,2.7)]); s.camk(0,(-13.1,.72,3.80),(-10.4,.55,3.30),25); s.camk(2.3,(-12.9,.62,3.75),(-10.4,.55,3.28),25)
def _apron_shot(s):      # his apron pocket bulges with red envelopes
    f=CK.make("leo"); A.place(f,dict(pos=(-6.0,-4.6,0),rot=6,seated=False)); apron(f); lanterns([(-8.2,-1.0,5.5,1.1),(-4.4,-.6,5.8,1.1)])
    for i,t in enumerate((0,.25,.5,.75,1.0,1.4,2.4)): A.zero(f); k=i%2; f.torso.rotation_euler.x=rad(4+3*k); f.head.rotation_euler=RD(14 if t<.8 else 0,0,-10 if t<.8 else 16); A.upd(); hand(f,"R",loc(f,1.12,-.80,1.80-.10*k),(-.6,-.4,.3),(.3,-1,.2)); hand(f,"L",loc(f,-1.12,-.80,1.80+.06*k),(.6,-.4,.3),(-.3,-1,.2)); s.pose(f,t)
    s.face(f,-9,"proud"); s.face(f,.85,"uhoh"); eye=(-5.6,-11,3.8); s.light(eye,(-6,-4.6,3.4),[(-6,-4.6,3.8),(-6,-4.6,2.4)]); s.camk(0,(-5.7,-10.6,3.4),(-6.0,-4.6,2.45),42); s.camk(2.4,(-5.7,-10.2,3.5),(-6.0,-4.6,2.85),40)
# ---------------------------------------------------------------- the scheme
def c1(s):      # Mom eyes the apron with her polite smile, he covers the envelopes with both hands
    clear(s,-8.8,-3.4,-8.5,-2.4); f=CK.make("leo"); A.place(f,dict(pos=(-5.0,-5.2,0),rot=-14,seated=False)); apron(f); m=CK.make("mom"); A.place(m,dict(pos=(-7.55,-3.9,0),rot=42,seated=False)); lanterns([(-8.6,-.6,5.6,1.1),(-5.4,-.4,5.8,1.1)])
    for t,z,l,c in ((0,6,2,0),(.45,6,3,0),(.70,-36,5,0),(1.25,-36,5,0),(1.42,-30,12,1),(1.8,8,8,1),(2.1,-34,9,1),(2.7,-30,7,1),(3.5,-34,9,1)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(0,0,z); A.upd(); [hand(f,q,loc(f,x*mix(1.22,.62,c),mix(-.45,-1.22,c),mix(1.75,1.78,c)),(-x*.8*c,-.6+.4*c,.1),(0,-1*c,1-.8*c)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    for t,z,b in ((0,0,0),(.5,4,0),(.9,14,1),(1.4,14,1),(1.9,18,1.6),(2.6,10,1.2),(3.5,18,1.6)): A.zero(m); m.torso.rotation_euler=RD(4+7*b,0,0); m.head.rotation_euler=RD(z*.8,0,-2); A.upd(); hand(m,"R",loc(m,.28,-1.0,2.5),(-.8,-.2,.3)); hand(m,"L",loc(m,-.28,-1.02,2.45),(.8,-.2,.3)); s.pose(m,t)
    s.face(m,-9,"satisfied",gaze=(1.5,-1.5)); s.face(f,-9,"proud"); s.face(f,.66,"uhoh",gaze=(-2,0)); eye=(-5.2,-12,4); s.light(eye,(-6.2,-4.6,3.6),[(-5.0,-5.2,3.9),(-7.5,-3.9,3.9)]); s.camk(0,(-5.4,-12.6,3.7),(-6.15,-4.6,2.75),34); s.camk(3.2,(-5.7,-11.6,3.7),(-6.2,-4.6,2.85),34)
def c2(s):      # he buries the stack behind the dumplings
    cold(s); f=CK.make("leo"); A.place(f,dict(pos=(.10,-.55,0),rot=180,seated=False)); apron(f,0); SK.block("c_tab",(5.2,1.7,.14),(0,1.25,1.66),FS.pmat("s13_shelf","#6F8596"),None,.03); st=FS.pmat("s13_door","#9FB1BF",.32,.3,metallic=.35); SK.block("c_back",(8.4,.3,7.2),(0,-2.4,3.5),st,None,0); [SK.block("c_rib",(.07,.10,7),(-3.6+i*.9,-2.2,3.5),FS.pmat("s13_shelf","#6F8596"),None,.02) for i in range(9)]
    b=SK.empty("dbox",(.05,1.75,1.73)); b.rotation_euler.z=math.pi; SK.block("dbox_b",(2.3,.62,1.18),(0,.32,.59),FS.pmat("s13_db","#EAF5FF",.7,.1),b,.05); card("dbox_f",2.2,1.10,"dump",b,.7).location.z=.04; frost(16,(-2.4,2.4,.7,2.0,1.72,1.80),8,.4); e=fan("st",12,.92,.75,None,36); T=s.b.get("bury",1.0)
    for t,p,l in ((0,V(0,.50,2.95),4),(.3,V(0,.55,3.10),2),(T-.25,V(0,.60,3.15),6),(T,V(0,.72,2.35),20),(T+.25,V(0,.72,2.30),20),(T+.6,V(0,.55,2.9),8),(4,V(0,.55,2.9),6)):
        A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(-l*.5,0,0 if t<T+.4 else 22); A.upd(); [hand(f,q,p+V(-x*.80,-.15,-.05),(x*.9,.35,.2),(0,-.3,1)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    def go(t): A.upd(); p=(f.props["handR"].matrix_world.translation+f.props["handL"].matrix_world.translation)/2; e.location=p+V(0,.10,-.22) if t<T+.12 else V(0,1.02,1.30); e.rotation_euler.z=math.pi
    s.hooks.append(go); s.face(f,-9,"proud"); s.face(f,T+.5,"weak_smile",gaze=(2,0)); P5.lamp("fc","AREA",(1.6,5.6,5.0),150,(.88,.95,1),1.6,(0,-.5,3.4)); s.camk(0,(.5,6.6,3.7),(.05,.4,3.42),35); s.camk(3.4,(.3,5.8,3.7),(.05,.4,3.42),35)
# ---------------------------------------------------------------- the work
def duck(name="duck"):
    g=SK.empty(name,(0,0,0)); st=FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8); d=FS.pmat("s13_duck","#9C4A16",.22,.6); gn=FS.pmat("s13_green","#5F9A3A",.7,.1); o=E.sphere("dk_p",1,(0,0,.05),st,g,seg=32); o.scale=(1.15,.80,.07)
    for a,b in (((.62,.40,.34),(0,0,.36)),((.24,.20,.20),(.62,0,.62)),((.20,.17,.17),(.80,0,.86))): o=E.sphere("dk_b",1,b,d,g,seg=24); o.scale=a
    o=E.sphere("dk_bk",1,(1.02,0,.86),FS.pmat("s13_beak","#E0A03A",.5,.2),g,seg=14); o.scale=(.14,.09,.05); [setattr(E.sphere("dk_l",1,(-.28,y*.36,.30),d,g,seg=18),"scale",(.30,.13,.15)) for y in (1,-1)]; [setattr(E.sphere("dk_g",1,(.92*math.cos(a),.62*math.sin(a),.13),gn,g,seg=10),"scale",(.16,.12,.07)) for a in [TAU_*i/11 for i in range(11)]]; return g
def d1(s):      # the duck platter past the turning tables
    clear(s,-9.8,-.6,-8.6,1.4); L_=[rtable(-7.7,-2.9,4,5,(),-3.4),rtable(-2.4,-2.9,6,5,(),-3.4)]; spin(s,[a for a,_ in L_],150); bob(s,[q for _,G in L_ for q in G]); f=CK.make("leo"); A.place(f,dict(pos=(-5.2,0,0),rot=0,seated=False)); apron(f,0); base=V(-5.2,-3.9,0); d=duck(); d.scale=(.80,)*3; lanterns([(-7.4,-3.2,5.5,1.),(-3.0,-3.4,5.7,1.),(-5.2,1.4,5.6,1.1)])
    Z=s.len+.1
    for i in range(int(Z/.10)+1): t=i*.10; A.load(f,A.snap(f)); A.zero(f); run(f,t,base,V(-5.2,-6.3,0),Z*1.05); f.root.location.x=-5.2+.35*math.sin(t*4); f.torso.rotation_euler.y=rad(7*math.sin(t*4+.8)); A.upd(); hand(f,"R",loc(f,1.30,-1.0,4.95),(0,-.3,1),(0,1,0),"flat"); hand(f,"L",loc(f,-1.5,-.75,2.45),(-.35,-1,.1)); s.pose(f,t)
    s.hooks.append(lambda t:(A.upd(),setattr(d,"location",f.props["handR"].matrix_world.translation+V(.30,-.02,.86)),setattr(d,"rotation_euler",RD(5*math.sin(t*9),6*math.cos(t*7),180)))); s.face(f,-9,"focused"); s.face(f,.7,"frantic"); eye=(-5.0,-12.6,4.4); s.light(eye,(-5.2,-3,3.8),[(-5.2,-3,4)]); s.camk(0,(-4.8,-12.55,4.8),(-5.0,-1,3.3),29); s.camk(2.4,(-4.8,-12.55,4.7),(-4.95,-4.5,3.5),28)
def d2(s):      # tax numbers behind the register
    [setattr(o,"hide_render",True) or setattr(o,"hide_viewport",True) for o in bpy.data.objects if o.name.startswith("hood")]      # it hung right in front of the lens
    f=CK.make("leo"); A.place(f,dict(pos=(-12.35,.55,-.25),rot=90,seated=False)); g,sp=lap("fafsa52",at_=(-10.85,.55,CT),rot=-90,pics=("fafsa60","fafsa68"),open=106); T=s.b.get("up",1.0); s.hooks.append(lambda t:sp("fafsa52" if t<T*.55 else "fafsa60" if t<T else "fafsa68")); d=duck(); d.location=(-10.9,2.35,CT); d.rotation_euler.z=rad(250); d.scale=(.8,)*3
    for i in range(26): t=i*.10; A.zero(f); f.torso.rotation_euler.x=rad(10); A.upd(); [hand(f,q,V(-11.42,.55+x*.42,CT+.34+.16*((i+j)%2)),(1,-.10*x,-.5),(0,0,1),"flat") for j,(q,x) in enumerate((("R",1),("L",-1)))]; s.pose(f,t)
    own_={o for q in "RL" for o in zs(f.arms[q])}; [setattr(o,"hide_render",True) or setattr(o,"hide_viewport",o.type=="MESH") for o in f.root.children_recursive if o not in own_]; lanterns([(-8.2,-.7,4.4,.8),(-7.8,1.9,4.6,.8)])
    eye=(-12.9,.55,3.9); s.light(eye,(-10.9,.55,2.7),[(-11,.55,2.7)]); s.camk(0,(-12.35,.60,4.60),(-10.95,.57,2.78),28); s.camk(2.4,(-12.2,.58,4.50),(-10.95,.57,2.80),28)
# ---------------------------------------------------------------- the kitchen
FX,FY=-3.7,2.3
def kset(s,openq=1.):
    """kitchen with the steel front of the walk-in freezer on the left, floor free"""
    [o and [setattr(q,"hide_render",True) or setattr(q,"hide_viewport",q.type=="MESH") for q in zs(o) if q.type!="LIGHT"] for o in (s.S["desk"],s.S["dress8"],s.S["printer"],s.S["phone"]["obj"])]; gone("p6_prep","wtray","p6_tab")
    st=FS.pmat("s13_door","#9FB1BF",.32,.3,metallic=.35); dk=FS.pmat("s13_in","#CFE6F7",.8,0); sh=FS.pmat("s13_shelf","#6F8596",.35,.2,metallic=.4); [SK.block("f_fr",a,b,st,None,.05) for a,b in (((1.0,.4,6.4),(FX-1.95,FY,3.2)),((1.0,.4,6.4),(FX+1.95,FY,3.2)),((2.9,.4,.9),(FX,FY,5.95)))]; SK.block("f_side",(.2,2.0,6.4),(FX+2.4,FY+1.0,3.2),st,None,.03); m=own("s13_glow","#BFE4FF",.55,"#BFE4FF"); SK.block("f_bk",(3.0,.1,5.6),(FX,FY+1.7,2.8),m,None,0)
    [SK.block("f_sh",(2.8,.8,.10),(FX,FY+1.2,z),sh,None,.02) for z in (1.4,2.9,4.4)]; [SK.block("f_bx",(.75,.6,.7),(FX-.9+i*.9,FY+1.15,z+.40),FS.pmat("s13_b"+str(i),("#E9F2FA","#C9D8E4","#D9B98C")[i],.8,.05),None,.04) for i in range(3) for z in (1.4,2.9)]; frost(14,(FX-1.4,FX+1.4,FY-.3,FY+.1,5.3,5.6),7)
    bpy.data.objects["p6_k_top"].data.energy=950
    D=SK.empty("f_dr",(FX-1.45,FY-.22,0)); SK.block("f_door",(2.9,.24,5.4),(1.45,-.02,2.75),st,D,.06); SK.block("f_h",(.16,.2,1.0),(2.6,-.22,2.8),sh,D,.05); D.rotation_euler.z=-rad(openq*118); return D
def auntie_hold(d,G,p,tw=0): hand(d,"R",p+V(.88,.05,.42),(-.8,0,.5),(0,-.2,1)); hand(d,"L",p+V(-.88,.05,.42),(.8,0,.5),(0,-.2,1))
def e1(s):      # Auntie marches out of the walk-in with the frozen brick held high
    D=kset(s); d=CK.make("auntie"); A.place(d,dict(pos=(FX,FY,0),rot=14,seated=False)); G=ice(s=.92); P0,P1=V(FX+.05,FY-.3,0),V(-2.1,-1.7,0); Z=max(.8,s.len*.75)
    for i in range(int((s.len+.3)/.1)+1):
        t=i*.1; u=min(1,t/Z); A.zero(d); d.root.location=P0.lerp(P1,u)+V(0,0,.10*abs(math.sin(t*11))*(u<1)); d.root.rotation_euler.z=rad(20*(1-u)+10); w=math.sin(t*11)*(28 if u<1 else 0); d.legs["R"].rotation_euler.x=rad(w); d.legs["L"].rotation_euler.x=rad(-w); d.torso.rotation_euler.x=rad(3); d.head.rotation_euler=RD(-2,0,10*math.sin(t*4)); A.upd(); auntie_hold(d,G,loc(d,0,-.62,5.35)); s.pose(d,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(d.props["handR"].matrix_world.translation+d.props["handL"].matrix_world.translation)/2+V(0,-.05,.50)),setattr(G,"rotation_euler",(0,0,d.root.rotation_euler.z)))); s.puff=[]; talk(s,d,"confused","1305"); s.face_light(d,(-.8,-8,4.6),150); d.root.location=P1; A.upd(); s.face_light(d,(-1.3,-5.7,4.4),110); lamp((-1.9,-5.6,5.3),(-2.1,-1.7,3.9),130); s.camk(0,(-1.4,-6.2,3.9),(-3.2,1,4.2),25); s.camk(1.8,(-1.2,-6.3,3.9),(-2.4,-1,4.2),25)
def e2(s):      # close: the brick beside her confused face
    D=kset(s); d=CK.make("auntie"); A.place(d,dict(pos=(-2.1,-1.7,0),rot=8,seated=False)); G=ice(s=.92)
    for i in range(12): t=i*.24; k=i%2; A.zero(d); d.torso.rotation_euler=RD(4+2*k,0,0); d.head.rotation_euler=RD(-4,4*(1 if k else -1),(-14,10)[(i//2)%2]); A.upd(); p=loc(d,.05,-1.05,1.72+.06*k); auntie_hold(d,G,p); s.pose(d,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(d.props["handR"].matrix_world.translation+d.props["handL"].matrix_world.translation)/2+V(0,-.10,-.38)),setattr(G,"rotation_euler",(0,0,rad(8+4*math.sin(t*5)))))); talk(s,d,"disbelief","1305"); s.face_light(d,(-1.4,-5.6,4.3),130); lamp((-2.3,-5.6,5.2),(-2.1,-1.8,3.2),130); s.camk(0,(-1.7,-6.3,3.5),(-2.1,-1.8,2.95),35); s.camk(2.6,(-1.8,-6.0,3.5),(-2.1,-1.8,3.0),36)
def plates(s,T,p0,n=5):
    st=FS.pmat("kit_steel","#B9BBC0",.25,.2,metallic=.8); r=random.Random(3); O=[(SK.block("tr",(1.5,1.0,.07),(0,0,0),st,None,.03),V(1.4,-1.2,1.5),(200,90,40))]+[(E.cyl("pl",.34,.05,(0,0,0),FS.pmat("s13_pl","#F3F0E8",.3,.4),None,seg=24,bevel=.015),V(r.uniform(-.5,2.4),r.uniform(-2.2,.2),r.uniform(1.2,3.4)),(r.uniform(-300,300),r.uniform(-300,300),0)) for _ in range(n)]
    def go(t):
        for i,(o,v,w) in enumerate(O): k=max(0,t-T); q=V(*p0)+V(.18*(i-2)*(i>0),0,.10*i)+v*k+V(0,0,-3.2*k*k); q.z=max(.05,q.z); o.location=q; o.rotation_euler=RD(w[0]*k,w[1]*k,w[2]*k) if q.z>.06 else RD(0,0,30*i)
    s.hooks.append(go)
def f1(s):      # drops the tray and launches himself at the brick in Auntie's hands
    D=kset(s,.9); d=CK.make("auntie"); A.place(d,dict(pos=(-1.75,1.2,0),rot=52,seated=False)); G=ice(s=.86); hand(d,"R",loc(d,.80,-.95,2.75),(-.8,0,.5),(0,-.2,1)); hand(d,"L",loc(d,-.80,-.95,2.75),(.8,0,.5),(0,-.2,1)); s.pose(d,0); s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(fist(d,"R")+fist(d,"L"))/2+V(.03,-.05,-.40)),setattr(G,"rotation_euler",(0,0,rad(52)))))
    f=CK.make("leo"); A.place(f,dict(pos=(3.2,-1.6,0),rot=-58,seated=False)); apron(f,0); T=.22; plates(s,T,(2.0,-1.2,2.7),6)
    for t,x,z,l,a in ((0,3.3,0,4,0),(T,3.15,0,12,0),(T+.25,2.95,.15,24,1),(T+.6,2.65,.75,40,1),(T+1.1,2.25,.95,50,1),(2.4,1.7,.85,54,1)):
        A.zero(f); f.root.location=(x,-.2,z); f.root.rotation_euler=(rad(l),0,rad(-58)); f.head.rotation_euler=RD(-l*.80,0,26*a); A.upd()
        if a: f.legs["R"].rotation_euler.x=rad(18); f.legs["L"].rotation_euler.x=rad(-14); A.upd(); R3=f.root.matrix_world.to_3x3(); [hand(f,q,loc(f,x_*.95,-1.55,3.75-.5*(q=="R")),R3@V(0,-.6,1),R3@V(0,1,0)) for q,x_ in (("R",1),("L",-1))]
        else: [hand(f,q,V(2.0+x_*.42,-1.2+x_*.25,2.72),(-.6,-.5,0),(0,0,1)) for q,x_ in (("R",1),("L",-1))]
        s.pose(f,t)
    talk(s,f,"terrified_shout","1306"); s.face(d,-9,"confused"); s.face_light(d,(-.4,-7,4.4),110); s.face_light(f,(-1.2,-4.6,1.6),190); s.camk(0,(.2,-6.4,3.3),(.75,-.2,2.75),20); s.camk(T+.3,(.1,-6.4,3.2),(.55,-.2,2.75),20); s.camk(1.7,(0,-6.4,3.1),(.35,-.2,2.75),21)
def f2(s):      # two inches short: the brick goes to Mom above him
    D=kset(s,.6); d=CK.make("auntie"); A.place(d,dict(pos=(-2.75,.5,0),rot=62,seated=False)); m=CK.make("mom"); A.place(m,dict(pos=(1.35,.6,0),rot=-58,seated=False)); f=CK.make("leo"); A.place(f,dict(pos=(3.8,-1.5,0),rot=-90,seated=False)); apron(f,0); G=ice(s=.86); T=s.b.get("miss",1.1); pass
    PA_,PM=V(-1.35,-.25,2.55),V(.05,-.15,2.65)
    for t,u in ((0,0),(T-.45,0),(T,1),(T+.3,1),(4,1)):
        p=PA_.lerp(PM,u); A.zero(d); d.torso.rotation_euler.x=rad(4+8*u); d.head.rotation_euler.x=rad(2); A.upd()
        if t<=T: hand(d,"R",p+V(-.55,-.35,-.05),(1,.1,.1)); hand(d,"L",p+V(-.75,.40,-.05),(1,-.1,.1))
        else: [hand(d,q,loc(d,x*.9,-.7,2.7),(0,-.6,.6)) for q,x in (("R",1),("L",-1))]
        s.pose(d,t); A.zero(m); m.torso.rotation_euler.x=rad(6); A.upd(); q_=PM if t>=T-.45 else V(.6,-.2,2.2); hand(m,"L",q_+V(.55,-.38,-.05),(-1,.1,.1)); hand(m,"R",q_+V(.75,.40,-.05),(-1,-.1,.1)); s.pose(m,t)
    s.hooks.append(lambda t:(setattr(G,"location",PA_.lerp(PM,sm((t-T+.45)/.45))+V(0,0,-.42)),setattr(G,"rotation_euler",(0,0,rad(4)))))
    for t,x,z in ((0,4.6,.95),(T*.6,3.6,.75),(T,2.85,.42),(T+.35,2.55,.36),(4,2.45,.36)):
        A.zero(f); f.root.location=(x,-1.75,z); f.root.rotation_euler=(rad(84),0,rad(-90)); f.head.rotation_euler=RD(-78,48,0); A.upd(); R3=f.root.matrix_world.to_3x3(); hand(f,"R",loc(f,.62,-.9 if t<=T+.5 else -.45,5.05),R3@V(0,-.4,1),R3@V(0,1,0)); hand(f,"L",loc(f,-.62,-.5 if t<=T else -.15,5.0),R3@V(0,-.2,1),R3@V(0,1,0)); s.pose(f,t)
    talk(s,f,"terrified_shout","1306"); s.face(f,T+1.6,"exhausted") if 0 else None; s.face(d,-9,"confused"); s.face(m,-9,"satisfied"); eye=(0,-9,3.2); s.face_light(m,(0,-7,4.4),110); s.face_light(d,(-.4,-7,4.4),110); s.face_light(f,(-2.0,-5.2,1.9),240); s.camk(0,(-.2,-6.35,3.1),(-.25,-.6,2.35),25); s.camk(T,(-.2,-6.3,2.8),(-.25,-.6,2.25),25); s.camk(4,(-.1,-6.2,2.8),(-.2,-.6,2.3),26)
def ladle(name="ladle"):
    g=SK.empty(name,(0,0,0)); w=FS.pmat("s13_wood2","#B9783F",.55,.15); E.cyl(name+"_s",.055,1.7,(0,0,.65),w,g,seg=14,bevel=.02); o=E.sphere(name+"_b",1,(0,0,1.62),w,g,seg=22); o.scale=(.27,.27,.17); o=E.sphere(name+"_d",1,(0,0,1.74),FS.pmat("s13_wood3","#7E4B22",.6,.1),g,seg=18); o.scale=(.20,.20,.07); return g
def mom_g(s,close):
    kset(s,.15); m=CK.make("mom"); A.place(m,dict(pos=(0,-.4,0),rot=6,seated=False)); G=ice(s=.62); L_=ladle(); pass
    SK._mesh('safenote',[(x,2.06,z) for x,z in ((-2.42,4.18),(-1.30,4.18),(-1.30,5.47),(-2.42,5.47))],[(0,1,2,3)],K.pic(SCR%'safekeeping',.35,.7),None,None,[(0,0),(1,0),(1,1),(0,1)])      # background joke on the fridge
    SK.block("g_tab",(2.6,1.6,1.55),(-2.35,-2.2,.775),FS.pmat("s13_steel2","#A9B4BC",.35,.2,metallic=.4),None,.05); lap("fafsa68",at_=(-2.25,-2.2,1.55),rot=16,open=106); T=s.b.get("tuck",.25); T2=s.b.get("point",1.6)
    for i,(t,u,v) in enumerate(((0,0,0),(T,1,0),(T+.15,.9,0),(T2-.12,1,0),(T2,1,1),(T2+.12,1,.9),(T2+.5,1,1),(T2+.75,1,.86),(T2+1.0,1,1),(6,1,1)) if not close else ((0,1,1),(.35,1,.9),(T2-.16,1,.72),(T2,1,1.06),(T2+.14,1,.92),(T2+.5,1,1),(T2+.75,1,.8),(T2+.9,1,1.04),(6,1,1))):
        A.zero(m); m.torso.rotation_euler=RD(3+3*v,0,-6*v); m.head.rotation_euler=RD(2,0,-16*v); A.upd(); hand(m,"R",loc(m,mix(.50,.56,u),-1.15,mix(2.2,1.75,u)),(-.25,-1,.05),(0,0,1),"flat"); hand(m,"L",loc(m,mix(-1.05,-1.05,v),mix(-.7,-1.25,v),mix(2.2,3.05,v)),(-.35*v,-.9,.15) if v else (0,-.7,.6)); s.pose(m,t)
    def go(t):      # the brick stands on her open palm
        A.upd(); u=sm(t/T); G.location=m.props["handR"].matrix_world.translation+V(0,-.16,.14); G.rotation_euler=(0,0,m.root.rotation_euler.z+rad(8*u)); h=m.props["handL"].matrix_world.translation; k=1 if close else sm((t-T2+.12)/.12); d_=V(0,-.15,1).lerp(V(-.80,-.42,-.12),k).normalized(); L_.location=h+V(0,-.10,0)-d_*.25; L_.rotation_mode="QUATERNION"; L_.rotation_quaternion=d_.to_track_quat("Z","Y")
    if close:      # his hand comes up from the floor with the very last envelope; on "over" it lands on top of the brick
        f=CK.make("leo"); A.place(f,dict(pos=(-.05,-3.05,-1.40),rot=180,seated=False)); O_=s.b.get("over",.80); eL=env("lastenv","env",.72); P0,P1=V(.02,-2.45,1.95),V(.52,-1.75,2.72)
        for t,u in ((0,0),(.18,.04),(.36,0),(O_-.30,.05),(O_,1),(O_+.14,1),(O_+.50,-.9),(6,-.9)): A.zero(f); A.upd(); hand(f,"L",P0.lerp(P1,u) if u>=0 else P0+V(.35,-.5,-1.6),(-.1,.55,.85),(0,-.8,.5)); s.pose(f,t)
        own_=set(zs(f.arms["L"])); [setattr(o,"hide_render",True) or setattr(o,"hide_viewport",o.type=="MESH") for o in f.root.children_recursive if o not in own_]
        def last_env(t):
            A.upd(); h=fist(f,"L")+V(-.05,.02,.32)
            if t<O_+.05: eL.location=h; eL.rotation_euler=RD(-4,4,2)
            else: eL.location=G.location+V(0,-.02,.66); eL.rotation_euler=RD(-8,5,m.root.rotation_euler.z*57.3+8)
        LE=last_env
    else: LE=None
    s.hooks.append(go); LE and s.hooks.append(LE); talk(s,m,"deadpan","1307"); s.face_light(m,(.8,-7,4.4),130)
    if not close: s.camk(0,(-.62,-6.4,3.7),(-.78,-.8,2.75),22.5); s.camk(3,(-.62,-6.35,3.7),(-.78,-.8,2.75),23)
    else: s.camk(0,(-.1,-6.4,4.0),(-.68,-.4,3.0),28); s.camk(3,(-.2,-6.2,4.0),(-.68,-.4,3.05),29)
def g1(s): mom_g(s,0)
def g2(s): s.b.setdefault("tuck",.01); mom_g(s,1)
# ---------------------------------------------------------------- Booth Four at midnight
def booth(s,at_=(-.98,.20,TZ)): f=seat(s); g,sp=lap("sent",at_=at_,rot=34,open=108); lanterns([(-1.6,2.6,5.3,.8),(2.3,2.5,5.5,.8)]); return f
def h2(s):      # midnight, FAFSA sent, smug: one hand goes under the table
    f=booth(s)
    for t,p,l,z in ((0,V(1.25,.75,2.1),8,0),(.35,V(1.45,.55,1.95),6,-10),(.55,V(1.45,1.35,2.25),12,-14),(.75,V(1.42,1.85,1.75),16,-10),(1.0,V(1.30,1.80,1.35),18,2),(1.2,V(1.22,1.75,1.35),18,8),(4,V(1.2,1.75,1.35),18,10)): A.zero(f); f.torso.rotation_euler=RD(l,3,0); f.head.rotation_euler=RD(2,-5,z); A.upd(); hand(f,"R",p,(-.5,-.8,0),(0,0,1)); hand(f,"L",V(-.45,1.05,2.05),(.4,-1,0),(0,0,1),"flat"); s.pose(f,t)
    s.face(f,-9,"weak_smile",gaze=(1.5,0)); s.face(f,.6,"proud",gaze=(0,0)); eye=(.5,-4.6,3.9); s.light(eye,(.15,2,3.7),[(.15,1.9,3.9)]); s.camk(0,(.15,-4.4,3.7),(-.36,1.7,3.05),33); s.camk(3,(.10,-4.0,3.7),(-.36,1.7,3.1),33)
def under(s,envl):
    """below the table, looking up at its underside: two strips of tape, torn through in the middle, nothing left in them"""
    gone("rest_seat_opp"); g=SK.empty("tapeg",(.20,-.50,TZ-.30)); tp=own("s13_tape","#EFE3BE",.35,"#E2D3A6"); wd=FS.pmat("s13_under","#6B3A1E",.6,.1); SK.block("u_top",(4.2,3.4,.10),(.15,.1,TZ-.10),wd,None,.02); T_=[]
    def ribbon(n_,pts,w=.13):      # thin strip through these points, lies in the direction of y
        me=bpy.data.meshes.new(n_); N=len(pts); me.from_pydata([(0,0,0)]*(2*N),[],[(i,i+1,N+i+1,N+i) for i in range(N-1)]); me.materials.append(tp); o=bpy.data.objects.new(n_,me); bpy.context.scene.collection.objects.link(o); o.parent=g
        def put(P): me.vertices.foreach_set("co",[c for q in (-w,w) for p in P for c in (p[0],p[1]+q,p[2])]); me.update()
        put(pts); return put
    curl=lambda x,y,d,k=1.: [(x+d*(-.62+.62*u if u<1 else .34*math.sin((u-1)*2.6)),y+.05*max(0,u-1)*k,-.02 if u<1 else -.02-.17*k*(1-math.cos((u-1)*2.6))) for u in [q/6 for q in range(13)]]
    ribbon("tape_a",curl(-.12,-.42,1)); ribbon("tape_b",curl(-.02,.02,1,.7)); ribbon("tape_c",curl(.62,.02,-1,.8)); T_.append(ribbon("tape_d",curl(.62,-.42,-1)))      # the last one is the strip his fingers pull at
    rd=own("s13_scrap","#D3222A",.45,"#C81E26"); gd=own("s13_scrapg","#F2C14E",.4,"#E8B53A"); jag=[(-.36,-.04),(.30,-.04),(.30,-.13),(.21,-.17),(.16,-.15),(.08,-.25),(.01,-.24),(-.07,-.36),(-.12,-.34),(-.21,-.47),(-.27,-.46),(-.36,-.56)]      # torn corner of the envelope that hung here
    for m_,y,k,dx,dz in ((gd,-.40,1.10,.0,.01),(rd,-.43,1.,.0,.0)): SK._mesh("scrap",[(.30+dx+x*k,y,z*k+dz) for x,z in jag],[tuple(range(len(jag)))],m_,g)
    P5.lamp("ul","AREA",(1.2,-3.6,1.0),46,(1,.82,.6),1.0,(.3,-.7,1.4)); return g,None,T_
# ---------------------------------------------------------------- fresh disaster
def i1(s):      # his hand finds only tape
    f=seat(s); g,e,T_=under(s,0); T=s.b.get("rip",.30); f.root.location=f.root.location+V(.75,-1.45,-1.75); A.upd()
    for t,p in ((0,V(1.35,-.95,1.10)),(T-.06,V(1.22,-1.0,1.28)),(T,V(1.20,-1.0,1.26)),(T+.10,V(1.26,-1.05,.96)),(T+.22,V(1.20,-1.02,1.14)),(T+.34,V(1.24,-1.05,.94)),(3,V(1.2,-1.02,1.0))): A.zero(f); f.torso.rotation_euler.x=rad(10); A.upd(); hand(f,"R",p,(-.9,-.2,.35),(0,-.5,.8)); s.pose(f,t)
    own_=set(zs(f.arms["R"])); [setattr(o,"hide_render",True) or setattr(o,"hide_viewport",o.type=="MESH") for o in f.root.children_recursive if o not in own_]
    def tug(t):
        A.upd(); h=g.matrix_world.inverted()@(fist(f,"R")+V(-.30,-.10,.06)); a=V(1.05,-.42,-.02); b=V(.72,-.42,-.02); P=[a.lerp(b,q/4) for q in range(4)]+[b.lerp(h,q/8)+V(0,0,-.10*math.sin(math.pi*q/8)*(t<T)) for q in range(9)]; T_[0](P)
    s.hooks.append(tug); s.light((.4,-3.6,.9),(.35,-.8,1.4),[(.35,-.8,1.3)]); s.camk(0,(.60,-3.5,.62),(.42,-.95,1.28),34); s.camk(2,(.55,-3.2,.62),(.42,-.95,1.28),34)
def last(s,close):
    f=seat(s); g=CK.make("grandpa"); A.place(g,s.S["marks"]["booth4_left"]); m=CK.make("mom"); A.place(m,dict(pos=(-3.55,-1.95,0),rot=62,seated=False)); e=env("sec","env100",1.0); cp=P7.tea_cup("cup"); cp.scale=(1.15,)*3; lap("sent",at_=(.75,.55,TZ),rot=-140,open=100); lanterns([(-6.6,1.2,5.6,.9)]); T=s.b.get("give",1.2 if close else 9.); S_=s.b.get("sip",9.); fw=V(.68,-.73,0)      # fw: from Grandpa to the camera
    H0,H1=V(-1.72,-1.12,2.30),V(-2.50,-1.62,2.25); CT0=V(-1.12,.28,TZ); HC=V(.33,.12,.32)
    K0=[(0,0,0),(T-.35,0,0),(T-.17,.5,0),(T,1,0),(T+.2,1,0),(T+.45,.15,0),(S_-.45,.15,0),(S_-.32,.15,.02),(S_,.15,1),(S_+.8,.15,1),(S_+1.2,.15,.1)] if close==1 else [(q*.4,0,0) for q in range(10)] if not close else [(q*.35,0,.9+.1*(q%2)) for q in range(5)]
    for n,(t,u,k) in enumerate(K0):
        w=(n%2) if close!=1 else 0; A.zero(g); g.torso.rotation_euler=RD(4+4*u+3*w,0,-34+2*w); g.head.rotation_euler=RD(-6*k+3*w*(close==0),(3 if w else -3)*(close==0),-10+4*w*(close==0)); A.upd(); lip=g.head.matrix_world@V(0,-.90,.10)
        if close==2: hand(g,"L",V(-2.05,-.95,1.62))
        elif close and t>=T+.3: hand(g,"L",V(-2.05,-.95,1.62))      # rests in his lap, as in the last shot
        else: hand(g,"L",H0.lerp(H1,u)+V(0,0,.05*w))
        hand(g,"R",CT0.lerp(lip+(V(0,0,-.92) if close==2 else V(0,0,-.40)),max(0,k))+HC); s.pose(g,t)
    for t,u in ((0,0),(T-.3,0),(T,1),(T+.25,1),(T+.6,.3),(9,.3)): A.zero(m); m.torso.rotation_euler=RD(2+8*u,0,16*u); m.head.rotation_euler=RD(6,0,24); A.upd(); hand(m,"R",H1+V(-.45,-.12,.20) if u==1 else loc(m,.62,-1.05,2.45),(.8,.4,.2) if u==1 else (0,-.6,.7)); hand(m,"L",loc(m,-1.0,-.25,1.9),(0,-.5,-.6)); s.pose(m,t)
    def go(t):
        A.upd(); a=fist(g,"L"); b=fist(m,"R"); u=sm((t-T+.35)/.35); e.location=a+fw*.24+V(0,0,mix(.34,.0,u)) if t<T+.10 else b+V(.10,-.16,-.30); e.rotation_euler=RD(0,-6,40); [setattr(o,"hide_render",close==2) for o in zs(e) if o.type=="MESH"]
        cp.location=fist(g,"R")-HC if close==2 or t>S_-.33 else CT0
    s.hooks.append(go); s.pose(f,0); s.face(f,-9,"disbelief"); talk(s,g,"serene","1310" if close==2 else "1309"); s.face(g,S_-.05,"sipping_closed"); s.face(g,S_+1.05,"serene"); s.face(m,-9,"satisfied")
    eye=(2.7,-4.6,3.9); s.light(eye,(-1.9,-.2,3.6),[(-2.0,.1,3.8),(-3.2,-2.2,3.8)])
    if close==2: s.camk(0,(2.7,-4.7,3.9),(-1.0,1.0,3.35),29); s.camk(2,(2.6,-4.55,3.9),(-1.0,1.0,3.38),29)
    elif close: s.camk(0,(2.3,-4.9,3.9),(-2.45,-.75,3.2),30); s.camk(4,(1.9,-4.6,3.9),(-2.45,-.7,3.25),30)
    else: s.camk(0,(2.6,-4.2,3.8),(1.2,2.2,3.6),36); s.camk(.20,(2.6,-4.2,3.8),(-1.60,-.15,3.15),35); s.camk(3,(2.2,-3.7,3.8),(-1.60,-.15,3.2),36)
def i2(s): last(s,0)
def i3(s): last(s,1)
def i4(s): s.b.update(sip=-1.0,give=-5.); last(s,2)
ALL={k:v for k,v in globals().items() if len(k)==2 and k[0] in "abcdefghi" and k[1].isdigit() and callable(v) and v.__module__==__name__}
KIND={k:"room" for k in ALL}; KIND.update(c2=None,**{k:"kitchen" for k in ("e1","e2","f1","f2","g1","g2")})
if __name__=="__main__":
    n=sys.argv[1]; F=[int(q) for q in sys.argv[2].split(",")]; import plan; s=Shot(KIND[n]); s.len=plan.info(n)[0]/plan.FPS; s.off,s.b=plan.info(n)[1:]; ALL[n](s); s.render(n,F,int(sys.argv[3]) if len(sys.argv)>3 else 50)
