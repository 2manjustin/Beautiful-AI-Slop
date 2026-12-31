"""shots.py SHOT FRAMES [PCT] : the scenes of "No." (SP-04, New Year's Day)."""
from base13 import *
import base13 as B, lib
SCR=HERE+"/scr/%s.png"
BX,BY=-5.75,-4.6      # free floor in front of the booths, as in the opening of Red Envelope Tax
def sheet(name,pic_,s=1.):
    """handwritten resolution on a sheet of card, front to -y, held at its lower corners"""
    g=SK.empty(name,(0,0,0)); SK.block(name+"_b",(1.90,.03,1.45),(0,0,.725),FS.pmat("s54_paper","#FFFDF6",.8,.05),g,.01); card(name+"_f",1.88,1.43,pic_,g,.62,-.018).location.z=.01; g.scale=(s,)*3; return g
_pl=lib.place
def _place(k):
    if k!="late": return _pl(k)
    PL.night_windows(); return SK.restaurant(mood="night",focus="booth4_leo")
lib.place=_place
def cloth(f): return apron(f,0)
def dish_tower(name="tw",n=9,s=1.):
    """tray with a leaning tower of dirty plates and bowls. returns the root and the pieces (they sway)"""
    g=SK.empty(name,(0,0,0)); K.get("tray",parent=g,id=name+"_t",w=2.0,d=1.25); P=[]; r=random.Random(5)
    for i in range(n):
        q=SK.empty(f"{name}{i}",(0,0,.05+i*.115),g); o=K.get("plate" if i%3 else "bowl",parent=q,id=f"{name}p{i}",**(dict(food=None) if i%3 else dict(food="noodles",s=.62))); P.append(q); q["bx"]=r.uniform(-.05,.05); q.rotation_euler.z=r.uniform(0,6)
    for x in (-.78,.78): c=K.get("cup",parent=g,id=name+f"c{x}",loc=(x,-.25,.05))
    g.scale=(s,)*3; return g,P
def sway(P,t,a=1.,w=5.): [setattr(q.location,"x",q["bx"]+a*.012*i*i*.35*math.sin(t*w-i*.12)) for i,q in enumerate(P)]
def fruit(name="fr"):
    """plate of cut fruit: orange slices around the rim, apple wedges in the middle"""
    g=SK.empty(name,(0,0,0)); K.get("plate",parent=g,id=name+"_p",food=None,r=.85); rind=FS.pmat("s54_rind","#F07A12",.5,.2); fl=own("s54_flesh","#FFA62B",.10,"#FFA62B"); wh=FS.pmat("s54_pith","#FFE7B8",.7,.1); ap=FS.pmat("s54_apple","#FBF3D4",.55,.2); sk=FS.pmat("s54_skin","#C8202A",.3,.4)
    for i in range(8):
        a=TAU_*i/8; o=SK.empty(f"{name}{i}",(.50*math.cos(a),.50*math.sin(a),.20),g); o.rotation_euler=(rad(34),0,a+math.pi/2); E.cyl("os_r",.27,.07,(0,0,0),rind,o,seg=30,bevel=.015); E.cyl("os_w",.245,.075,(0,0,.002),wh,o,seg=30,bevel=.005)
        for k in range(8): b=TAU_*k/8; q=E.sphere("os_f",1,(.135*math.cos(b),.135*math.sin(b),.036),fl,o,seg=10); q.scale=(.108,.050,.016); q.rotation_euler.z=b
    for i in range(5): a=TAU_*i/5+.3; o=E.sphere("ap",1,(.17*math.cos(a),.17*math.sin(a),.24),ap,g,seg=18); o.scale=(.22,.085,.13); o.rotation_euler.z=a; q=E.sphere("aps",1,(.17*math.cos(a)-.03*math.sin(a),.17*math.sin(a)+.03*math.cos(a),.235),sk,g,seg=18); q.scale=(.225,.075,.12); q.rotation_euler.z=a
    return g
