from kit import *
SK=dict(benny='#eeb68c',dot='#8f5a3c',warden='#f6cfb4',tiny='#b97a50',brenda='#f8c9a6')
def stripes(par,w,h,d,z0,n,c='#2b2d42'):
    for i in range(n): box((w+.02,d+.02,h/(2*n)),(0,0,z0-h/2+h*(i+.5)/n),c,par,bev=.03)
def base(loc,rz,scale,skin,shirt,pants,shoe,sleeve='long',arms=((0,0),(0,0)),legs=(0,0),head=(0,0,0),tw=2,td=1,lh=2,th=2,hs=1,aw=.95,stripe=None,lean=0):
    r=empty(loc,rot=(0,0,rz)); r.scale=(scale,)*3
    hip=empty((0,0,lh),r,(lean,0,0)); P=dict(root=r,hip=hip)
    for i,s in enumerate((-1,1)):
        L=empty((s*tw/4,0,0),hip if legs!=(0,0) else r,(legs[i],0,0)); 
        if legs==(0,0): L.location.z=lh
        w=tw/2-.03; box((w,td*.96,lh-.35),(0,0,-(lh-.35)/2),pants,L,bev=.08); box((w+.03,td*1.16,.38),(0,-td*.09,-lh+.19),shoe,L,bev=.1); box((w+.06,td*1.2,.1),(0,-td*.09,-lh+.05),'#ffffff',L,bev=.04)
        if stripe: 
            for k in range(3): box((w+.02,td*.96+.02,.2),(0,0,-.25-k*.5),stripe,L,bev=.03)
    box((tw,td,th),(0,0,th/2),shirt,hip,bev=.1)
    if stripe: stripes(hip,tw,th,td,th/2,4,stripe)
    P['hands']=[]
    for i,s in enumerate((-1,1)):
        A=empty((s*(tw/2+aw/2+.02),0,th-.35),hip,(arms[i][0],arms[i][1],arms[i][2] if len(arms[i])>2 else 0)); sl=1.5 if sleeve=='long' else .85
        box((aw*.9,td*.9,2-sl+.2),(0,0,.33-2+(2-sl+.2)/2),skin,A,bev=.12); box((aw,td*.98,sl),(0,0,.35-sl/2),shirt,A,bev=.1)
        if stripe:
            for k in range(int(sl/.5)): box((aw+.02,td+.0,.2),(0,0,.1-k*.5),stripe,A,bev=.03)
        P['hands'].append(empty((0,0,-1.6),A))
    H=empty((0,0,th),hip,head); H.scale=(hs,)*3; P['head']=H
    box((1.3,1.18,1.22),(0,0,.63),skin,H,bev=.24)
    return P
def face(P,e,**k): decal(face_png(e,**k),1.42,1.42,(0,-.597,.60),P['head'])
def benny(loc=(0,0,0),rz=0,e='neutral',outfit='hoodie',sc=1,**k):
    O={'hoodie':('#ff8a1f','#2f3e6e'),'apron':('#ff8a1f','#2f3e6e'),'jail':('#f4f1ea','#f4f1ea'),'visitor':('#ff8a1f','#2f3e6e')}[outfit]
    P=base(loc,rz,sc,SK['benny'],O[0],O[1],'#39c6a5',stripe='#3b3f58' if outfit=='jail' else None,**k); h=P['hip']; H=P['head']; K='#231a2e'
    face(P,e,brow=K,bandaid=True)
    # swoopy chunky hair with one cowlick
    box((1.46,1.34,.42),(0,.03,1.22),K,H,bev=.16); box((1.44,.42,.95),(0,.5,.85),K,H,bev=.16)
    for s in (-1,1): box((.2,.7,.55),(s*.67,.17,.95),K,H,bev=.09)
    for x,z,w,a in ((-.45,1.12,.5,14),(-.02,1.1,.5,8),(.4,1.17,.46,-14)): box((w,.32,.42),(x,-.54,z),K,H,(0,a,0),bev=.12)
    for x,y,z,a,w,d,q in ((-.42,.15,1.45,-12,.6,1.0,.45),(.05,.2,1.55,4,.7,1.05,.5),(.48,.15,1.45,20,.5,.95,.42),(-.12,-.38,1.52,-6,.72,.55,.5),(.38,-.42,1.66,24,.75,.5,.5),(.74,-.4,1.86,44,.42,.36,.34)):
        box((w,d,q),(x,y,z),K,H,(6,a,0),bev=.15)
    if outfit!='jail':
        D='#d96a0a'
        box((1.5,.5,.38),(0,.42,2.02),O[0],h,(-14,0,0),bev=.17); box((1.2,.12,.6),(0,-.51,.5),D,h,bev=.06)
        for s in (-1,1): cyl(.035,.55,(s*.22,-.53,1.6),'#ffffff',h); box((.99,1.0,.16),(0,0,.05),D,P['hands'][0 if s<0 else 1],(0,0,0),bev=.05)
        box((2.02,1.02,.16),(0,0,.1),D,h,bev=.05)
    else: box((.95,.06,.42),(.35,-.53,1.5),'#ffd23f',h,bev=.03); text('0042',(.35,-.57,1.5),.36,'#231a2e',h)
    if outfit=='apron':
        box((1.5,.1,1.75),(0,-.58,.75),'#c81d4e',h,bev=.05); box((1.7,.1,.9),(0,-.6,-.25),'#c81d4e',h,bev=.05); text('TRAINEE',(0,-.66,1.15),.33,'#fff6dc',h)
    if outfit=='visitor': box((.72,.05,.5),(.5,-.53,1.35),'#ffffff',h,(0,6,0),bev=.02); box((.72,.055,.17),(.5,-.532,1.52),'#ff4fa0',h,(0,6,0),bev=.01); text('NEW',(.5,-.57,1.28),.26,'#231a2e',h)
    return P
