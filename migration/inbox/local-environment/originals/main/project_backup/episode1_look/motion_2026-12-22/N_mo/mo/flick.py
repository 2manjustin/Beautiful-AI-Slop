"""flick.py DIR f0 f1 [OUT.png] : flicker = how far a frame lies from the mean of its two neighbours, in levels (0-255), where the picture is otherwise still.  Prints per region and draws a map"""
import sys, glob, numpy as np
from PIL import Image
D,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=[np.asarray(Image.open(f"{D}/{i:04d}.png").convert("RGB")).astype(np.float32).mean(-1) for i in range(a,b+1)]
H,W=F[0].shape; X=np.stack(F); E=np.abs(X[1:-1]-(X[:-2]+X[2:])/2); m=E.mean(0); s=W/1080
from PIL import ImageFilter
R=dict(lantern=(0,270,200,660),pennant=(230,410,790,700),wood=(800,300,1070,1000),wall=(0,700,140,960),shoulderL=(100,1000,330,1210),shoulderR=(690,1020,1010,1240),torso=(410,1120,560,1420),cup=(130,1400,290,1580),table=(100,1600,1000,1760),bench=(0,1230,90,1420))
for n,(x0,y0,x1,y1) in R.items(): q=E[:,int(y0*s):int(y1*s),int(x0*s):int(x1*s)]; t=q.mean((1,2)); print(f"{n:10s} mean {q.mean():.2f}  p99 {np.percentile(q,99):.1f}  worst frame {t.max():.2f} (f{a+1+t.argmax()})")
if len(sys.argv)>4: Image.fromarray(np.clip(m*25,0,255).astype(np.uint8)).save(sys.argv[4])
