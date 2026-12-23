import bpy,glob,os
from PIL import Image,ImageDraw
c=open('work/ix_c8.txt').read().strip(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(f'work/{c}/pack/*.blend')[0])); sc=bpy.context.scene; r=sc.render; o=bpy.data.objects['GRANDPA_cfL']
print('INFO',o.parent.name,[round(x,3) for x in o.dimensions],[round(x,3) for x in o.scale],[round(x,3) for x in o.location],bool(o.animation_data),[m.type for m in o.modifiers],[tuple(round(v,2) for v in q) for q in o.bound_box][::6]); a=bpy.data.objects['GRANDPA_armmL']; print('INFO arm',a.parent.name,[round(x,3) for x in a.dimensions],[m.type for m in a.modifiers])
sc.cycles.device='CPU'; sc.cycles.samples=24; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=60; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.38,.70,.30,.50
s0=o.scale.copy(); F=(17,33,37,43,55,68,70,72); rows=[]
for k in (1.,.92,.84):
    o.scale=(s0.x*k,s0.y*k,s0.z); L=[]
    for f in F: sc.frame_set(f); o.scale=(s0.x*k,s0.y*k,s0.z); r.filepath=os.path.abspath('work/t8.png'); bpy.ops.render.render(write_still=True); L.append(Image.open('work/t8.png').convert('RGB'))
    rows.append(L)
w,h=rows[0][0].size; S=Image.new('RGB',(w*8,h*3)); [(S.paste(i,(n*w,m*h)),ImageDraw.Draw(S).text((n*w+4,m*h+4),str(F[n]),fill='white')) for m,L in enumerate(rows) for n,i in enumerate(L)]; S.save('work/ov.jpg',quality=93); print('INFO done',S.size)