def dot(loc=(0,0,0),rz=0,e='neutral',sc=.86,ladle=True,**k):
    P=base(loc,rz,sc,SK['dot'],'#f2b632','#5b3a6b','#7a2140',lh=1.5,hs=1.12,**k); h=P['hip'];H=P['head'];G='#cfc8d6'
    face(P,e,brow='#8f879b',lash=True,cheek='#b8573f')
    box((1.44,1.3,.4),(0,.05,1.18),G,H,bev=.17); box((1.42,.4,1.0),(0,.48,.8),G,H,bev=.17)
    for s in (-1,1): box((.2,.75,.7),(s*.66,.15,.88),G,H,bev=.09); box((.72,.3,.3),(s*.34,-.52,1.2),G,H,(0,s*16,0),bev=.13)
    sph(.78,(0,.12,2.0),G,H,(1,1,.9)); torus(.45,.09,(0,.12,1.42),'#c81d4e',H)
    for a in (0,60,120): torus(.7,.035,(0,.12,2.0),'#aaa2b5',H,(90,0,a),(1,.92,1))
    cyl(.07,2.2,(0,.0,2.1),'#ffd23f',H,(0,68,0),seg=6); cyl(.07,.2,(1.1,.0,2.55),'#ef8fa8',H,(0,68,0))
    for s in (-1,1): torus(.245,.035,(s*.2,-.63,.69),'#ffd23f',H,(90,0,0),rough=.3)
    box((1.55,.1,1.7),(0,-.55,.8),'#c81d4e',h,bev=.05); box((1.75,.1,.85),(0,-.57,-.2),'#c81d4e',h,bev=.05); box((2.03,1.04,.13),(0,0,.15),'#9c1239',h,bev=.04)
    text('EAT.',(0,-.62,1.12),.55,'#fff6dc',h); box((.7,.05,.42),(0,-.63,.35),'#a8163f',h,bev=.03)
    if ladle:
        A=P['hands'][0]; cyl(.07,2.3,(0,-.55,.0),'#d6dbe6',A,(90,0,0),rough=.25); sph(.42,(0,-1.75,.08),'#d6dbe6',A,(1,1,.7),rough=.25); cyl(.34,.05,(0,-1.75,.28),'#7a3b1d',A)
    return P
def warden(loc=(0,0,0),rz=0,e='neutral',sc=1.02,**k):
    k={**dict(lh=2.9,th=2.35,tw=1.6,aw=.68,td=.85,hs=.92),**k}
    P=base(loc,rz,sc,SK['warden'],'#2456a6','#1b2f5e','#15161f',**k);h=P['hip'];H=P['head'];M='#a23b1e'
    face(P,e,brow=M)
    for s in (-1,1): box((.82,.24,.3),(s*.38,-.66,.36),M,H,(0,s*12,0),bev=.13); box((.42,.2,.22),(s*.86,-.64,.5),M,H,(0,-s*48,0),bev=.1); box((.16,.5,.4),(s*.64,.15,.95),M,H,bev=.07)
    box((1.25,.3,.6),(0,.52,.85),M,H,bev=.1); box((1.42,1.3,.3),(0,.02,1.28),'#15161f',H,bev=.08); box((1.72,1.55,.42),(0,.06,1.62),'#2456a6',H,(5,0,0),bev=.17); box((1.3,.62,.1),(0,-.82,1.14),'#15161f',H,(16,0,0),bev=.05,rough=.2)
    cyl(.2,.08,(0,-.68,1.5),'#ffd23f',H,(90,0,0),seg=6,rough=.3)
    for i,z in enumerate((2.0,1.55,1.1)): sph(.06,(0,-.44,z),'#ffd23f',h,rough=.3)
    box((1.64,.89,.2),(0,0,.12),'#15161f',h,bev=.05); box((.32,.1,.24),(0,-.45,.12),'#ffd23f',h,bev=.03,rough=.3); cyl(.19,.07,(.45,-.44,1.75),'#ffd23f',h,(90,0,0),seg=6,rough=.3); box((.24,.06,1),(0,-.44,1.8),'#15161f',h,bev=.02)
    for s in (-1,1): box((.6,.6,.1),(s*.95,0,2.37),'#ffd23f',h,bev=.04)
    for i in range(3): cyl(.045,.55,(-.62+i*.09,-.48,-.2),'#ffd23f',h,(0,10*(i-1),0),rough=.3)
    torus(.17,.035,(-.55,-.48,.1),'#d6dbe6',h,(90,0,0),rough=.25)
    return P
