"""keyframed elbow / shoulder / head / leg test through scene.frame_set -> work/anim.png"""
import sys, os, math
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,"skill","scripts")); sys.path.insert(0,H)
import bpy, brick_engine as E, figure_sculpt as FS, figure_e as FE, room as R
from PIL import Image
r=math.radians; cam,tgt=E.reset_scene((640,400),engine="CYCLES",samples=16); FS.reset(); sc=bpy.context.scene; sc.cycles.denoiser="OPENIMAGEDENOISE"
for i,n in enumerate(("TEEN","GRANDPA","GRANDMA","MOM","GIRL")):
    f=FE.Figure(n); f.root.location=(-6+3*i,0,0)
    for fr,el,sh,hd,lg in ((1,0,0,-70,0),(12,-60,-20,0,-44),(24,-125,-50,70,-88)):
        for s in "LR":
            f.elbows[s].rotation_euler=(r(el),0,0); f.elbows[s].keyframe_insert("rotation_euler",frame=fr); f.arms[s].rotation_euler=(r(sh),0,0); f.arms[s].keyframe_insert("rotation_euler",frame=fr); f.legs[s].rotation_euler=(r(lg),0,0); f.legs[s].keyframe_insert("rotation_euler",frame=fr)
        f.head.rotation_euler=(0,0,r(hd)); f.head.keyframe_insert("rotation_euler",frame=fr)
cam.location=(9,-15,5); tgt.location=(0,0,2.5); cam.data.lens=42; cam.data.dof.use_dof=False; R.light_rig(cam.location,(0,0,2.5))
S=Image.new("RGB",(1280,800))
for k,fr in enumerate((1,8,16,24)):
    sc.frame_set(fr); sc.render.filepath=os.path.join(H,"work",f"an{fr}.png"); bpy.ops.render.render(write_still=True); S.paste(Image.open(sc.render.filepath).convert("RGB"),((k%2)*640,(k//2)*400))
S.save(os.path.join(H,"work","anim.png"))
