import sys,os; sys.path.insert(0,'/tmp/work')
from frames import *
O='/tmp/work/out/'
def studio(): 
    s=reset(); world('#e6ecff',.75); sun(e=2.2)
    l=bpy.data.lights.new('f','SUN'); l.energy=.9; l.use_shadow=False; o=bpy.data.objects.new('f',l); o.rotation_euler=(R(82),0,R(12)); bpy.context.collection.objects.link(o); return s
Z=((0,0),(0,0))
spec=dict( # hero pose kwargs, turn kwargs, height
 benny=(dict(e='talk',arms=((0,10),(-150,-12))),{},6.6),
 dot=(dict(e='angry',arms=((-60,0),(0,-12)),sc=1),dict(sc=1),6.9),
 warden=(dict(arms=((0,6),(-165,10))),{},7.8),
 tiny=(dict(),dict(sc=1),6),
 brenda=(dict(e='smug',arms=((0,14),(-72,0))),dict(tools=False),6.2))
only=sys.argv[1:]
def go(n): return not only or n in only
for n,(hk,tk,h) in spec.items():
    if not go(n): continue
    f=CAST[n]; studio(); f((0,0,0),18 if n!='warden' else 14,**hk); cam((0,-30,h*.62),(0,0,h*.5),(1000,1300),ortho=h*1.32 if n!='tiny' else 10.2,out=O+f'H_{n}.png',transparent=True)
    studio(); w=dict(tiny=8.2).get(n,5.4)
    for i,a in enumerate((0,40,90,180)): f((i*w,0,0),a,e='happy' if n=='tiny' else 'neutral',**tk)
    cam((1.5*w,-40,h*.5+1),(1.5*w,0,h*.5),(2200,int(2200*(h*1.12)/(w*4))),ortho=w*4,out=O+f'T_{n}.png',transparent=True)
    studio(); ex=['neutral','happy','angry','shock','cry','smug','tired','talk']; hz=dict(benny=4,dot=3.5,warden=5.25*1.02,tiny=4.0*1.22,brenda=4*.98)[n]
    sc=dict(tiny=1.22,warden=1.02,brenda=.98,dot=1).get(n,1); 
    kw=dict(sc=sc); 
    if n=='tiny': kw['plant']=False
    if n=='brenda': kw['tools']=False
    if n=='dot': kw['ladle']=False
    W=2.5*dict(tiny=1.25,dot=1.15).get(n,1); keep=[]
    for i,e in enumerate(ex):
        P=f((i*W,0,0),0,e,**kw); H=P['head']; ks={H}; 
        for o in list(bpy.data.objects):
            q=o; 
            while q and q!=H: q=q.parent
            if q!=H and o.type in('MESH','FONT','CURVE') and o not in keep: o.hide_render=True
            elif q==H: keep.append(o)
    top=dict(benny=2.3,dot=3.2,warden=2,tiny=1.9,brenda=1.9)[n]*sc
    cam((3.5*W,-40,hz+top/2),(3.5*W,0,hz+top/2),(2400,int(2400*(top+.3)/(W*8))),ortho=W*8,out=O+f'F_{n}.png',transparent=True)
if go('goose'):
    studio(); goose((0,0,0),35,'waiter',1.0,honk=True); cam((0,-30,2.6),(0,0,2),(1000,1300),ortho=5.4,out=O+'H_goose.png',transparent=True)
    studio()
    for i,a in enumerate((0,40,90,180)): goose((i*3.4,0,0),a)
    cam((5.1,-40,2.5),(5.1,0,2),(2200,750),ortho=13.6,out=O+'T_goose.png',transparent=True)
    studio()
    for i,(h,k) in enumerate((('waiter',0),('police',0),('visor',0),(None,1))): goose((i*3.4,0,0),25,h,honk=bool(k),wing=60*k)
    cam((5.1,-40,3),(5.1,0,2.4),(2200,850),ortho=13.6,out=O+'F_goose.png',transparent=True)
if go('outfits'):
    studio()
    for i,(o,e) in enumerate((('hoodie','neutral'),('apron','tired'),('jail','shock'),('visitor','smug'))): benny((i*5.2,0,0),12,e,o)
    cam((7.8,-40,4),(7.8,0,3.3),(2200,770),ortho=20.8,out=O+'OUT_benny.png',transparent=True)
if go('lineup'):
    studio(); xs=[-10.6,-6.7,-2.6,2.2,7.9,12]
    goose((-13.6,0,0),30,'waiter'); benny((xs[1]-2.6,0,0),8,'neutral',arms=((0,8),(0,-8))); dot((xs[1]+1.9,0,0),6,'happy'); warden((-1.0,0,0),0); tiny((4.3,0,0),0); brenda((10.3,0,0),-8,'smug',arms=((0,8),(-72,0)))
    cam((-1.2,-60,5.5),(-1.2,0,3.7),(2720,1000),ortho=28.5,out=O+'LINE.png',transparent=True)
for n in F:
    if go('places') or 'P'+n in only:
        s=reset(); c=F[n](); os.path.exists(O+'ok_'+n) or cam(*c,(900,1600),lens=25,out=O+f'f_{n}.png',samples=64)
        s=reset(); PL[n]()
        for i,(a,b,l,v) in enumerate(V[n]): (n=='rest' and i==0) or cam(a,b,(945,1680) if v else (900,506),lens=l,out=O+f'v_{n}{i}.png',samples=64)