def tiny(loc=(0,0,0),rz=0,e='happy',sc=1.22,plant=True,**k):
    k={**dict(arms=((-62,0,30),(-62,0,-30)) if plant else ((0,6),(0,-6)),lh=1.6,th=2.4,tw=3.0,td=1.6,aw=1.3,hs=1.05,sleeve='short'),**k}
    P=base(loc,rz,sc,SK['tiny'],'#f4f1ea','#f4f1ea','#6b4fd8',stripe='#3b3f58',**k);h=P['hip'];H=P['head']
    face(P,e,brow='#3a2219',cheek='#d9745a')
    for x,a in ((-.12,-25),(0,0),(.12,25)): box((.12,.12,.4),(x,0,1.4),'#3a2219',H,(0,a,0),bev=.05)
    for s in (-1,1): box((.16,.3,.34),(s*.68,0,.6),SK['tiny'],H,bev=.07)
    box((1,.06,.42),(.75,-.83,1.9),'#ffd23f',h,bev=.03); text('0001',(.75,-.87,1.9),.36,'#231a2e',h)
    if plant:
        a=empty((0,-2.0,.75),h); cyl(.34,.55,(0,0,0),'#ff7a59',a,r2=.44); torus(.44,.07,(0,0,.27),'#ff7a59',a); cyl(.38,.04,(0,0,.27),'#5a3825',a); cyl(.04,.7,(0,0,.6),'#3fae5a',a)
        for i in range(7): sph(.15,(.2*math.cos(i*6.283/7),-.05,1.0+.2*math.sin(i*6.283/7)),'#ffffff',a,(1,.4,1))
        sph(.13,(0,-.1,1.0),'#ffd23f',a,(1,.6,1)); sph(.17,(.2,0,.5),'#3fae5a',a,(1,.4,.45),(0,-25,0))
    return P
def brenda(loc=(0,0,0),rz=0,e='smug',sc=.98,tools=True,**k):
    P=base(loc,rz,sc,SK['brenda'],'#ff4fa0','#ff4fa0','#ffffff',**k);h=P['hip'];H=P['head'];B='#ffe07a'
    face(P,e,brow='#b98324',lash=True,cheek='#ff9d92')
    box((1.75,1.45,.55),(0,.08,1.3),B,H,bev=.25); box((1.7,.5,1.35),(0,.5,.72),B,H,bev=.2)
    for s in (-1,1): box((.36,1.05,1.15),(s*.8,.1,.68),B,H,bev=.17); box((.42,.4,.34),(s*.88,-.3,.2),B,H,(0,-s*25,0),bev=.15)
    torus(.74,.1,(0,-.02,1.12),'#19b5b0',H,scale=(1,.92,1)); box((1.5,.75,.09),(0,-.9,1.12),'#19b5b0',H,(12,0,0),bev=.04,alpha=1)
    for s in (-1,1): box((.46,.08,.26),(s*.27,-.72,1.42),'#231a2e',H,(-14,0,0),bev=.08,rough=.15)
    box((.12,.06,.06),(0,-.72,1.44),'#231a2e',H,bev=.02)
    for s in (-1,1):
        for A in [P['hands'][0 if s<0 else 1]]: box((.05,.34,1.5),(s*.47,0,1.2),'#ffffff',A,bev=.01)
    box((.05,.04,1.95),(0,-.51,1),'#ffffff',h,bev=.01); box((1.5,.5,.3),(0,-.05,1.95),'#e63588',h,bev=.12)
    if tools:
        ax=(k.get('arms') or ((0,0),(0,0)))[1][0]; A=empty((0,-.15,-.3),P['hands'][1],(-ax-12,0,0))
        box((1.15,.1,1.5),(0,-.2,.75),'#a9713f',A,bev=.04); box((.98,.04,1.25),(0,-.27,.68),'#ffffff',A,bev=.01); box((.45,.14,.18),(0,-.28,1.42),'#d6dbe6',A,bev=.03)
        for i in range(4): box((.55,.02,.07),(.12,-.3,1.12-i*.27),'#4a4a5e',A,bev=0); text('x',(-.34,-.3,1.14-i*.27),.3,'#ff3b4e',A,ext=.01)
        A=P['hands'][0]; box((.5,.5,.55),(0,-.1,-.25),'#ffd23f',A,bev=.1); box((.16,.03,1.5),(.0,-.38,-1.0),'#fff3b0',A,bev=0)
        for i in range(6): box((.1,.035,.03),(0,-.385,-.45-i*.22),'#231a2e',A,bev=0)
    return P
