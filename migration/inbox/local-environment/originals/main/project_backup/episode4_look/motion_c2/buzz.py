"""buzz.py : from the rendered test frames, sideways place of the baby's head against his own chair tray (sub-pixel, 1080-wide pixels) and sharpness of the face"""
import numpy as np, glob, sys; from PIL import Image
D=sys.argv[1] if len(sys.argv)>1 else "look_g"; fr=sorted(int(p[-8:-4]) for p in glob.glob(f"work/{D}/*.png")); G={f:np.asarray(Image.open(f"work/{D}/{f:04d}.png").convert("L"),float) for f in fr}; W=G[fr[0]].shape[1]; k=1080/W
def shift(a,b,box,m=12):      # best sideways+up/down shift of b against a
    x0,y0,x1,y1=[int(v/k) for v in box]; A=a[y0:y1,x0:x1]; best={}
    for dy in range(-4,5):
        for dx in range(-m,m+1): best[dx,dy]=((A-b[y0+dy:y1+dy,x0+dx:x1+dx])**2).mean()
    dx,dy=min(best,key=best.get); e=lambda q:best.get((q,dy),best[dx,dy]); d=e(dx-1)-2*e(dx)+e(dx+1); return k*(dx+(0 if not d else .5*(e(dx-1)-e(dx+1))/d))
H,T=(385,900,650,1080),(215,1265,830,1345); o=[]
for a,b in zip(fr,fr[1:]):
    if b==a+1 and a>20: o.append((b,shift(G[a],G[b],H)-shift(G[a],G[b],T)))
s=[v for _,v in o]; fl=[(p>0)!=(q>0) for (i,p),(j,q) in zip(o,o[1:]) if j==i+1]; print("BUZZ head against tray, px per frame:",[round(v,1) for v in s]); print("BUZZ changes direction in",sum(fl),"of",len(fl),"| mean step",round(np.mean(np.abs(s)),1),"px early",round(np.mean([abs(v) for f,v in o if f<62]),1),"late",round(np.mean([abs(v) for f,v in o if f>144] or [0]),1))
