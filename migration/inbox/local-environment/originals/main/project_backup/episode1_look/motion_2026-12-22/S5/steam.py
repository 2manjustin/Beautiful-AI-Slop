import bpy,glob,os,numpy as np
from PIL import Image
c=open('work/ix_c6.txt').read().strip(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(f'work/{c}/pack/*.blend')[0])); sc=bpy.context.scene; r=sc.render
st=[o for o in sc.objects if 'steam' in o.name.lower()]; print('INFO',[(o.name,[m.material.node_tree and [n.type for n in m.material.node_tree.nodes] for m in o.material_slots]) for o in st],'transparent bounces',sc.cycles.transparent_max_bounces)
sc.cycles.device='CPU'; sc.cycles.samples=48; sc.cycles.use_animated_seed=False; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=100; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.48,.76,.30,.45; S=None
for n,f in enumerate((99,197,225)):
    I=[]
    for hide in (False,True):
        sc.frame_set(f)
        for o in st: o.hide_render=hide
        r.filepath=os.path.abspath('work/t6.png'); bpy.ops.render.render(write_still=True); I.append(Image.open('work/t6.png').convert('RGB'))
    a,b=[np.asarray(i).astype(float) for i in I]; d=(a-b).mean(2); print('INFO f',f,'darker than -3:',round(float((d<-3).mean()),5),'min',d.min().round(1),'max',d.max().round(1),'mean where >2',d[d>2].mean().round(1))
    w,h=I[0].size; S=S or Image.new('RGB',(w*3,h*2)); [S.paste(i,(n*w,m*h)) for m,i in enumerate(I)]
S.save('work/ov.jpg',quality=94); D=Image.fromarray(np.uint8(np.clip(128+4*d,0,255))); D.save('work/ov2.jpg')
