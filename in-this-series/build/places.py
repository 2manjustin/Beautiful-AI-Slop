from cast import *
def lamp(x,y,z,c,top=26):
    cyl(.03,top-z,(x,y,(top+z)/2),'#2b2d42'); cyl(.95,.75,(x,y,z),c,r2=.3); sph(.3,(x,y,z-.35),'#fff0c4',emit=6)
def plate(x,y,z,n=1,food=True):
    for i in range(n): cyl(.42,.09,(x,y,z+.05+i*.13),'#ffffff',r2=.62)
    if food:
        t=z+n*.13+.05; random.seed(int(x*31+y*17)); 
        for i in range(5): sph(.2,(x+random.uniform(-.25,.25),y+random.uniform(-.2,.2),t+.1),['#3fae5a','#e8743b','#f2b632','#3fae5a','#8d5a3b'][i])
def table(x,y,food=1):
    cyl(1.5,.2,(x,y,2.1),'#fff3dc',bev=.06); cyl(1.52,.1,(x,y,1.98),'#c81d4e'); cyl(.16,2,(x,y,1),'#6b6f86'); cyl(.8,.14,(x,y,.07),'#6b6f86')
    if food: plate(x-.5,y-.3,2.2); plate(x+.55,y+.3,2.2,3); cyl(.15,.45,(x+.1,y-.8,2.43),'#ff5a5a')
def booth(x,y,rz=0):
    r=empty((x,y,0),rot=(0,0,rz)); box((3.4,1.5,1.2),(0,0,.6),'#6a3f8f',r,bev=.2); box((3.4,.5,3.2),(0,.75,1.6),'#7d4ea6',r,bev=.2)
    for i in range(4): box((.72,.12,1.5),(-1.2+i*.8,.47,2.2),'#9364bf',r,bev=.06)
def restaurant(crowd=True):
    world('#cfe2ff',.55); sun((52,0,-38),2.0)
    for i in range(12):
        for j in range(13): box((2,2,.2),(-11+i*2,-10+j*2,-.1),'#22335e' if (i+j)%2 else '#fff3dc',bev=.0,rough=.25)
    W='#8fdcc6'; box((24,.4,26),(0,15,13),W,bev=0); box((.4,26,26),(-12,2,13),W,bev=0); box((.4,26,26),(12,2,13),W,bev=0); box((24,.3,5),(0,14.85,20.5),'#fff3dc',bev=0); box((24,.5,.4),(0,14.75,18),'#c81d4e'); box((24,.5,2.4),(0,14.75,1.2),'#2c8f86',bev=.05)
    for s in (-1,1): box((.5,26,2.4),(s*11.75,2,1.2),'#2c8f86',bev=.05)
    for i in range(12): box((.12,.1,2.2),(-11+i*2,14.45,1.2),'#237a72',bev=.02)
    # kitchen pass
    box((9,.3,4),(-3.5,14.7,6.3),'#fff0c9',bev=.02,emit=.7); box((9.6,.5,.4),(-3.5,14.6,8.5),'#c81d4e'); box((9.6,1.6,.35),(-3.5,14.2,4.2),'#d6dbe6',rough=.25)
    for s in (-1,1): box((.4,.5,4.4),(-3.5+s*4.7,14.6,6.3),'#c81d4e')
    for i in range(6): plate(-7+i*1.4,14,4.4,1+(i*2)%4)
    for i in range(5): box((.55,.05,.75),(-6.6+i*1.5,14.35,7.9),'#ffffff',rot=(0,(i%3-1)*6,0),bev=.01)
    # counter
    box((10,2,3.2),(-3.5,11,1.6),'#e8743b',bev=.12); box((10.4,2.4,.3),(-3.5,11,3.3),'#fff3dc',bev=.08)
    for i in range(9): box((.12,.1,2.6),(-7.7+i*1.05,9.98,1.6),'#c95a24',bev=.02)
    for i in range(4): cyl(.65,.3,(-7+i*2.3,8.9,2.2),'#ffd23f',bev=.1); cyl(.1,2.1,(-7+i*2.3,8.9,1.05),'#d6dbe6',rough=.25); cyl(.5,.1,(-7+i*2.3,8.9,.05),'#d6dbe6',rough=.25)
    for i,n in enumerate((26,38,31,18)): plate(-1.9+i*1.0,11,3.45,n,False)
    cyl(.75,1.2,(-6.5,11,4.05),'#b7bed0',rough=.25); torus(.75,.08,(-6.5,11,4.65),'#8d94a8'); sph(.65,(-6.5,11,4.6),'#e8743b',scale=(1,1,.4))
    # door locked
    box((4,.35,8),(7.6,14.7,4),'#c81d4e'); box((2.8,.4,4.4),(7.6,14.6,5.2),'#bfe9ff',rough=.1,emit=.35); box((3.4,.3,.7),(7.6,14.3,3.4),'#6b6f86'); cyl(.45,.3,(7.6,14.1,3.4),'#ffd23f',rot=(90,0,0),rough=.3)
    box((3.6,.12,1.1),(7.6,14.2,6.2),'#fff3dc',rot=(0,-4,0)); text('NOT YET',(7.6,14.1,6.2),.85,'#c81d4e',rot=(90,4,0)) 
    box((3.6,.35,1.2),(7.6,14.7,9.1),'#22335e'); text('EXIT?',(7.6,14.45,9.1),.95,'#7dffb0',emit=1.5)
    text("DOT'S",(-3.5,14.55,11.3),3.0,'#ff4fa0',emit=1.6,ext=.08); text('CLEAN PLATE CLUB',(-3.5,14.55,9.45),.85,'#ffe07a',emit=1.3)
    for x,y in ((-6,2.4),(6,2.4)): booth(x,y+2.4); table(x,y); booth(x,y-2.4,180)
    booth(6.4,9.3); table(6.4,7.3)
    for x,y in ((-6,2.4),(6,2.4),(-9.6,10)): lamp(x,y,8.6,'#ff8a1f' if x<0 else '#ffd23f')
    # wall signs left
    for s,x in ((90,-11.7),(-90,11.7)):
        for y,t,c in ((9,'NO\nBAGS','#c81d4e'),(3,'WE\nSEE\nYOU','#22335e')): box((.15,3.2,3.2),(x,y,7),'#fff3dc'); text(t,(x+(.12 if x<0 else -.12),y,7),1.05,c,rot=(90,0,s))
    area((0,3,22),(0,4,0),2200,10,'#ffe8c8'); area((0,-8,9),(0,8,3),500,8,'#ffffff')
