from PIL import Image; import numpy as np
for n in ("faces2","yale"):
    a=np.asarray(Image.open(f"out/{n}.png").convert("L")).astype(float); h,w=a.shape
    if n=="yale": print(n,"darkest 1% in the face",np.percentile(a[int(h*.39):int(h*.53),int(w*.27):int(w*.74)],1)); continue
    for i,x in enumerate((.095,.297,.497,.698,.90)): c=a[int(h*.54):int(h*.70),int((x-.04)*w):int((x+.04)*w)]; print(n,i,"darkest 1%",np.percentile(c,1),"skin",np.median(c))