# ---------------------------------------------------------------- hook
def oath(s,k):
    """Leo shows his resolution to the camera; Mom stands right behind him and reads along"""
    clear(s,-8.8,-3.4,-8.5,-1.2); lanterns([(-8.4,-.8,5.6,1.1),(-6.3,-.2,6.1,1.),(-3.9,-.8,5.5,1.1)]); f=CK.make("leo"); A.place(f,dict(pos=(BX+.35,BY,0),rot=-4,seated=False)); m=CK.make("mom"); A.place(m,dict(pos=(BX-1.15,BY+1.15,0),rot=12,seated=False)); G=sheet("oath","say_mom",1.05)
    for i in range(12):
        t=i*.25; w=math.sin(t*7); A.zero(f); f.torso.rotation_euler=RD(2-2*w*(k=="a1"),0,0); f.head.rotation_euler=RD(-3 if k=="a1" else 4,0,3*w if k=="a1" else (0 if t<.30 else 22)); A.upd(); [hand(f,q,loc(f,x*1.02,-1.16,1.72+.03*w),(-x*.5,-.6,.5)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
        A.zero(m); m.torso.rotation_euler=RD(6+(4*sm(t/1.4) if k=="a1" else 7),0,0); m.head.rotation_euler=RD(6,-5,20 if k=="a1" else 26); A.upd(); hand(m,"R",loc(m,.35,-.85,2.0)); hand(m,"L",loc(m,-1.05,-.2,1.6)); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(fist(f,"R")+fist(f,"L"))/2+V(0,-.10,-.06)),setattr(G,"rotation_euler",RD(-6,0,-4))))
    s.face(f,-9,"proud"); s.face(m,-9,"deadpan",gaze=(2.2,-1.6))
    if k=="a2": s.face(f,.22,"uhoh",gaze=(-2.2,0)); s.face(m,-9,"deadpan",gaze=(1.4,0))
    eye=(-5.7,-11.5,4.0); s.light(eye,(BX,BY,3.4),[(BX+.35,BY,3.9),(BX-1.1,BY+1,3.8)])
    if k=="a1": s.camk(0,(-5.7,-10.9,3.7),(-5.62,BY,3.12),31); s.camk(2.1,(-5.7,-10.4,3.7),(-5.62,BY,3.16),31)
    else: s.camk(0,(-5.2,-9.6,3.6),(-5.56,BY,3.35),31); s.camk(1.4,(-5.2,-9.4,3.6),(-5.56,BY,3.4),31)
def a1(s): oath(s,"a1")
def a2(s): oath(s,"a2")
def b1(s):      # Devon asleep, on the phone in Leo's hand
    f=seat(s); p=K.get("phone",id="ph",picture=SCR%"sleep54"); p.scale=(1.5,)*3; f.torso.rotation_euler.x=rad(4); f.head.rotation_euler=RD(12,0,-4)
    for t,z in ((0,.0),(1.8,.05)): hand(f,"R",V(.66,.64,2.32+z),(-.5,-.2,.8),(.8,-.2,.2)); hand(f,"L",loc(f,-.95,-1.05,2.0),(0,-1,0)); s.pose(f,t)
    s.hooks.append(lambda t:(setattr(p,"location",V(.16,.36,2.02+.05*sm(t/1.8))),setattr(p,"rotation_euler",RD(-6,0,-3)))); s.face(f,-9,"sad",None,(0,-2)); eye=(.2,-5,4); s.light(eye,(.15,1.2,3.4),[(.15,1.9,3.9)]); s.camk(0,(.25,-3.0,3.5),(.15,1,3.35),46); s.camk(1.6,(.2,-2.3,3.35),(.15,1,3.2),46)
