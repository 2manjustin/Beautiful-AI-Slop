import bpy,time,os,sys,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
FACE={"F1":[(270,230,690,660),(1310,110,1760,560)],"F2":[(210,190,660,600),(830,260,1130,600),(1360,190,1780,600)],"F3":[(60,130,480,520),(740,340,1150,650),(1530,130,1920,560)]}
pr=None
def openb(nm):
    global sc,c,r
    bpy.ops.wm.open_mainfile(filepath=f"{H}/blend/{nm}.blend"); sc=bpy.context.scene; c=sc.cycles; r=sc.render
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
    for d in pr.devices: d.use=d.type=="OPTIX"
    c.device="GPU"; r.use_persistent_data=True; c.denoising_use_gpu=True; r.image_settings.compression=0; r.resolution_x,r.resolution_y=1920,1080
base=dict(samples=12,adaptive_threshold=.05,max_bounces=5,diffuse_bounces=3,glossy_bounces=2,use_light_tree=True,denoising_quality="HIGH",denoising_prefilter="ACCURATE",use_adaptive_sampling=True)
def shot(nm,tag,seed,**o):
    for a,b in {**base,**o}.items(): setattr(c,a,b)
    c.seed=seed; r.filepath=f"{H}/prof/q_{nm}_{tag}_{seed}.png"; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t,np.asarray(Image.open(r.filepath).convert("RGB")).astype(np.float32)
CF={"old24":dict(samples=24,adaptive_threshold=.03),"s12":{},"s12_noLT":dict(use_light_tree=False),"s16_noLT":dict(samples=16,use_light_tree=False),"s24_noLT":dict(samples=24,adaptive_threshold=.03,use_light_tree=False),"s12_b4":dict(max_bounces=4,diffuse_bounces=2),"s8":dict(samples=8),"s12_fast":dict(denoising_prefilter="FAST"),"s12_bal":dict(denoising_quality="BALANCED")}
if __name__=="__main__":
    for nm in sys.argv[1].split(","):
        openb(nm); shot(nm,"warm",1); t,ref=shot(nm,"ref",7,samples=1024,adaptive_threshold=.002); print(nm,"ref %.0fs"%t,flush=True)
        for tag,o in CF.items():
            t1,a=shot(nm,tag,1,**o); t2,b=shot(nm,tag,2,**o); e=np.abs(a-ref).mean(2); f=np.mean([e[y0:y1,x0:x1].mean() for x0,y0,x1,y1 in FACE[nm]])
            print(f"{nm} {tag:9s} {min(t1,t2):.2f}s  err {e.mean():.2f}  p99 {np.percentile(e,99):.1f}  faces {f:.2f}  flicker {np.abs(a-b).mean():.2f}",flush=True)
