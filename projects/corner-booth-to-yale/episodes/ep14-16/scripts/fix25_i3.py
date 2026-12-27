# i3 picture 5: a sliver of hand pokes through the laptop screen: take that piece of the screen from picture 4
import numpy as np
from PIL import Image
D='/tmp/e25/film/i3/graded/'; a=np.asarray(Image.open(D+'0004.png').convert('RGB')).astype(int); b=np.asarray(Image.open(D+'0005.png').convert('RGB')).copy()
Y=slice(1080,1370); X=slice(80,215); R=(slice(1050,1400),slice(230,480)); best=min((np.abs(a[1050+dy:1400+dy,230+dx:480+dx]-b[R].astype(int)).mean(),dy,dx) for dy in range(-20,21) for dx in range(-20,21)); _,dy,dx=best; print(best)
b[Y,X]=a[1080+dy:1370+dy,80+dx:215+dx]; Image.fromarray(b).save(D+'0005.png')