def b2(s):      # Leo in the red apron hangs up the sign
    clear(s,-8.8,-3.4,-8.5,-1.2); lanterns([(-8.2,-1.0,5.7,1.1),(-3.6,-.6,5.8,1.1)]); f=CK.make("leo"); cloth(f); A.place(f,dict(pos=(BX,BY,0),rot=0,seated=False)); g=SK.empty("sg",(BX,BY-1.45,1.42)); SK.block("sg_b",(2.7,.10,1.75),(0,.06,.86),FS.pmat("s13_gold","#E8B63A"),g,.04); card("sg_f",2.6,1.65,"openny",g,.8).location.z=.04
    for t,l,z in ((0,2,0),(.6,3,-3),(1.2,5,2),(2.4,7,0)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler=RD(4,z,0); A.upd(); [hand(f,q,V(BX+x*1.46,BY-1.38,1.55),(-x*.6,-.7,.1)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    s.hooks.append(lambda t:setattr(g,"rotation_euler",RD(0,5*math.exp(-t*2.2)*math.sin(t*13),0))); s.face(f,-9,"deadpan"); s.face(f,1.15,"exhausted"); eye=(BX,-11.5,4); s.light(eye,(BX,BY,3.4),[(BX,BY,3.9)]); s.camk(0,(BX+.4,-11.4,3.5),(BX,BY,3.02),32); s.camk(2.4,(BX+.1,-10.6,3.5),(BX,BY,3.05),32)
# ---------------------------------------------------------------- the test
def c1(s):      # Mom with the teapot, pointing at Table Six
    clear(s,-8.8,-3.4,-8.5,-1.2); lanterns([(-8.4,-.8,5.6,1.1),(-4.0,-.4,5.9,1.1)]); m=CK.make("mom"); A.place(m,dict(pos=(BX,BY,0),rot=8,seated=False)); tp=K.get("teapot",id="tp",s=1.15); T=s.off+.62
    for t,u in ((0,0),(T-.15,0),(T,1),(T+.45,.9),(T+.7,1),(T+1.2,.92),(3,1)): A.zero(m); m.torso.rotation_euler=RD(5+5*u,0,-10*u); m.head.rotation_euler=RD(-3,0,4+10*u); A.upd(); hand(m,"L",loc(m,-1.15,-1.05-.35*u,2.25+.75*u),(-.4,-1,.25)); hand(m,"R",loc(m,.80,-1.10,2.25+.05*u),(-.3,-1,0)); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(tp,"location",fist(m,"R")+V(-.92,-.10,-.55)),setattr(tp,"rotation_euler",RD(0,4*math.sin(t*9),0)))); talk(s,m,"shouting","5403"); eye=(-5.4,-11.4,4); s.light(eye,(BX,BY,3.4),[(BX,BY,3.8)]); s.camk(0,(-5.4,-10.4,3.5),(BX-.30,BY,3.15),32); s.camk(2.1,(-5.5,-9.7,3.5),(BX-.30,BY,3.2),32)
def folded(f,t,l=0,z=0,y=0,w=0):
    A.zero(f); f.torso.rotation_euler=RD(-3+l,y,0); f.head.rotation_euler=RD(-4+l,y,z); A.upd(); A.POSES["arms_crossed"](f,A.M(f))
def booth4(s): lanterns([(-1.6,2.6,5.3,.8),(2.3,2.5,5.5,.8)]); return seat(s)
def d1(s):      # No.
    f=booth4(s); no=s.b["no"]
    for t,l,z in ((0,0,-8),(no-.14,-3,-8),(no+.04,5,6),(no+.3,2,-6),(no+.55,0,0),(2,-2,0)): folded(f,t,l,z); s.pose(f,t)
    talk(s,f,"proud","5404"); eye=(.4,-4.8,3.9); s.light(eye,(.15,2,3.7),[(.15,1.9,3.9)]); s.camk(0,(.3,-4.4,3.7),(.15,1.7,3.35),37); s.camk(1.3,(.25,-3.9,3.7),(.15,1.7,3.4),37)
def d2(s):      # Grandpa: the cup stops in mid air
    g=CK.make("grandpa"); A.place(g,s.S["marks"]["booth4_left"]); cp=P7.tea_cup("cup"); cp.scale=(1.15,)*3; lanterns([(-6.6,1.2,5.6,.9)]); HC=V(.33,.12,.32)
    for t,k in ((0,.55),(.22,.80),(.26,.80),(1.2,.80)): A.zero(g); g.torso.rotation_euler=RD(4,0,-34); g.head.rotation_euler=RD(-2,0,-10+26*sm((t-.26)/.2)); A.upd(); hand(g,"L",V(-1.9,-1.05,1.9)); hand(g,"R",V(-1.12,.28,TZ).lerp(V(-1.28,-.75,3.05),k)+HC); s.pose(g,t)
    s.hooks.append(lambda t:(A.upd(),setattr(cp,"location",fist(g,"R")-HC))); s.face(g,-9,"serene"); s.face(g,.20,"disbelief"); eye=(2.7,-4.6,3.9); s.light(eye,(-1.9,-.2,3.6),[(-2.0,.1,3.8)]); s.camk(0,(1.4,-5.1,3.8),(-1.9,.1,3.35),34); s.camk(.9,(1.2,-4.8,3.8),(-1.9,.1,3.4),36)
def e1(s):      # Okay.
    clear(s,-8.8,-3.4,-8.5,-1.2); lanterns([(-7.9,-.2,5.4,1.1),(-3.7,-.2,5.5,1.1)]); m=CK.make("mom"); A.place(m,dict(pos=(BX,BY,0),rot=0,seated=False)); T=s.off
    for t,x,y in ((0,0,0),(T-.1,0,0),(T+.25,3,9),(T+.5,2,8),(3,2,8)): A.zero(m); m.head.rotation_euler=RD(x,y,0); A.upd(); hand(m,"R",loc(m,.35,-1.0,2.0)); hand(m,"L",loc(m,-.35,-1.0,1.95)); s.pose(m,t)
    talk(s,m,"deadpan","5405"); s.face(m,T+.50,"satisfied"); eye=(BX+.2,-10.5,4); s.light(eye,(BX,BY,3.5),[(BX,BY,3.8)]); s.camk(0,(BX+.1,-9.2,3.75),(BX,BY,3.62),36); s.camk(1.5,(BX+.1,-8.2,3.75),(BX,BY,3.70),38)
def f1(s):      # his smile dies
    f=booth4(s); T=.62
    for t,l,z in ((0,-2,0),(T-.1,-2,0),(T+.12,4,10),(1.3,4,12),(1.5,5,-14),(2.1,5,-16),(2.3,3,0),(3.1,6,0)): folded(f,t,l,z); s.pose(f,t)
    s.face(f,-9,"proud"); s.face(f,.55,"uhoh",gaze=(-2,0)); s.face(f,1.45,"uhoh",gaze=(2,0)); s.face(f,2.25,"disbelief"); eye=(.4,-4.8,3.9); s.light(eye,(.15,2,3.7),[(.15,1.9,3.9)]); s.camk(0,(-.1,-4.2,3.75),(.15,1.7,3.42),38); s.camk(3,(.1,-3.2,3.8),(.15,1.7,3.55),40)
# ---------------------------------------------------------------- the guilt
def g1(s):      # Mom carries the tower past the camera, one slow step at a time
    clear(s,-9.8,-2.4,-8.5,-1.2); lanterns([(-8.4,-.8,5.6,1.1),(-4.0,-.4,5.9,1.1)]); m=CK.make("mom"); A.place(m,dict(pos=(BX,BY,0),rot=20,seated=False)); G,P=dish_tower(n=8)
    for i in range(27):
        t=i*.1; w=math.sin(t*5.5); A.zero(m); m.root.location=V(BX-.75+.55*t,BY+.5-.35*t,.04*abs(w)); m.legs["R"].rotation_euler.x=rad(14*w); m.legs["L"].rotation_euler.x=rad(-14*w); m.torso.rotation_euler=RD(10,4*w,0); m.head.rotation_euler=RD(-4,-6,-12 if t<1.3 else 8); A.upd(); [hand(m,q,loc(m,x*.92,-1.20,1.55+.03*w),(-x*.2,-1,.1),(x,0,.2)) for q,x in (("R",1),("L",-1))]; s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(fist(m,"R")+fist(m,"L"))/2+V(.1,-.18,.10)),setattr(G,"rotation_euler",RD(0,3*math.sin(t*5.5),20)),sway(P,t,.8,5.5))); talk(s,m,"sad","5407"); eye=(-5.2,-11.4,4); s.light(eye,(BX,BY,3.4),[(BX,BY,3.8)]); s.camk(0,(-5.0,-11.6,3.7),(BX-.2,BY,3.0),31); s.camk(2.4,(-5.0,-11.0,3.7),(BX+.2,BY,3.05),31)
