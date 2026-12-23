import sys
from PIL import Image
import numpy as np
for a in sys.argv[1:]:
    f,x0,y0,x1,y1=a.split(','); I=np.asarray(Image.open(f).convert('RGB').resize((1080,1920))).astype(float)/255; q=I[int(y0):int(y1),int(x0):int(x1)].reshape(-1,3); L=q@[.2126,.7152,.0722]; k=L>.45; print(f,'luma p50 %.3f p90 %.3f'%tuple(np.percentile(L[k],[50,90])),'rgb',q[k].mean(0).round(2))
