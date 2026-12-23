"""rv.py SHOT TESTDIR : sheets of all frames (final above test), stats per frame"""
import sys,os,glob
import numpy as np
from PIL import Image,ImageDraw
R="D:/AI slop for claude/render_work/";F=R+"swarm/look4/E2_v3/"
c,t=sys.argv[1:3];d=F+f"finals/{c}/graded/";t=F+t+"/";o=R+f"review3/{c}_";N=len(glob.glob(d+"*.png"));W,H=216,384
fs=list(range(1,N+1));S=[];print(N,"finals",len(glob.glob(t+"[0-9]*.png")),"test")
prev=None
for k in range(0,N,16):
    g=fs[k:k+16];im=Image.new("RGB",(W*8,H*4+0))
    for i,f in enumerate(g):
        a=Image.open(d+f"{f:04d}.png").convert("RGB");s=a.resize((W,H),Image.LANCZOS);x,y=i%8*W,i//8*2*H;im.paste(s,(x,y));ImageDraw.Draw(im).text((x+4,y+4),str(f),fill=(255,255,0))
        p=t+f"{f:04d}.png"
        A=np.asarray(a.resize((432,768),Image.BOX),np.float32);r=''
        if os.path.exists(p):
            b=Image.open(p).convert("RGB");im.paste(b.resize((W,H),Image.LANCZOS),(x,y+H));B=np.asarray(b.resize((432,768)),np.float32);D=np.abs(A-B);r=f"vs test mean {D.mean():.2f} blockmax {D.reshape(48,16,27,16,3).mean((1,3,4)).max():.1f}"
        hot=((A.min(-1)>200)).mean()*100
        print(f,f"mean {A.mean():.2f} hot% {hot:.2f}",f"step {np.abs(A-prev).mean():.2f}" if prev is not None else "",r);prev=A
    im.save(o+f"{k//16+1}.jpg",quality=90)