def g2(s):      # hand on her back, one eye on Leo
    clear(s,-9.8,-2.4,-8.5,-1.2); lanterns([(-8.0,-.6,5.5,1.1),(-3.9,-.4,5.6,1.1)]); m=CK.make("mom"); A.place(m,dict(pos=(BX,BY,0),rot=-24,seated=False)); G,P=dish_tower(s=.9)
    for i in range(8): t=i*.25; w=math.sin(t*6); A.zero(m); m.torso.rotation_euler=RD(16+2*w,-5,0); m.head.rotation_euler=RD(-8,4,30); A.upd(); hand(m,"L",loc(m,-.75,-1.25,2.0),(0,-1,.1),(-1,0,.2)); hand(m,"R",loc(m,1.12,.30,1.75),(-.8,.5,.1)); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",fist(m,"L")+V(-.25,-.30,.10)),setattr(G,"rotation_euler",RD(0,4*math.sin(t*6),-14)),sway(P,t,1.,6))); talk(s,m,"sad","5407",gaze=(2.4,0)); s.face(m,1.32,"deadpan",gaze=(2.6,0)); eye=(-5.0,-10.6,4); s.light(eye,(BX,BY,3.4),[(BX,BY,3.6)]); s.camk(0,(-5.0,-9.8,3.6),(BX-.55,BY,3.1),32); s.camk(1.6,(-5.0,-9.2,3.6),(BX-.50,BY,3.15),33)
