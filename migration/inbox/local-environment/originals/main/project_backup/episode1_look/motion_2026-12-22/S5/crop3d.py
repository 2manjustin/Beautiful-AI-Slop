"""crop3d.py SHOTDIR FRAMES OUT x0,x1,y0,y1(from top) : enlarged piece of the picture, processor only"""
import bpy, sys, os, glob
d,fr,out,bx=sys.argv[1:5]; x0,x1,y0,y1=map(float,bx.split(',')); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(f"{d}/pack/*.blend")[0])); sc=bpy.context.scene; r=sc.render; sc.cycles.device="CPU"; r.threads_mode="FIXED"; r.threads=3; r.resolution_percentage=60; sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3; r.image_settings.file_format="PNG"; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0
from PIL import Image, ImageDraw
I=[]
for f in map(int,fr.split(',')): sc.frame_set(f); p=os.path.abspath(f"{d}/cr_{f:03d}.png"); r.filepath=p; bpy.ops.render.render(write_still=True); I.append((f,Image.open(p).convert("RGB")))
w,h=I[0][1].size; n=6; S=Image.new("RGB",(w*n,h*((len(I)+n-1)//n)))
for k,(f,i) in enumerate(I): ImageDraw.Draw(i).text((4,4),str(f),fill="white"); S.paste(i,(k%n*w,k//n*h))
S.save(out,quality=90); print("CROP",out,S.size)
