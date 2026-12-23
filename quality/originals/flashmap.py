import sys, glob, numpy as np; from PIL import Image
sys.argv=[sys.argv[0], *sys.argv[1:]]; src=open("flash5.py",encoding="utf8").read(); exec(src[:src.index("for n, E in")])
E=events(g(L),.10,.80); s=[]; st=0
for i in range(len(E)):
    w=E[max(st,i-2):i+1]
    for sg in (1,-1):
        if (w==sg).any(0).mean()>=.25 and (not s or s[-1][1]!=sg): s.append((i+1,sg,round((w==sg).any(0).mean(),3))); st=i+1; break
print(s); m=(E!=0).sum(0).reshape(48,27); print("changes per cell, rows of 48 (every 2nd):"); [print("".join("%2d"%v for v in r)) for r in m[::2]]
b=g(L).reshape(len(L),48,27); print("mean brightness per frame", [round(float(v),3) for v in b.mean((1,2))][:24])