def h1(s):      # trembling with crossed arms; Grandpa shakes his head
    f=booth4(s); g=CK.make("grandpa"); A.place(g,s.S["marks"]["booth4_left"]); cp=P7.tea_cup("cup"); cp.scale=(1.15,)*3; cp.location=(-1.05,.15,TZ)
    for i in range(41): t=i*.1; k=.4+.9*min(1,t/3); r=random.Random(i); folded(f,t,1+2*k*math.sin(i*2.6),6*math.sin(t*2.1)+2*k*math.sin(i*3.1),r.uniform(-1.6,1.6)*k); s.pose(f,t)
    for i in range(17): t=i*.25; A.zero(g); g.torso.rotation_euler=RD(4,0,-20); g.head.rotation_euler=RD(4,0,-6+(15*math.sin(t*4.2) if t>.9 else 0)); A.upd(); hand(g,"R",V(-1.35,-.35,TZ+.22)); hand(g,"L",V(-2.05,-.95,1.72)); s.pose(g,t)
    s.face(f,-9,"focused"); s.face(f,1.3,"frantic"); s.face(f,2.5,"manic_closed"); s.face(g,-9,"serene"); s.face(g,.9,"sipping_closed"); eye=(.9,-5.4,4); s.light(eye,(-.7,1.2,3.6),[(.15,1.9,3.9),(-2.0,.1,3.8)]); s.camk(0,(.9,-5.6,3.8),(-.98,1.2,3.2),33); s.camk(4,(.7,-4.9,3.8),(-.85,1.3,3.3),33)
def h2(s):      # closer: he watches her go past
    f=booth4(s)
    for i in range(20): t=i*.1; r=random.Random(i+50); folded(f,t,2+2.4*math.sin(i*2.6),(-22 if t<.75 else 20)+2*math.sin(i*3.1),r.uniform(-1.8,1.8)); s.pose(f,t)
    s.face(f,-9,"manic_closed",gaze=(-2.4,0)); s.face(f,.72,"manic_closed",gaze=(2.4,0)); eye=(.4,-4.8,3.9); s.light(eye,(.15,2,3.7),[(.15,1.9,3.9)]); s.camk(0,(.1,-3.6,3.8),(.15,1.7,3.6),42); s.camk(1.4,(.1,-3.1,3.8),(.15,1.7,3.65),42)
def crowd(s,P=((-7.9,-2.3),(-1.4,-2.3),(-8.4,2.0),(-4.6,1.6))):
    L_=[rtable(x,y,k,5,(),-5.2) for k,(x,y) in enumerate(P,1)]; spin(s,[a for a,_ in L_]); bob(s,[f for _,G in L_ for f in G]); lanterns([(-7.4,-4.0,5.7,1.15),(-2.4,-3.8,5.8,1.1),(-5.2,-.4,5.7,1.1)])
    g=SK.empty("gs",(-4.6,-1.2,5.15)); SK.block("gs_b",(2.7,.10,1.45),(0,.06,.70),FS.pmat("s13_gold","#E8B63A"),g,.03); card("gs_f",2.6,1.35,"guests",g,.8).location.z=.03; [E.cyl("gs_w",.02,2.2,(x,.05,2.5),FS.pmat("s13_gold","#E8B63A"),g,seg=6) for x in (-1,1)]
def two_trays(s,m,G,G2,t,w): [hand(m,q,loc(m,x*1.22,-.80,2.55+.05*w*x),(x*.1,-.5,.8),(x*.2,1,0),"mitt") for q,x in (("R",1),("L",-1))]
def i1(s):      # 200 guests and Mom alone between them
    clear(s,-9.9,-.4,-8.6,2.6); crowd(s); m=CK.make("mom"); A.place(m,dict(pos=(-4.6,-5.2,0),rot=4,seated=False)); G,P=dish_tower("ta",7,.72); G2,P2=dish_tower("tb",8,.72)
    for i in range(26): t=i*.1; w=math.sin(t*4); A.zero(m); m.torso.rotation_euler=RD(4,4*w,0); m.head.rotation_euler=RD(2,0,(28 if t<.6 else -26 if t<1.2 else 0)); A.upd(); two_trays(s,m,G,G2,t,w); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",fist(m,"R")+V(.15,-.15,.16)),setattr(G2,"location",fist(m,"L")+V(-.15,-.15,.16)),sway(P,t,1.2,6),sway(P2,t+1,1.2,6))); talk(s,m,"sad","5409"); s.face_light(m,(-4.6,-11,4.6),110); eye=(-4.6,-12.6,4.9); s.light(eye,(-4.6,-4,3),[(-4.6,-5.2,3.8)]); s.camk(0,(-4.6,-11.9,4.9),(-4.6,-3.5,3.15),25); s.camk(2.4,(-4.6,-11.4,4.7),(-4.6,-3.8,3.15),27)
