import bpy, math
from mathutils import Vector, Matrix
s=bpy.context.scene; s.frame_set(66)
def leo(o):
    while o:
        if o.name.startswith("TEEN"): return True
        o=o.parent
    return False
for o in s.objects:
    if o.type!='LIGHT' and not leo(o): o.visible_camera=False
D=bpy.data.objects; dg=bpy.context.evaluated_depsgraph_get()
def box(n):
    o=D[n].evaluated_get(dg); v=[o.matrix_world@Vector(c) for c in o.bound_box]; return v
v=box("TEEN_headm"); h=sum(v,Vector())/8; w=max((a-b).length for a in v for b in v)
hv=box("TEEN_hair"); top=max(p.z for p in hv); bot=min(p.z for p in v)
f=D["TEEN_face"].matrix_world.translation-D["TEEN_head"].matrix_world.translation; cam0=s.camera.matrix_world.translation
f=(f-Vector((0,0,f.z))).normalized(); t=(cam0-h); t.z=0; t.normalize(); print("ANG",math.degrees(f.angle(t)),"H",h,top,bot)
d=(Matrix.Rotation(math.radians(14),3,'Z')@f); mid=Vector((h.x,h.y,(top+bot)/2-(top-bot)*.03)); H=top-bot
c=bpy.data.cameras.new("pf"); co=bpy.data.objects.new("pf",c); s.collection.objects.link(co); c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.lens=75
dist=H*1.30*75/36; co.location=mid+d*dist+Vector((0,0,-H*.12)); co.rotation_euler=(mid-co.location).to_track_quat('-Z','Y').to_euler(); s.camera=co
side=Vector((-d.y,d.x,0))
def area(n,p,size,e,col):
    l=bpy.data.lights.new(n,'AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new(n,l); s.collection.objects.link(o); o.location=p; o.rotation_euler=(mid-p).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
K=H*H
area("key",mid+d*H*2.2+side*H*1.1+Vector((0,0,H*1.0)),H*1.6,55*K,(1,.93,.84))
area("rimL",mid-d*H*1.5+side*H*1.5+Vector((0,0,H*.9)),H*.7,110*K,(1,.62,.28))
area("rimR",mid-d*H*1.5-side*H*1.5+Vector((0,0,H*.7)),H*.7,90*K,(1,.55,.25))
r=s.render; r.film_transparent=True; r.use_compositing=False; r.use_sequencer=False; r.use_border=False
r.resolution_x=r.resolution_y=1600; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'
s.cycles.samples=128; s.cycles.use_denoising=True
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for q in p.devices: q.use=q.type=='OPTIX'
s.cycles.device='GPU'; r.filepath="D:/AI slop for claude/render_work/profile/leo_cut2.png"; bpy.ops.render.render(write_still=True)