def jail():
    world('#d5dcff',.6); sun((48,0,-30),1.6)
    box((26,30,.2),(0,2,-.1),'#c9cbe0',bev=0,rough=.3)
    for i in range(13): box((.05,30,.02),(-12+i*2,2,.01),'#aeb1cc',bev=0)
    for i in range(15): box((26,.05,.02),(0,-12+i*2,.01),'#aeb1cc',bev=0)
    box((26,.5,30),(0,16,15),'#a79bd6',bev=0)
    for r in range(27):
        for i in range(13): 
            if (r*7+i*5)%4==0: box((1.8,.1,.9),(-12+i*2+(r%2),15.75,.6+r*1.05),'#b6abdf',bev=.05)
    cols=['#ff8a1f','#39c6a5','#ff4fa0','#ffd23f','#6b4fd8','#3fae5a']
    for s in (-1,1):
        box((.5,30,30),(s*13,2,15),'#a79bd6',bev=0)
        for lv in (0,1):
            z0=lv*7.2; box((4.4,28,.5),(s*11,2,7.0),'#6f6a94') if lv==0 else None
            for c in range(4):
                y=-7+c*6.4; X=s*9
                box((.5,.5,6.8),(X,y-3.1,z0+3.4+(.25*lv)),'#4b4a6b')
                op=(c+lv)%2==0
                for b in range(9):
                    yy=y-2.6+b*.62
                    if op and 3<=b<=6: continue
                    cyl(.09,6.4,(X,yy,z0+3.5),'#5f6288',rough=.3)
                box((.3,6,.25),(X,y,z0+6.6),'#4b4a6b'); box((.3,6,.2),(X,y,z0+.35),'#4b4a6b') if not op else None
                k=cols[(c+lv*2+(s>0))%6]; box((2.6,4.4,.6),(s*11.5,y,z0+1.3),k,bev=.2); box((1.2,.9,.5),(s*11.5,y+1.6,z0+1.75),'#ffffff',bev=.2)
                box((.1,2.2,1.6),(s*12.7,y,z0+4.4),cols[(c+3)%6]); 
                if op and lv==0: 
                    r=empty((X-s*.1,y-.75,3.4),rot=(0,0,s*62))
                    for b in range(5): cyl(.08,6.2,(0,b*.55-.1,0),'#5f6288',r,rough=.3)
                    for z in (-3,3): box((.2,2.5,.2),(0,1,z),'#5f6288',r)
        for i in range(24): cyl(.05,1.6,(s*8.9,-11+i*1.15,8.2),'#ffd23f'); 
        box((.18,28,.18),(s*8.9,2,9.05),'#ffd23f')
    # wide open exit with sunlight
    box((6.4,.4,9.4),(0,15.7,4.7),'#4b4a6b'); box((5.6,.5,8.8),(0,15.6,4.4),'#8fd3ff',emit=.9,bev=0); box((5.6,.52,2.2),(0,15.58,1.1),'#7ed957',emit=.45,bev=0); sph(.8,(1.3,15.4,7),'#ffe07a',emit=1.2,scale=(1,.1,1))
    box((5.4,.3,8.6),(-5.2,14.6,4.4),'#ff8a1f',rot=(0,0,-14)); cyl(.8,.2,(-3.4,14.0,4.3),'#d6dbe6',rot=(90,0,-14),rough=.25)
    box((8.4,.4,1.9),(0,15.5,10.6),'#22335e'); text('EXIT  (OPEN)',(0,15.25,10.6),1.25,'#7dffb0',emit=1.6)
    text('CELL BLOCK COZY',(0,15.5,13.7),1.75,'#fff3dc')
    # lounge
    cyl(4.6,.1,(0,4,.06),'#ff4fa0'); cyl(3.9,.12,(0,4,.07),'#fff3dc'); cyl(3.1,.14,(0,4,.08),'#39c6a5')
    for x,y,c in ((-3.2,5.5,'#ffd23f'),(3.3,5.2,'#6b4fd8')): sph(1.4,(x,y,.8),c,scale=(1,1,.68)); sph(1,(x,y+.7,1.6),c,scale=(1,.6,.9))
    box((2.6,1.6,.25),(0,3.6,1.1),'#a9713f'); 
    for a in (-1,1):
        for b in (-1,1): box((.2,.2,1),(a*1.1,3.6+b*.6,.5),'#8a5a30')
    for i in range(3): cyl(.2,.35,(-.7+i*.7,3.5,1.4),cols[i])
    for x,y in ((-6.6,12.5),(6.6,12.5)): 
        cyl(.7,1.2,(x,y,.6),'#ff7a59',r2=.95)
        for i in range(9): sph(.7,(x+math.cos(i*.7)*.9,y+math.sin(i*.7)*.9,2.5+(i%3)*.8),'#3fae5a',scale=(.5,.5,1.2),rot=(25*math.sin(i*.7)*-1,25*math.cos(i*.7),0))
    # string lights
    for y,zz in ((9,9.2),):
        for i in range(17):
            t=i/16; x=-8.8+17.6*t; z=9.6-1.9*math.sin(t*math.pi)+zz; sph(.17,(x,y,z),cols[i%4],emit=2.5)
            if i<16: cyl(.025,1.16,(x+.55,y,z-.95*math.cos((t+1/32)*math.pi)*.1),'#2b2d42',rot=(0,90+math.degrees(math.atan(1.9*math.pi/17.6*math.cos((t+1/32)*math.pi))),0))
    area((0,2,24),(0,3,0),3000,14,'#fff0dc'); area((0,-9,9),(0,8,3),500,8)