def i2(s):      # brave smile between the towers
    clear(s,-9.9,-.4,-8.6,2.6); crowd(s); m=CK.make("mom"); A.place(m,dict(pos=(-4.6,-5.2,0),rot=0,seated=False)); G,P=dish_tower("ta",8,.72); G2,P2=dish_tower("tb",9,.72)
    for i in range(17): t=i*.1; w=math.sin(t*9); A.zero(m); m.torso.rotation_euler=RD(6,3*w,0); m.head.rotation_euler=RD(4,7*sm(t/.8),0); A.upd(); two_trays(s,m,G,G2,t,w); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",fist(m,"R")+V(.15,-.15,.16)),setattr(G2,"location",fist(m,"L")+V(-.15,-.15,.16)),sway(P,t,1.8,10),sway(P2,t+1,1.8,10))); talk(s,m,"weak_smile","5409"); s.face_light(m,(-4.6,-10,4.4),110); eye=(-4.5,-11,4.2); s.light(eye,(-4.6,-5.2,3.4),[(-4.6,-5.2,3.8)]); s.camk(0,(-4.5,-10.6,3.7),(-4.6,-5.2,3.35),33); s.camk(1.5,(-4.5,-9.9,3.7),(-4.6,-5.2,3.4),34)
def j1(s):      # he breaks
    f=booth4(s)
    for t,l,u in ((0,4,0),(.12,-6,.3),(.30,16,1),(.6,20,1),(1.2,22,1)): A.zero(f); f.torso.rotation_euler.x=rad(l); f.head.rotation_euler.x=rad(-l*.8); A.upd(); [hand(f,q,loc(f,x*mix(.7,1.15,u),mix(-1.1,-1.75,u),mix(2.2,2.95,u)),(-x*.2,-.9,.5),(0,0,1),"flat") for q,x in (("R",1),("L",-1))]; s.pose(f,t)
    talk(s,f,"terrified_shout","5410"); eye=(.4,-4.8,3.9); s.light(eye,(.15,2,3.7),[(.15,1.9,3.9)]); s.camk(0,(.1,-4.6,3.5),(.15,1.7,3.4),34); s.camk(.8,(.1,-4.2,3.5),(.15,1.7,3.45),34)
def j2(s):      # tears the tray out of her hands
    clear(s,-9.9,-.4,-8.6,2.6); crowd(s); m=CK.make("mom"); A.place(m,dict(pos=(-5.95,-5.1,0),rot=40,seated=False)); f=CK.make("leo"); A.place(f,dict(pos=(-3.2,-5.4,0),rot=-40,seated=False)); G,P=dish_tower("ta",6,.85); T=s.b["grab"]
    for t,u in ((-.1,0),(T,0),(T+.22,1),(T+.5,.92),(1.4,1)):
        A.zero(f); f.torso.rotation_euler=RD(16-20*u,0,0); f.head.rotation_euler=RD(-6+4*u,0,-8); A.upd(); c=V(-4.62,-5.95,2.10).lerp(V(-3.85,-6.35,2.0),u); [hand(f,q,c+V(.75*x*.7,.75*x*.35-.1,0),(-x*.3,-.8,.1)) for q,x in (("R",1),("L",-1))]; s.pose(f,t)
        A.zero(m); m.torso.rotation_euler=RD(8-10*u,0,0); m.head.rotation_euler=RD(0,0,8); A.upd(); hand(m,"L",c+V(-.75,.05,0) if u==0 else loc(m,-.6,-1.1,2.3)); hand(m,"R",c+V(-.65,-.45,0) if u==0 else loc(m,.7,-1.1,2.3)); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(fist(f,"R")+fist(f,"L"))/2+V(0,-.05,.12)),setattr(G,"rotation_euler",RD(0,10*math.sin(t*12)*math.exp(-t),-30)),sway(P,t,2.5,11))); talk(s,f,"terrified_shout","5410"); s.face(m,-9,"disbelief"); s.face(m,T+.3,"satisfied"); s.face_light(f,(-3.6,-10.6,4.4),110); eye=(-4.6,-12,4.2); s.light(eye,(-4.6,-5.2,3.4),[(-3.2,-5.4,3.9),(-5.95,-5.1,3.8)]); s.camk(0,(-4.5,-11.9,3.8),(-4.45,-5.2,3.1),29); s.camk(1,(-4.5,-11.5,3.8),(-4.35,-5.2,3.1),29)
