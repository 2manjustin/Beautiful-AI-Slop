import sys, json; from PIL import Image; import numpy as np
N=sys.argv[2:]; ims=[Image.open(f"out/{n}.png").convert("RGB") for n in N]; h=1150; ims=[i.resize((int(i.width*h/i.height),h)) for i in ims]
S=Image.new("RGB",(sum(i.width for i in ims),h)); x=0
for i in ims: S.paste(i,(x,0)); x+=i.width
S.save(sys.argv[1],quality=92)
