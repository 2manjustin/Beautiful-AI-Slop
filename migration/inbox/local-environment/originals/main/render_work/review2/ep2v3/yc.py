import sys,subprocess,numpy as np
p=subprocess.run(['ffmpeg','-nostdin','-v','error','-i','s1/test.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,768,432,3).astype(int)
for i,f in enumerate(a[:16]):
  r,g,b=f[...,0],f[...,1],f[...,2]
  m=(r>200)&(g>150)&(b<90); m[:330]=0
  y,x=np.nonzero(m); print(i+1,round(x.mean()),round(y.mean()),y.max(),len(y))