# ---------------------------------------------------------------- midnight
def night(s): s.S.get("dim"); lanterns([(-1.6,2.6,5.3,.8),(2.3,2.5,5.5,.8)])
MX,MY=-2.05,-.35
def mom_at(s,rot=62): m=CK.make("mom"); clear(s,-4.4,-1.05,-2.6,1.6); A.place(m,dict(pos=(MX,MY,0),rot=rot,seated=False)); return m
def l1(s):      # face down on the table
    f=booth4(s)
    for t,k in ((-.1,0),(.08,1),(.22,.90),(.36,1),(1.4,1)): A.zero(f); f.torso.rotation_euler=RD(34*k,0,0); f.head.rotation_euler=RD(30*k,0,16*k); A.upd(); hand(f,"R",V(1.45,.25,TZ+.20),(-.3,-1,0),(0,0,1),"slab"); hand(f,"L",V(-1.15,.25,TZ+.20),(.3,-1,0),(0,0,1),"slab"); s.pose(f,t)
    s.face(f,-9,"exhausted"); s.face(f,.08,"asleep"); eye=(.5,-4.8,4.3); s.light(eye,(.15,1.4,3.2),[(.15,1.2,3.0)]); s.camk(0,(.5,-4.8,4.3),(.12,1.2,2.95),36); s.camk(1.3,(.45,-4.5,4.2),(.12,1.2,2.95),36)
def l2(s):      # Mom sets the plate down without a word
    f=booth4(s); m=mom_at(s); F=fruit(); T=s.b["plate"]
    A.zero(f); f.torso.rotation_euler=RD(34,0,0); f.head.rotation_euler=RD(30,0,16); A.upd(); hand(f,"R",V(1.45,.25,TZ+.20),(-.3,-1,0),(0,0,1),"slab"); hand(f,"L",V(-.55,.95,TZ+.20),(.3,-1,0),(0,0,1),"slab"); s.pose(f,0); e=V(-.55,-.35,TZ)
    for t,u,b in ((0,0,2),(T-.55,.1,4),(T-.02,1,14),(T+.25,1,14),(T+.6,0,4),(3,0,4)): A.zero(m); m.torso.rotation_euler=RD(b,0,0); m.head.rotation_euler=RD(10,0,10); A.upd(); p=V(-1.10,-.75,2.75).lerp(e+V(-.55,-.10,.22),u) if t<=T+.25 else loc(m,.5,-1.0,2.2); hand(m,"R",p,(.9,.2,.1),(0,0,1)); hand(m,"L",loc(m,-.75,-.85,2.0)); s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(F,"location",fist(m,"R")+V(.60,.10,-.20) if t<T else e))); s.face(f,-9,"asleep"); s.face(m,-9,"satisfied",gaze=(0,-1.5)); eye=(1.2,-5.4,4.3); s.light(eye,(-.7,.8,3.4),[(.15,1.2,3.0),(MX,MY,3.8)]); s.camk(0,(1.3,-6.0,4.3),(-.75,.6,3.0),36); s.camk(1.6,(1.1,-5.6,4.2),(-.75,.6,3.0),36)
def l3(s):      # fruit in front of him, he smiles
    f=booth4(s); F=fruit(); F.location=(.12,-.35,TZ); F.scale=(1.15,)*3
    for t,l,h,z in ((0,20,6,-6),(.45,12,4,-4),(.9,8,6,0),(2,7,4,4)): A.zero(f); f.torso.rotation_euler=RD(l,0,0); f.head.rotation_euler=RD(h,3*sm(t),z); A.upd(); hand(f,"R",V(1.35,.10,TZ+.22),(-.5,-1,0),(0,0,1),"slab"); hand(f,"L",V(-1.10,.10,TZ+.22),(.5,-1,0),(0,0,1),"slab"); s.pose(f,t)
    s.face(f,-9,"exhausted",gaze=(0,-2)); s.face(f,.5,"weak_smile",gaze=(0,-2)); s.face(f,1.0,"smile",gaze=(0,-1.5)); eye=(.4,-4.8,4.2); s.light(eye,(.15,1.6,3.5),[(.15,1.7,3.7)]); s.camk(0,(.3,-4.6,4.5),(.13,.9,2.95),37); s.camk(1.8,(.25,-4.2,4.4),(.13,.9,2.98),37)
