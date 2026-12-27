# e1: Leo fades into the dark of the doorway, so nothing is cut off with a hard edge (pictures 22-31)
import numpy as np
from PIL import Image, ImageFilter
K={22:.85,23:.65,24:.45,25:.28,26:.12}
for n in range(22,33):
    p=f'/tmp/e16/film/e1/graded/{n:04d}.png'; a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); H,W=a.shape[:2]
    dark=a[800:900].mean((0,2))<45; e=W-1
    while e>0 and dark[e]: e-=1
    bg=np.median(a[800:900,e+20:].reshape(-1,3),0); m=(a[...,2]>a[...,0]*.38)&(a.max(2)>bg.max()+6); m[:, :e+3]=0; m[:950]=0; Y,X=np.mgrid[0:H,0:W]; m[Y>(1572 if n>26 else 1600)+.30*(X-e)]=0
    m=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[...,None]/255; m[:, :e+2]=0; r=max(4,60*(27-n)); m*=np.clip((np.arange(W)-e)/r,0,1)[None,:,None]
    k=K.get(n,0); Image.fromarray((a*(1-m)+(bg*(1-k)+a*k)*m).astype('uint8')).save(p); print(n,e,bg.round())
