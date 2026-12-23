# usage: python crops.py <design dir with F1-3.png> <out.jpg>   original crop on top, design crop below, same frame region
import sys,os
from PIL import Image,ImageDraw
L=os.path.dirname(os.path.abspath(__file__)); D,out=sys.argv[1:3]
T={"F1":"t197.5","F2":"t211","F3":"t44.5"}
# name: frame, box in 1920x1080 px
B={"Grandpa":("F1",(60,180,1010,1080)),"Leo":("F1",(1000,80,1920,1080)),"NaiNai F2":("F2",(120,160,860,1000)),"Grandpa F2":("F2",(660,220,1300,900)),"Leo F2":("F2",(1250,140,1920,1080)),"Mom":("F3",(0,100,680,1000)),"Mei":("F3",(600,320,1240,860)),"NaiNai F3":("F3",(1330,100,1920,1000))}
W,H=480,480; o=Image.new("RGB",(W*len(B),H*2),(20,20,20)); d=ImageDraw.Draw(o)
for i,(n,(f,b)) in enumerate(B.items()):
    for r,p in enumerate((f"{L}/target/{T[f]}.png",f"{D}/{f}.png")):
        im=Image.open(p).convert("RGB").resize((1920,1080)).crop(b); im.thumbnail((W-4,H-4)); o.paste(im,(i*W,r*H))
    d.text((i*W+6,4),n,fill="yellow",font_size=22)
o.save(out,quality=90)
import numpy as np
for f,t in T.items():
    a=np.asarray(Image.open(f"{L}/target/{t}.png").convert("RGB").resize((960,540)),float);b=np.asarray(Image.open(f"{D}/{f}.png").convert("RGB").resize((960,540)),float)
    g=lambda x:x.mean(2)
    print(f,"mean rgb orig",a.mean((0,1)).round(),"ours",b.mean((0,1)).round(),"| luma p5/50/95 orig",np.percentile(g(a),(5,50,95)).round(),"ours",np.percentile(g(b),(5,50,95)).round())
