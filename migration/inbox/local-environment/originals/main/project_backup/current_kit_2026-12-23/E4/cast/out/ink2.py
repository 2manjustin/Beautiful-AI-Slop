from PIL import Image; import numpy as np
a=np.asarray(Image.open("out/faces2.png").convert("L")).astype(float); h,w=a.shape
for n,x in zip(("disbelief","for_yale","satisfied","uhoh","flat"),(.095,.297,.497,.698,.90)):
    c=a[int(h*.72):int(h*.90),int((x-.04)*w):int((x+.04)*w)]; print(n,"1/2/3/5%",[round(float(np.percentile(c,p))) for p in (1,2,3,5)])
