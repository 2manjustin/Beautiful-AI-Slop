import sys,glob,os; sys.path.insert(0,'/home/user/work/scripts'); import face as F, numpy as np, math
from PIL import Image
only=[int(x) for x in sys.argv[1:]]
N=95; e=[(498.,742.),(619.,751.)]; T={}
A={}
for f in range(97,0,-1):
    a=np.asarray(Image.open(f'/tmp/ibo/{f:04d}.png').convert('RGB').crop((380,560,760,900))).astype(np.float32); l=a.mean(2); r=[]
    for (x,y) in e:
        x-=380;y-=560; X,Y=int(x),int(y); w=l[Y-42:Y+42,X-32:X+32]<70; yy,xx=np.nonzero(w); r.append((X-32+xx.mean()+380,Y-42+yy.mean()+560))
    e=r; T[f]=r
P=np.array([[*T[f][0],*T[f][1]] for f in range(1,98)]); K=np.ones(5)/5; P=np.stack([np.convolve(np.pad(P[:,i],2,'edge'),K,'valid') for i in range(4)],1)
if only: print(P[::16].round(0))
k=F.loud('/home/user/work/real/ep22/2202_leo.wav',.04-.07+.0,N)
for s in ('a2','a3'): os.makedirs(f'/tmp/new22/{s}',exist_ok=True)
for i in range(N):
    if only and i not in only: continue
    im=Image.open(f'/tmp/ibo/{i+1:04d}.png').convert('RGB'); x1,y1,x2,y2=P[i]; d=math.hypot(x2-x1,y2-y1); t=math.atan2(y2-y1,x2-x1); o=((x1+x2)/2,(y1+y2)/2)
    a=np.asarray(im); l=F.lum(a); h,w=l.shape; yy,xx=np.mgrid[0:h,0:w]; u=((xx-o[0])*math.cos(t)+(yy-o[1])*math.sin(t))/d; v=(-(xx-o[0])*math.sin(t)+(yy-o[1])*math.cos(t))/d
    box=(int(o[0]-1.25*d),int(o[1]-1.0*d),int(o[0]+1.25*d),int(o[1]+1.45*d))
    sk=np.median(a[int(o[1]):int(o[1]+.2*d),int(o[0]-.1*d):int(o[0]+.1*d)].reshape(-1,3),0); diff=np.abs(a.astype(np.int16)-sk).max(2)
    zone=(np.abs(u)<1.0)&(v>-.44)&(v<1.2); brow=(np.abs(u)<1.0)&(v>-.72)&(v<=-.44); m=F.grow((zone|brow)&(diff>42),3)
    m&=(v>-.70); hair=(l<75)&~m
    F.heal(im,m,box,r=8,bad=hair|(np.abs(u)>1.35))
    p=F.Pen(im,o,d,t); 
    sh=math.sin(i*1.7)*.012
    F.eyes(p,(.02 if i<57 else 0,sh),1.0 if i<57 else 1.12); F.mouth(p,0,.60 if k[i]>.16 else .72,k[i],w=.42 if i<57 else .50,arch=.075); 
    for sx,sy,z in ((-.98,.02,.13),(1.0,-.12,.17)):
        yy_=sy+((i*.012)%.35); q=[p.p(sx+z*.5*math.sin(b)*math.sin(b/2)**1.5,yy_-z*math.cos(b)) for b in np.linspace(0,2*math.pi,25)]; p.fill(q,(140,176,196))
    p.done()
    if i<57: im.save(f'/tmp/new22/a2/{i+1:04d}.png',compress_level=1)
    else:
        j=i-57; z=1.30+.10*j/37; w=1080/z; h=1920/z; cx=o[0]+(540-o[0])*.25; x=min(max(cx-w/2,0),1080-w); y=430-j*.2; im.resize((1080,1920),Image.LANCZOS,box=(x,y,x+w,y+h)).filter(__import__('PIL.ImageFilter',fromlist=['x']).UnsharpMask(1.6,45,2)).save(f'/tmp/new22/a3/{j+1:04d}.png',compress_level=1)
