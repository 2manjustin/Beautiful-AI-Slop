"""skin.py : brightness of the faces in the pictures (limit .79, luminance of the finished sRGB picture)"""
from PIL import Image; import numpy as np
B=dict(waves=(.30,.42,.56,.52),b2cast=(.40,.51,.58,.555),polred=(.33,.43,.58,.53),polblue=(.33,.43,.58,.53),dooropen=(.38,.39,.58,.46),front=(.12,.55,.23,.575),hero=(.43,.53,.60,.585))
for k,b in B.items():
    im=Image.open(f"work/g_{k}.png").convert("RGB"); w,h=im.size; a=np.asarray(im.crop((int(b[0]*w),int(b[1]*h),int(b[2]*w),int(b[3]*h))),float)/255; l=a@[.2126,.7152,.0722]; print(k,[round(float(np.percentile(l,q)),2) for q in (50,95)])
