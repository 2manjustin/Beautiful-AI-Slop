import sys
from PIL import Image
b=Image.open("../../lk2/board.jpg").convert("RGB"); t=sys.argv[1]
R=[("EP4","s01",1),("EP4","s04",0),("EP3","s08",4),("EP2","s01",2),("EP2","s08",3)]
s=Image.new("RGB",(1920,360*5))
for i,(e,n,r) in enumerate(R):
    x=b.crop((0,540*r,2880,540*r+540)).resize((1920,360),Image.LANCZOS)
    x.paste(Image.open(f"out/{t}/{e}/stills/{n}.png").convert("RGB").resize((640,360),Image.LANCZOS),(640,0)); s.paste(x,(0,360*i))
s.save(f"cmp_{t}.jpg",quality=92)