def ask(s,k):
    f=booth4(s); m=mom_at(s,48); F=fruit(); F.location=(.45,-.45,TZ); G=sheet("oath2","say_leo",1.0); U=.55 if k=="m2" else -9.
    for i in range(12):
        t=i*.25; A.zero(f); w=math.sin(t*5); f.torso.rotation_euler=RD(6,0,0); f.head.rotation_euler=RD(2,(6 if k=="m1" else 0),-36+2*w); A.upd(); hand(f,"R",V(1.35,.20,TZ+.22),(-.5,-1,0),(0,0,1),"slab"); hand(f,"L",V(-.70,.55,TZ+.22),(.5,-1,0),(0,0,1),"slab"); s.pose(f,t)
    for t,u in dict(m1=((0,0),(3,0)),m2=((-1,0),(U-.05,0),(U+.18,1),(U+.4,.95),(9,1)),m3=((0,1),(2,1)))[k]:
        A.zero(m); m.torso.rotation_euler=RD(4,0,-30*u); m.head.rotation_euler=RD(4,0,30*(1-u)); A.upd(); [hand(m,q,(MP+V(x*.95,.30*x,0)) if u>.5 else loc(m,x*.35,-.95,2.0),(-x*.5,-.6,.5) if u>.5 else None) for q,x in (("R",1),("L",-1))]; s.pose(m,t)
    s.hooks.append(lambda t:(A.upd(),setattr(G,"location",(fist(m,"R")+fist(m,"L"))/2+V(.02,-.12,-.22)),setattr(G,"rotation_euler",RD(-6,0,17)),[setattr(o,"hide_render",t<U-.02 or k=="m1") for o in zs(G) if o.type=="MESH"]))
    return f,m
MP=V(-1.72,-1.55,1.95)
def m1(s):      # can I get Friday off?
    f,m=ask(s,"m1"); talk(s,f,"smile","5413",gaze=(-1.6,.8)); s.face(m,-9,"satisfied",gaze=(1.5,0)); eye=(1.2,-5.4,4.1); s.light(eye,(-.7,.8,3.5),[(.15,1.7,3.8),(MX,MY,3.8)]); s.camk(0,(1.2,-6.2,4.0),(-.62,.6,3.15),34); s.camk(2.4,(1.0,-5.7,4.0),(-.58,.6,3.2),34)
def m2(s):      # her own resolution
    f,m=ask(s,"m2"); talk(s,m,"satisfied","5414"); s.face(f,-9,"smile",gaze=(-1.6,.8)); s.face(f,.85,"uhoh",gaze=(-2,-.5)); s.face(f,1.5,"disbelief"); eye=(.6,-6.4,4.1); s.light(eye,(-.9,.4,3.5),[(.15,1.7,3.8),(MX,MY,3.8)]); s.camk(0,(.6,-6.9,3.9),(-1.25,.2,2.95),32); s.camk(2.2,(.4,-6.4,3.9),(-1.25,.1,2.95),32)
def m3(s):      # No.
    f,m=ask(s,"m3"); talk(s,m,"deadpan","5414"); [setattr(o,"hide_render",False) for o in ()]; s.face(f,-9,"disbelief"); eye=(-.6,-6.4,4.1); s.light(eye,(MX,MY,3.5),[(MX,MY,3.8)]); s.camk(0,(-1.1,-6.0,3.7),(-1.80,-.6,3.1),36); s.camk(.6,(-1.1,-5.8,3.7),(-1.80,-.6,3.15),36)
ALL={k:v for k,v in globals().items() if len(k)==2 and k[0] in "abcdefghijklm" and k[1].isdigit() and callable(v) and v.__module__==__name__}
def build(n):
    import plan; s=Shot("late" if n[0] in "lm" else "room"); fr,s.off,s.b=plan.info(n); s.len=fr/plan.FPS; ALL[n](s); return s
if __name__=="__main__":
    n=sys.argv[1]; F=[int(q) for q in sys.argv[2].split(",")]; s=build(n); s.render(n,F,int(sys.argv[3]) if len(sys.argv)>3 else 50)
