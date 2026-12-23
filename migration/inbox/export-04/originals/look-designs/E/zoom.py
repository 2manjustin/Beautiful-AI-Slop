"""python zoom.py : 2x side-by-side zooms (original | ours) from work/big.png -> work/z1..z4.png"""
from PIL import Image
o=Image.open("work/big.png")
def z(b,out):
    w,h=b[2]-b[0],b[3]-b[1]; r=Image.new("RGB",(w*4,h*2)); r.paste(o.crop(b).resize((w*2,h*2),3),(0,0)); r.paste(o.crop((b[0]+960,b[1],b[2]+960,b[3])).resize((w*2,h*2),3),(w*2,0)); r.save(out)
z((40,50,520,540),"work/z1.png"); z((560,40,960,540),"work/z2.png"); z((60,600,580,1030),"work/z3.png"); z((0,1120,560,1520),"work/z4.png"); z((560,1120,960,1520),"work/z5.png"); z((640,600,960,1080),"work/z6.png")
