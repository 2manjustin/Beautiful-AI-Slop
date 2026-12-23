import bpy,time,os,sys,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); nm=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=f"{H}/blend/{nm}.blend"); sc=bpy.context.scene; c=sc.cycles; r=sc.render
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
c.device="GPU"; r.use_persistent_data=True; c.denoising_use_gpu=True
fig=[o for o in sc.objects if o.type=="EMPTY" and o.name.startswith("GRANDPA")]; print("anim target",[o.name for o in fig][:3])
base=dict(samples=12,adaptive_threshold=.05,max_bounces=5,diffuse_bounces=3,glossy_bounces=2,use_light_tree=True,use_denoising=True,denoising_quality="HIGH",denoising_prefilter="ACCURATE",use_auto_tile=True,use_fast_gi=False)
k=[0]
def go(tag,comp=15,dof=True,move=True,w=1920,**o):
    for a,b in {**base,**o}.items():
        try: setattr(c,a,b)
        except Exception as e: print(a,e)
    r.image_settings.compression=comp; sc.camera.data.dof.use_dof=dof; r.resolution_x,r.resolution_y=w,w*9//16; T=[]
    for i in range(4):
        k[0]+=1
        if move and fig: fig[0].rotation_euler.z+=.004
        r.filepath=f"{H}/prof/{nm}_{tag}.png"; t=time.time(); bpy.ops.render.render(write_still=True); T.append(time.time()-t)
    print(f"{nm} {tag:18s} first {T[0]:.2f} then {np.mean(T[1:]):.2f}",flush=True)
go("base"); go("still",move=False); go("spp1",samples=1); go("spp1_noden",samples=1,use_denoising=False); go("nocomp",comp=0)
go("nolighttree",use_light_tree=False); go("nodof",dof=False); go("b3",max_bounces=3,diffuse_bounces=2,glossy_bounces=1); go("b2",max_bounces=2,diffuse_bounces=1,glossy_bounces=1)
go("prefast",denoising_prefilter="FAST"); go("qbal",denoising_quality="BALANCED"); go("notile",use_auto_tile=False); go("spp24",samples=24,adaptive_threshold=.03); go("w1440",w=1440)
