"""old (full, 24 samples) vs new (plate + live layer) on the same moving frames: difference, flicker where nothing moves, stale-shadow check, zoomed crops"""
import numpy as np,layers as L,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
C=os.path.dirname(os.path.abspath(__file__))+"/clip/"; fr=range(50,62); P=L.load(C+"plate.exr")
def one(f): 
    fg=L.load(f"{C}layer24_{f:03d}.exr"); q=f"{C}layer16_{f:03d}.exr"; return L.view(L.load(f"{C}full24_{f:03d}.exr")[...,:3]).astype(np.float32),L.view(L.over(fg,P)).astype(np.float32),L.view(L.over(L.load(q),P)).astype(np.float32),fg[...,3]
R=[one(f) for f in fr]; A,B,B16=[np.stack([r[i] for r in R]) for i in range(3)]; al=np.stack([r[3] for r in R]); still=al.max(0)<.01
print("background share of frame %.0f%%"%(still.mean()*100))
for n,X in (("old24",A),("new24",B),("new16",B16)):
    d=np.abs(np.diff(X,axis=0)).mean(-1); print(f"{n}: frame-to-frame change, background {d[:,still].mean():.2f}  live area {d[:,~still].mean():.2f}")
# noise-free background bias = stale shadows / wrong light in the plate
m=(A.mean(0)-P_ if False else A.mean(0)-B.mean(0)); print("mean background offset old-new (0-255): %.2f, p99 %.2f"%(np.abs(m).mean(-1)[still].mean(),np.percentile(np.abs(m).mean(-1)[still],99)))
print("old vs new24 per frame %.2f, new16 vs new24 %.2f"%(np.abs(A-B).mean(),np.abs(B16-B).mean()))
i=8; W=[]; box=[(280,200,760,680),(1300,80,1780,560),(560,560,1040,1040),(700,100,1180,580)]
S=Image.new("RGB",(480*4,480*3)); d=ImageDraw.Draw(S)
for r,(n,X) in enumerate((("OLD 24",A),("NEW 24",B),("NEW 16",B16))):
    im=Image.fromarray(np.clip(X[i]+.5,0,255).astype(np.uint8)); im.save(f"clip/{n.replace(' ','')}.png")
    for k,b in enumerate(box): S.paste(im.crop(b),(k*480,r*480))
    d.text((8,r*480+6),n,fill="yellow",font_size=26)
S.save("clip/crops.png"); Image.fromarray(np.clip(np.abs(m)*10,0,255).astype(np.uint8)).resize((960,540)).save("clip/offset.png")
