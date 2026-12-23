import bpy,glob,os,numpy as np,json
from PIL import Image
c=open('work/ix_c6.txt').read().strip(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(f'work/{c}/pack/*.blend')[0])); sc=bpy.context.scene; r=sc.render; sc.frame_set(180)
b=json.load(open(f'work/{c}/track.json'))['faces']['GIRL']['180']; sc.cycles.device='CPU'; sc.cycles.samples=24; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=40; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=max(0,b[0]),b[2],1-b[3],1-b[1]
sc.view_settings.view_transform='Raw'
L=[o for o in sc.objects if o.type=='LIGHT' and not o.hide_render]; W=[]
def go():
    r.filepath=os.path.abspath('work/t6.png'); bpy.ops.render.render(write_still=True); a=np.asarray(Image.open('work/t6.png').convert('RGB')).astype(float)/255; h,w=a.shape[:2]; return a[int(h*.45):,int(w*.35):].mean(axis=(0,1))
base=go(); print('INFO all',base.round(3))
for o in L: o.hide_render=True; d=base-go(); o.hide_render=False; W.append((round(float(d[0]),4),o.name,round(o.data.energy,1)))
[print('INFO',*w) for w in sorted(W,reverse=True)]
