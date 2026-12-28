import sys,os,glob; sys.path.insert(0,'/home/user/work/scripts'); import face as F, numpy as np, math
from PIL import Image
only=[int(x) for x in sys.argv[2:]]; S=sys.argv[1]; N,c,m,start=dict(a1=(32,(153.,972.),40,0),a2=(48,(580.,1027.),68,32))[S]; ref=dict(a1=16,a2=25)[S]
g=lambda f:np.asarray(Image.open(f'/tmp/e23/orig/{S}/graded/{f:04d}.png').convert('RGB')).astype(np.float32); os.makedirs(f'/tmp/new23/{S}',exist_ok=True)
k=F.loud('/home/user/work/real/ep23/2301_mom.wav',.05-.06,80)[start:start+N]; hw,hh=(44,34) if S=='a1' else (70,44); P={ref:c}
def step(f,q):
    A=g(q).mean(2); B=g(f).mean(2); x,y=P[q]; X,Y=int(round(x)),int(round(y)); x0,x1=max(0,X-hw),X+hw; t=A[Y-hh:Y+hh,x0:x1]; b=None
    for dy in range(-8,9):
        for dx in range(-14,15):
            if x0+dx<0: continue
            w=B[Y+dy-hh:Y+dy+hh,x0+dx:x1+dx]; e=((w-t)**2).mean()
            if b is None or e<b[0]: b=(e,dx,dy)
    P[f]=(x+b[1],y+b[2]); 
    # settle on the mouth itself
    X,Y=map(int,P[f]); r=g(f)[Y-9:Y+10,X-int(m*.7):X+int(m*.7)]; d=r.mean(2)<62; yy,xx=np.nonzero(d)
for f in range(ref+1,N+1): step(f,f-1)
for f in range(ref-1,0,-1): step(f,f+1)
print(S,[tuple(int(v) for v in P[f]) for f in range(1,N+1,5)])
xs=np.array([P[f] for f in range(1,N+1)]); K=np.ones(3)/3; xs=np.stack([np.convolve(np.pad(xs[:,i],1,'edge'),K,'valid') for i in (0,1)],1)
for f in range(1,N+1):
    if only and f not in only: continue
    im=Image.open(f'/tmp/e23/orig/{S}/graded/{f:04d}.png').convert('RGB'); x,y=xs[f-1]; u=m*(1+(f-ref)*(.004 if S=='a1' else .0025)); q=k[f-1]
    if q>=.16:
        a=np.asarray(im); l=F.lum(a); mask=np.zeros(l.shape,bool); x0,x1=max(0,int(x-u*.57)),int(x+u*.57); y0,y1=int(y-u*(.22 if S=='a1' else .10)),int(y+u*.34); w=a[y0:y1,x0:x1].astype(np.int16); sk=np.median(a[int(y+u*.5):int(y+u*.7),x0:x1].reshape(-1,3),0); mask[y0:y1,x0:x1]=np.abs(w-sk).max(2)>34; mask=F.grow(mask,2)
        F.heal(im,mask,(max(0,int(x-u*1.3)),int(y-u*.7),int(x+u*1.3),int(y+u*1.0)),r=5,bad=(l<90)&~mask)
        p=F.Pen(im,(x,y-u*.04),u,-.03 if S=='a2' else .0); F.mouth(p,0,0,q,w=.72,lip=(196,92,80),t=.05,arch=.05); p.done()
    im.save(f'/tmp/new23/{S}/{f:04d}.png',compress_level=1)
