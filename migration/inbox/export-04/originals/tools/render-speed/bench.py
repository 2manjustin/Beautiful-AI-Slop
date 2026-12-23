import bpy,time,os,sys,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=H+"/../M/w/mo/f1.blend"); sc=bpy.context.scene; c=sc.cycles
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
c.device="GPU"; sc.render.use_persistent_data=True; sc.render.resolution_percentage=100; sc.render.image_settings.file_format="PNG"
print("now: denoiser",c.denoiser,"gpu",getattr(c,"denoising_use_gpu",None),"quality",getattr(c,"denoising_quality",None),"spp",c.samples,flush=True)
ref=None
def go(n,w,spp,den,gpu,thr=.03,b=5,q="HIGH"):
    global ref
    sc.render.resolution_x,sc.render.resolution_y=w,w*9//16; c.samples=spp; c.denoiser=den; c.adaptive_threshold=thr; c.max_bounces=b
    if hasattr(c,"denoising_use_gpu"): c.denoising_use_gpu=gpu
    if hasattr(c,"denoising_quality") and den!="OPTIX": c.denoising_quality=q
    T=[]
    for f in (54,56,58):
        sc.frame_set(f); sc.render.filepath=f"{H}/{n}_{f}.png"; t=time.time(); bpy.ops.render.render(write_still=True); T.append(time.time()-t)
    a=np.asarray(Image.open(f"{H}/{n}_58.png").convert("RGB").resize((1920,1080),Image.LANCZOS)).astype(float)
    if ref is None: ref=a
    print(f"{n:22s} first {T[0]:.1f}s then {np.mean(T[1:]):.2f}s/frame  diff vs best {np.abs(a-ref).mean():.2f}/255",flush=True)
O="OPENIMAGEDENOISE"
go("1080_24_cpuDN",1920,24,O,False); go("1080_24_gpuDN",1920,24,O,True); go("1080_12_gpuDN",1920,12,O,True,.05); go("1080_8_optix",1920,8,"OPTIX",True,.05)
go("1440_16_gpuDN",1440,16,O,True,.05,4); go("1280_16_gpuDN",1280,16,O,True,.05,4)
