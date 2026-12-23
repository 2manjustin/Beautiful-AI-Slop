"""same frames from PC and Mac: difference, colour shift, comparison with the high-quality level of noise; crops"""
import sys,numpy as np,layers as L
from PIL import Image,ImageDraw
K=sys.argv[1]; R=lambda w,n:L.load(f"{K}/results_{w}/{n}.exr")
def comp(w,f,p): return L.view(L.over(R(w,f"layer16_{f:03d}"),R(p,"plate160_056")))
A,B=comp("pc",58,"pc"),comp("mac",58,"mac"); boxes={"Grandpa":(280,200,760,680),"Leo":(1300,80,1780,560),"jacket":(560,560,1040,1040),"pennant":(700,100,1180,580)}
def rep(n,a,b):
    d=np.abs(a-b).mean(-1); s=(b-a).mean((0,1)); g=np.abs((b-a).reshape(135,8,240,8,3).mean((1,3))); print(f"{n}: diff {d.mean():.2f} p99 {np.percentile(d,99):.1f} max {d.max():.0f} | colour shift R{s[0]:+.2f} G{s[1]:+.2f} B{s[2]:+.2f} | largest 8px-block shift p99 {np.percentile(g,99):.2f} | "+" ".join(f"{k} {d[y0:y1,x0:x1].mean():.2f}" for k,(x0,y0,x1,y1) in boxes.items()))
rep("new method Mac vs PC f58",A,B); rep("new method Mac vs PC f50",comp("pc",50,"pc"),comp("mac",50,"mac")); rep("Mac layer on PC background",A,comp("mac",58,"pc"))
v=lambda w,f:L.view(R(w,f"full24_{f:03d}")[...,:3]); rep("old method Mac vs PC f58",v("pc",58),v("mac",58)); rep("yardstick PC new vs PC old f58",v("pc",58),A)
S=Image.new("RGB",(1920,1440)); d=ImageDraw.Draw(S); I=lambda x:Image.fromarray(np.clip(x+.5,0,255).astype(np.uint8))
for r,(n,X) in enumerate((("PC",A),("MAC",B),("DIFFERENCE x8",np.abs(A-B)*8))):
    for k,b in enumerate(boxes.values()): S.paste(I(X).crop(b),(k*480,r*480))
    d.text((8,r*480+6),n,fill="yellow",font_size=26)
S.save(f"{K}/pc_vs_mac.png")