def house(x,y,c,roof,rz=0):
    r=empty((x,y,0),rot=(0,0,rz)); box((7,6,6),(0,0,3),c,r,bev=.1)
    for s in (-1,1): box((4.7,6.8,.45),(s*1.85,0,7.25),roof,r,(0,s*36,0),bev=.08)
    bm=bmesh.new(); v=[bm.verts.new(p) for p in ((-3.4,-3,5.9),(3.4,-3,5.9),(0,-3,8.5),(-3.4,3,5.9),(3.4,3,5.9),(0,3,8.5))]
    for f in ((0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2)): bm.faces.new([v[i] for i in f])
    o=fin(_obj(bm),c,(0,0,0),(0,0,0),r,smooth=False)
    box((1.7,.25,3.4),(0,-3.05,1.7),roof,r); sph(.12,(.55,-3.25,1.7),'#ffd23f',r); box((2.2,1.3,.25),(0,-3.6,.12),'#e9e6f2',r)
    for s in (-1,1): box((1.6,.2,1.7),(s*2.25,-3.02,3.4),'#ffffff',r); box((1.3,.24,1.4),(s*2.25,-3.04,3.4),'#9fdcff',r,rough=.1); box((.1,.3,1.4),(s*2.25,-3.05,3.4),'#ffffff',r,bev=.01); box((1.8,.6,.35),(s*2.25,-3.25,2.35),roof,r)
    box((.9,.9,2),(2,1,8),'#e2866c',r); torus(.75,.16,(0,-3.3,2.5),'#3fae5a',r,(90,0,0)) if False else None
def lawn(x,y,w=8.6,d=5.2,h=.35,c='#5fcf5a'): box((w,d,h),(x,y,h/2),c,bev=.05)
def cube_tree(x,y,s=1): 
    cyl(.28*s,2.4*s,(x,y,1.2*s),'#8a5a30'); box((2.2*s,2.2*s,2.2*s),(x,y,3.3*s),'#36b36a',bev=.12*s)
