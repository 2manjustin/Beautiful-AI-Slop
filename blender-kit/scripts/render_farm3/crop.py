import sys
from PIL import Image,ImageDraw
# crop.py OUT PATH[:x0,y0,x1,y1] ... : whole picture on the left, enlarged part beside it
X=[]
for a in sys.argv[2:]:
    p,_,b=a.partition("@"); im=Image.open(p).convert("RGB"); h=1000; w=im.resize((562,h),Image.LANCZOS); X.append(w)
    if b: c=im.crop(tuple(map(int,b.split(",")))); X.append(c.resize((int(c.width*h/c.height),h),Image.LANCZOS))
C=Image.new("RGB",(sum(x.width for x in X)+4*len(X),1000)); x=0
for q in X: C.paste(q,(x,0)); x+=q.width+4
C.save(sys.argv[1],quality=95)
