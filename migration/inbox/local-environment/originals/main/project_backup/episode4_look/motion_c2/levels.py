"""levels.py : skin values and noise of the full-quality check frames"""
import json, os, numpy as np; from PIL import Image
S=json.load(open("work/skin.json")); L=lambda a:a@[.2126,.7152,.0722]
for f,J in S.items():
    for w in ("Mac","PC"):
        p=f"work/final_probe_{w}/g_{int(f):04d}.png"
        if not os.path.exists(p): continue
        a=L(np.asarray(Image.open(p).convert("RGB"),float)/255); print("LEVEL",f,w," | ".join(f"{k} med {np.median(q):.2f} p95 {np.percentile(q,95):.2f}" for k,q in ((k,a[np.array(P)[:,1],np.array(P)[:,0]]) for k,P in sorted(J.items()) if len(P)>=40)))
for f in (int(k) for k in S):
    n=f"work/noise/{f:04d}_"
    if os.path.exists(n+"ref.png"): A,B,R=(L(np.asarray(Image.open(n+x+".png").convert("RGB"),float)) for x in ("a","b","ref")); d=A-B; e=A-R; print("NOISE",f,"of 255: grain between two seeds",round(d.std()/2**.5,2),"p99",round(np.percentile(abs(d),99)/2**.5,1),"| error against 256 samples",round(e.std(),2),"p99",round(np.percentile(abs(e),99),1))