def ruler(x,y,h=6): 
    box((1.0,.18,h),(x,y,h/2),'#ffd23f',bev=.04)
    for i in range(int(h*2)): box(((.55 if i%2 else .32),.03,.06),(x-.5+(.55 if i%2 else .32)/2,y-.1,.35+i*.5),'#231a2e',bev=0)
    for i in range(1,int(h)): text(str(i),(x+.25,y-.1,.12+i*1.0),.5,'#231a2e',ext=.01)
def hood(tall=True):
    world('#7cc4ff',1.0); sun((48,0,-32),3.2,4)
    box((160,160,.2),(0,40,-.12),'#8fdc7a',bev=0); box((9,120,.06),(0,30,.02),'#5b5f78',bev=0)
    for i in range(20): box((.3,2.2,.03),(0,-20+i*5,.07),'#fff3dc',bev=0)
    for s in (-1,1): box((2.4,120,.22),(s*5.8,30,.1),'#e4e1ee',bev=0); box((.4,120,.3),(s*4.6,30,.12),'#ffffff',bev=.03)
    P=[('#ffb3c7','#d1477a'),('#ffe08a','#e8743b'),('#a8e6cf','#2c8f86'),('#c5b3ff','#6b4fd8'),('#ffcfa3','#c95a24'),('#a9dcff','#2456a6')]
    for s in (-1,1):
        for i in range(6):
            y=2+i*10.5; c,rf=P[(i+(s>0)*3)%6]
            if s>0 and i==1:
                box((7.2,7.2,.1),(14.5,y,.02),'#9a6b45',bev=0)
                for a,b,w,d in ((0,3.6,7.4,.25),(0,-3.6,7.4,.25),(3.6,0,.25,7.4),(-3.6,0,.25,7.4)): box((w,d,.12),(14.5+a,y+b,.05),'#ffffff',bev=0)
                box((5,.25,1.7),(12.2,y-2,2.6),'#fff3dc'); text('HOUSE\nREMOVED',(12.2,y-2.15,2.6),.72,'#c81d4e'); 
                for q in (-1,1): box((.2,.2,2),(12.2+q*1.8,y-2,1),'#8a5a30')
            else: house(s*14.5,y,c,rf,90 if s>0 else -90) if False else house(s*14.5,y,c,rf,-90*s if False else (-62*s))
            lawn(s*9,y-.3,3.6,7.4); (cube_tree(s*8.7,y+4.9,.8) if not (s>0 and i in (0,1)) else None)
            box((.18,.18,1.5),(s*7.3,y-2.7,.75),'#8a5a30'); box((.6,1,.65),(s*7.3,y-2.7,1.7),rf,bev=.15)
    # picket
    for s in (-1,1):
        for i in range(60): 
            if i%7<5: box((.12,.32,1.1),(s*7.15,-2+i*1.05,.65),'#ffffff',bev=.03)
    # overgrown patch + ruler hero prop
    if tall:
        random.seed(3)
        for i in range(260):
            x=random.uniform(-10.6,-7.4);y=random.uniform(-7.4,-3.6);h=random.uniform(1,2.3); box((.13,.05,h),(x,y,h/2),random.choice(['#3fae5a','#5fcf5a','#2f9450']),rot=(random.uniform(-14,14),random.uniform(-14,14),random.uniform(0,180)),bev=0)
        ruler(-6.6,-4.6,5)
    for s,t,c in ((1,'GRASS LIMIT\n2 INCHES','#c81d4e'),): 
        box((.3,.3,4),(6.6,-3.5,2),'#8a5a30'); box((4.6,.3,2.6),(6.9,-3.7,4.6),'#fff3dc'); box((4.2,.32,.12),(6.9,-3.72,3.5),c); text(t,(6.9,-3.9,4.75),.82,c)
    # entry arch
    for s in (-1,1): box((1,.9,8.4),(s*6.8,20,4.2),'#ff4fa0')
    box((15.5,1,2.4),(0,20,9.6),'#ff4fa0',bev=.2); text('PERFECT PINES',(0,19.4,9.6),1.65,'#ffffff')
    for x,y,z,s in ((-16,70,30,3),(12,75,34,3.6),(-2,80,41,2.6),(24,70,24,2.6),(-28,75,22,2.8)):
        for dx,dz,q in ((0,0,1),(-1.1,-.2,.75),(1.1,-.2,.8),(.4,.5,.7)): sph(s*q,(x+dx*s,y,z+dz*s),'#ffffff',scale=(1.15,.6,.72),emit=.35)
from kit import _obj
