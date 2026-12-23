import sys,os
from PIL import Image
n=sys.argv[1].split(","); w,h=432,768; S=Image.new("RGB",(w*len(n),h))
for i,q in enumerate(n):
    p=f"work/g_{q}.png"
    if os.path.exists(p): S.paste(Image.open(p).resize((w,h)),(w*i,0))
S.save("work/look.jpg",quality=92)
