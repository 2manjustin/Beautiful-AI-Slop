"""clip.py mode:spp:start:step:count[,...] : moving-frame test on the tea clip with the camera locked"""
import sys,time,os,numpy as np,bpy,layers as L
H=os.path.dirname(os.path.abspath(__file__)); 
bpy.ops.wm.open_mainfile(filepath=f"{H}/../M/w/mo/f1.blend"); sc=bpy.context.scene; c=sc.cycles; r=sc.render
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
c.device="GPU"; c.denoising_use_gpu=True; r.use_persistent_data=True; r.resolution_x,r.resolution_y=1920,1080; r.resolution_percentage=100; c.use_animated_seed=True
sc.frame_set(50); cam=sc.camera; dep=bpy.context.evaluated_depsgraph_get(); mw=cam.evaluated_get(dep).matrix_world.copy()
for k in list(cam.constraints): cam.constraints.remove(k)
cam.animation_data_clear(); cam.data.animation_data_clear(); cam.parent=None; cam.matrix_world=mw
sp=L.auto_split(sc,range(50,62,3)); print("live",len(sp[0]),"recv",sorted({L.top(o) for o in sp[1]}),"moving extras",sorted({L.top(o) for o in sp[0]}-set(L.LIVE)))
for job in sys.argv[1].split(","):
    mode,spp,a,st,n=job.split(":"); spp,a,st,n=map(int,(spp,a,st,n)); c.samples=spp; c.adaptive_threshold={12:.05,16:.04}.get(spp,.03 if spp<100 else .01); L.set_mode(sc,sp,mode); T=[]
    for i in range(n):
        f=a+i*st; sc.frame_set(f); t=time.time(); L.rend(sc,f"{H}/clip/plate.exr" if mode=="plate" else f"{H}/clip/{mode}{spp}_{f:03d}.exr"); T.append(time.time()-t)
    print(f"{mode}{spp}: first {T[0]:.2f}s then {np.mean(T[1:]) if n>1 else 0:.2f}s/frame",flush=True)
