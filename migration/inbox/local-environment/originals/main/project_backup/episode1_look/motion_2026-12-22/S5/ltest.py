import sys,time,numpy as np,qual as Q,layers as L
from PIL import Image
nm=sys.argv[1]; Q.openb(nm); sc=Q.sc; H=Q.H
ref=np.asarray(Image.open(f"{H}/prof/q_{nm}_ref_7.png").convert("RGB")).astype(np.float32)
live,recv,bg=L.split(sc); print(nm,"live",len(live),"recv",len(recv),"bg roots",sorted({L.top(o) for o in bg}))
def setc(seed,**o):
    for a,b in {**Q.base,**o}.items(): setattr(Q.c,a,b)
    Q.c.seed=seed
def score(tag,ts,a,b):
    e=np.abs(a-ref).mean(2); f=np.mean([e[y0:y1,x0:x1].mean() for x0,y0,x1,y1 in Q.FACE[nm]]); print(f"{nm} {tag:10s} {ts:.2f}s err {e.mean():.2f} p99 {np.percentile(e,99):.1f} faces {f:.2f} flicker {np.abs(a-b).mean():.2f}",flush=True); return e
setc(1); L.rend(sc,f"{H}/prof/{nm}_full.exr"); a=L.view(L.load(f"{H}/prof/{nm}_full.exr")[...,:3]); b=np.asarray(Image.open(f"{H}/prof/q_{nm}_s12_1.png").convert("RGB")).astype(np.float32); print(nm,"my colour transform vs Blender's: mean diff %.3f max %.1f"%(np.abs(a-b).mean(),np.abs(a-b).max()))
L.cam_vis(live,False); setc(3,samples=160,adaptive_threshold=.01); t=time.time(); L.rend(sc,f"{H}/prof/{nm}_plate.exr"); print(nm,"plate %.0fs"%(time.time()-t),flush=True); P=L.load(f"{H}/prof/{nm}_plate.exr")
L.cam_vis(live,True); L.cam_vis(bg,False); sc.render.film_transparent=True; L.rend(sc,f"{H}/prof/w.exr") if False else None
for tag,o in (("lay12",{}),("lay16",dict(samples=16,adaptive_threshold=.04)),("lay24",dict(samples=24,adaptive_threshold=.03))):
    T,I=[],[]
    for s in (1,2):
        setc(s,**o); t=time.time(); L.rend(sc,f"{H}/prof/{nm}_{tag}_{s}.exr"); T.append(time.time()-t); I.append(L.view(L.over(L.load(f"{H}/prof/{nm}_{tag}_{s}.exr"),P)))
    e=score(tag,min(T),*I)
Image.fromarray(np.clip(I[0]+.5,0,255).astype(np.uint8)).save(f"{H}/prof/{nm}_lay.png"); Image.fromarray(np.clip(e*8,0,255).astype(np.uint8)).resize((960,540)).save(f"{H}/prof/{nm}_errmap.png")
