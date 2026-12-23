"""every caption on its approved still -> tmp/caps_*.jpg; also: does any reach under .80, over the side margins or into the button column"""
import sys, os, json; L="C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4"; sys.dont_write_bytecode=True; sys.path.insert(0,L+"/S5"); import finish_kit as K, numpy as np; from PIL import Image
O=json.load(open("mix/captions.json",encoding="utf-8")); T=[]; S={}
for k,ss in O.items():
    a=Image.open(f"D:/AI slop for claude/samples/ep2_stills/clip_{k}.png").convert("RGB")
    for s in ss:
        b=K.overlay(a.copy(),(s["t0"]+s["t1"])/2,[s],[]); d=np.abs(np.asarray(b).astype(int)-np.asarray(a).astype(int)).max(2)>60; y=np.flatnonzero(d.any(1)); x=np.flatnonzero(d.any(0)); bx=(x[0]/1080,x[-1]/1080,y[0]/1920,y[-1]/1920); bad=[n for n,q in (("low",bx[3]>.806),("left",bx[0]<.05),("right",bx[1]>.95),("buttons",bx[1]>.865)) if q]; print(k,repr(s["text"]),"x %.2f-%.2f y %.2f-%.2f"%bx,round(s["t1"]-s["t0"],2),*bad); T.append(b.resize((270,480)))
n=9; C=Image.new("RGB",(n*274,-(-len(T)//n)*484)); [C.paste(t,(i%n*274,i//n*484)) for i,t in enumerate(T)]; C.save("tmp/caps.jpg",quality=88); print(len(T))
