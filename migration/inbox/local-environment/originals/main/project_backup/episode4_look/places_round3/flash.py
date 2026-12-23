"""flash.py render BLEND | measure : proof of the flash rate from rendered frames (3 seconds, 24 fps)"""
import sys, os, glob; H=os.path.dirname(os.path.abspath(__file__)); n=sys.argv[2]; D=f"{H}/work/flash_{n}"; os.makedirs(D,exist_ok=True)
if sys.argv[1]=="render":
    import bpy; p=bpy.context.preferences.addons["cycles"].preferences; bpy.ops.wm.open_mainfile(filepath=f"{H}/work/t_{n}.blend"); sc=bpy.context.scene; r=sc.render; p.compute_device_type="OPTIX"; p.get_devices()
    for d in p.devices: d.use=d.type=="OPTIX"
    sc.cycles.device="GPU"; sc.cycles.samples=8; sc.cycles.denoising_use_gpu=True; r.use_persistent_data=True; r.resolution_x,r.resolution_y=216,384; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGB"
    for f in range(1,73): sc.frame_set(f); r.filepath=f"{D}/{f:03d}.png"; bpy.ops.render.render(write_still=True)
    print("FRAMES",len(glob.glob(D+"/*.png")))
else:
    import numpy as np; from PIL import Image
    A=np.stack([np.asarray(Image.open(f).convert("RGB"),float)/255 for f in sorted(glob.glob(D+"/*.png"))]); lin=np.where(A<=.04045,A/12.92,((A+.055)/1.055)**2.4); L=lin@np.array([.2126,.7152,.0722])
    def swings(x,th=.10):      # opposing changes of relative luminance of at least th (a flash = two of them)
        n=0; lo=hi=x[0]; d=0
        for v in x:
            if d>=0:
                hi=max(hi,v)
                if hi-v>=th: n+=1; d=-1; lo=v
            if d<=0:
                lo=min(lo,v)
                if v-lo>=th: n+=d!=0 or 1; d=1; hi=v
        return n
    g=L.reshape(len(L),48,8,27,8).mean((2,4)).reshape(len(L),-1); w=[max(swings(g[i:i+25,k])/2 for i in range(len(g)-24)) for k in range(g.shape[1])]; R=(lin[...,0]-lin[...,2]).mean((1,2)); s=np.sign(R-R.mean()); c=int((s[1:]!=s[:-1]).sum())
    print(n,"frames",len(L),"| red/blue changes in 3 s:",c,"=",round(c/3,2),"per s | worst small area: flashes in any 1 s",max(w),"| share of picture that flashes at all",round(float(np.mean(np.array(w)>=.5)),2),"| peaks of red at frames",[i+1 for i in range(1,len(R)-1) if R[i]>R[i-1] and R[i]>=R[i+1] and R[i]>R.mean()])
