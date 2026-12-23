"""strip.py CLIP frames cols [x0,y0,x1,y1] : chosen frames of a test side by side -> work/strip.jpg"""
import sys,os
from PIL import Image, ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); c=sys.argv[1]; F=[int(x) for x in eval(sys.argv[2])]; n=int(sys.argv[3]); b=eval(sys.argv[4]) if len(sys.argv)>4 else (0,0,432,768)
I=[Image.open(f"{H}/work/{c}/motion/{f:04d}.png").convert("RGB").crop(b) for f in F]; w,h=I[0].size; S=Image.new("RGB",(w*n,h*((len(I)+n-1)//n)))
for i,(f,m) in enumerate(zip(F,I)): ImageDraw.Draw(m).text((4,3),str(f),fill="white"); S.paste(m,(w*(i%n),h*(i//n)))
if S.width>2000: S=S.resize((2000,int(S.height*2000/S.width)))
S.save(f"{H}/work/strip.jpg",quality=90)