def goose(loc=(0,0,0),rz=0,hat=None,sc=1,honk=False,wing=0,look=0):
    W='#fbfaf5';O='#ff9a1f'; r=empty(loc,rot=(0,0,rz)); r.scale=(sc,)*3
    for s in (-1,1): cyl(.07,.55,(s*.3,.05,.32),O,r); box((.42,.6,.09),(s*.3,-.12,.05),O,r,bev=.04); 
    sph(1,(0,.15,1.15),W,r,(.78,1.12,.72)); sph(.5,(0,1.15,1.5),W,r,(.7,1,.5),(35,0,0))
    for s in (-1,1): 
        w=empty((s*.7,-.3,1.35),r,(0,-s*wing,0)); sph(.75,(s*.06,.5,-.12),'#e4e5ea',w,(.18,1,.6),(-8,0,0))
    n=empty((0,-.62,1.45),r,(0,0,look))
    cu=bpy.data.curves.new('nk','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=8; sp=cu.splines.new('BEZIER'); pts=[((0,.25,-.35),.5),((0,-.12,.45),.31),((0,.02,1.1),.25),((0,-.25,1.8),.26)]; sp.bezier_points.add(3)
    for q,(co,ra) in zip(sp.bezier_points,pts): q.co=co; q.radius=ra; q.handle_left_type=q.handle_right_type='AUTO'
    cu.resolution_u=16; cu.materials.append(mat(W)); no=bpy.data.objects.new('nk',cu); bpy.context.collection.objects.link(no); no.parent=n
    H=empty((0,-.27,1.85),n); sph(.46,(0,0,0),W,H,(.92,1.08,.95))
    if honk:
        cyl(.24,.75,(0,-.7,.08),O,H,(78,0,0),r2=.12); cyl(.22,.62,(0,-.6,-.24),O,H,(118,0,0),r2=.1); sph(.17,(0,-.52,-.09),'#8d1f3a',H,(1,1.2,.8))
    else: cyl(.25,.72,(0,-.72,-.06),O,H,(92,0,0),r2=.13); box((.42,.6,.02),(0,-.7,-.08),'#c96f08',H,(2,0,0),bev=0)
    for s in (-1,1):
        sph(.13,(s*.3,-.33,.1),'#17121c',H,(.7,.8,1.15)); sph(.04,(s*.34,-.43,.16),'#ffffff',H); box((.3,.16,.1),(s*.3,-.36,.24),'#d9dbe3',H,(0,s*10,s*35),bev=.045)
    if hat=='waiter':
        for s in (-1,1): cyl(.02,.34,(s*.2,-.36,-.75),'#c81d4e',H,(0,s*90,0),r2=.24)
        sph(.09,(0,-.36,-.75),'#8d1038',H)
        cyl(.34,.42,(0,.02,.58),'#ffffff',H); sph(.46,(0,.02,.9),'#ffffff',H,(1,1,.62))
    if hat=='police':
        cyl(.42,.2,(0,.0,.42),'#15161f',H); cyl(.5,.24,(0,.02,.6),'#2456a6',H,(5,0,0),r2=.6,bev=.08); box((.62,.36,.06),(0,-.48,.35),'#15161f',H,(16,0,0),bev=.03,rough=.2); cyl(.11,.05,(0,-.47,.55),'#ffd23f',H,(85,0,0),seg=6,rough=.3)
        torus(.32,.05,(0,.0,-.95),'#231a2e',H); cyl(.15,.06,(0,-.36,-1.12),'#ffd23f',H,(85,0,0),seg=6,rough=.3)
    if hat=='visor':
        torus(.44,.07,(0,0,.26),'#19b5b0',H); box((.8,.5,.06),(0,-.6,.3),'#19b5b0',H,(10,0,0),bev=.03)
        for s in (-1,1): box((.06,.34,.26),(s*.44,-.32,.1),'#231a2e',H,bev=.03,rough=.15); 
        box((.72,.7,.16),(0,-.2,-1.0),'#ff4fa0',H,bev=.07)
    return dict(root=r,head=H)
CAST=dict(benny=benny,dot=dot,warden=warden,tiny=tiny,brenda=brenda)
