import sys
from PIL import Image
n=sys.argv[2].split(","); w,h=map(int,sys.argv[3].split("x")); c=int(sys.argv[4]) if len(sys.argv)>4 else 2; C=Image.new("RGB",(c*w,-(-len(n)//c)*h))
for i,x in enumerate(n): C.paste(Image.open(x if "." in x else f"work/g_{x}.png").convert("RGB").resize((w,h)),(i%c*w,i//c*h))
C.save(sys.argv[1],quality=92)
