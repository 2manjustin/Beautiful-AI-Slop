"""meas.py : picture checks over all frames of work/motion_g -> brightness jumps, frame-to-frame change, strips"""
import numpy as np; from PIL import Image
F=[np.asarray(Image.open(f"work/motion_g/{f:04d}.png").convert("RGB")).astype(float) for f in range(1,169)]; L=[x.mean() for x in F]; d=np.diff(L); print("brightness", round(min(L[14:]),1), round(max(L[14:]),1), "largest step after landing", round(abs(d[14:]).max(),2), "at", int(abs(d[14:]).argmax())+16)
bg=[x[60:150,100:330].mean() for x in F]; print("plain wall: spread f20-168", round(np.std(bg[19:]),2), "step", round(abs(np.diff(bg[19:])).max(),2)); m=[abs(a-b).mean() for a,b in zip(F,F[1:])]; print("change per frame 1-20", [round(v,1) for v in m[:20]]); print("later mean/max", round(np.mean(m[20:]),2), round(max(m[20:]),2), int(np.argmax(m[20:]))+22); print("identical frames", sum(v<.01 for v in m))
def strip(fr,box,name,n,s=1.):
    w,h=int((box[2]-box[0])*s),int((box[3]-box[1])*s); S=Image.new("RGB",(w*n,h*((len(fr)+n-1)//n)))
    for i,f in enumerate(fr): S.paste(Image.fromarray(F[f-1].astype("uint8")).crop(box).resize((w,h)),((i%n)*w,(i//n)*h))
    S.save(f"work/{name}.jpg",quality=92)
strip(range(96,112),(60,320,360,560),"s_baby",8,.85); strip(range(1,17),(0,0,432,768),"s_pan",8,.55); strip(range(22,46),(0,370,432,450),"s_thumb",3,1.4)
