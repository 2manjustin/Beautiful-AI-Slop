import sys,os; sys.path.insert(0,'/home/user/work/scripts'); import face as F, numpy as np, math
from PIL import Image
e=[(196.,888.),(271.,891.)]; T=[]; os.makedirs('/tmp/new22/a1',exist_ok=True)
for f in range(1,50):
    l=np.asarray(Image.open(f'/tmp/e22/orig/c1/graded/{f:04d}.png').convert('RGB')).astype(np.float32).mean(2); r=[]
    for x,y in e: X,Y=int(x),int(y); yy,xx=np.nonzero(l[Y-19:Y+22,X-22:X+22]<70); r.append((X-22+xx.mean(),Y-19+yy.mean()))
    e=r; T.append([*r[0],*r[1]])
P=np.array(T); K=np.ones(5)/5; P=np.stack([np.convolve(np.pad(P[:,i],2,'edge'),K,'valid') for i in range(4)],1); print(P[::12].round())
for i in range(49):
    im=Image.open(f'/tmp/e22/orig/c1/graded/{i+1:04d}.png').convert('RGB'); x1,y1,x2,y2=P[i]; d=math.hypot(x2-x1,y2-y1); t=math.atan2(y2-y1,x2-x1); o=((x1+x2)/2,(y1+y2)/2); a=np.asarray(im); l=F.lum(a); h,w=l.shape
    m=np.zeros(l.shape,bool); y0,y1_,x0,x1_=int(o[1]-.68*d),int(o[1]+.75*d),int(o[0]-.95*d),int(o[0]+.95*d); sk=np.median(a[int(o[1]):int(o[1]+.2*d),int(o[0]-.1*d):int(o[0]+.1*d)].reshape(-1,3),0); m[y0:y1_,x0:x1_]=np.abs(a[y0:y1_,x0:x1_].astype(np.int16)-sk).max(2)>40; m=F.grow(m,2)
    F.heal(im,m,(int(o[0]-1.4*d),int(o[1]-1.1*d),int(o[0]+1.4*d),int(o[1]+1.2*d)),r=6,bad=(l<75)&~m)
    p=F.Pen(im,o,d,t); F.eyes(p,(.10,math.sin(i*1.7)*.012),1.05); j=(i//3)%4; F.mouth(p,0,.60,[.30,.42,.34,.5][j],w=.38,arch=.08)
    for sx,sy,z in ((-.98,.0,.16),(1.05,-.12,.2)): q=[p.p(sx+z*.5*math.sin(b)*math.sin(b/2)**1.5,sy+((i*.012)%.35)-z*math.cos(b)) for b in np.linspace(0,2*math.pi,25)]; p.fill(q,(140,176,196))
    p.done(); im.save(f'/tmp/new22/a1/{i+1:04d}.png',compress_level=1); k=f'/tmp/e22/film/a1/graded/{i+1:04d}.png'; os.remove(k); os.link(f'/tmp/new22/a1/{i+1:04d}.png',k)
