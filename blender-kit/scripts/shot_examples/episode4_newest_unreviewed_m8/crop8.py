"""crop8.py SHOT FRAME x0 y0 x1 y1 OUT : one region of a frame at 1080x1920 on the processor, graded"""
import bpy,sys,os,json; sys.path.append("D:/AI slop for claude/render_work/swarm/look4/BEAUTY"); import post
d,f,x0,y0,x1,y1,o=sys.argv[1:8]; f,x0,y0,x1,y1=map(int,(f,x0,y0,x1,y1)); B=json.load(open(d+"/built.json")); bpy.ops.wm.open_mainfile(filepath=f"{os.path.abspath(d)}/pack/{B['code']}.blend"); sc=bpy.context.scene; r=sc.render; c=sc.cycles
c.device="CPU"; r.threads_mode="FIXED"; r.threads=3; c.denoising_use_gpu=False; c.samples=16; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1080,x1/1080,1-y1/1920,1-y0/1920
r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGB"; sc.frame_set(f); raw=os.path.abspath("work/raw_crop.png"); r.filepath=raw; bpy.ops.render.render(write_still=True); post.grade(raw,os.path.abspath(o),"look"); os.remove(raw)
from PIL import Image; Image.open(o).crop((x0,y0,x1,y1)).save(o); print("CROP ok")
