import sys,os; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0]=[H,H+"/skill/scripts"]
import numpy as np, hairshell as HS, figure_e as FE
o=HS.shell
def cap(cid,*a,**k):
    r=o(cid,*a,**k)
    if cid=="GRANDMA": cap.r=r
    return r
HS.shell=cap; f=FE.Figure("GRANDMA"); V,F=cap.r[:2]
F=np.array([list(x) for x in F]); print(np.shape(V),F.shape,f.hw,f.hd,f.hh)
for d in("D","E"): np.savez_compressed(f"{H}/../{d}/skill/scripts/nainai.npz",V=np.asarray(V),F=F,dims=np.array([f.hw,f.hd,f.hh]))
