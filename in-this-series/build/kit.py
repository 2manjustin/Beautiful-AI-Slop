import bpy, math, random
from PIL import Image, ImageDraw
from mathutils import Vector
R=math.radians
FONT='/root/.fonts/LilitaOne-Regular.ttf'
def hexc(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
_m={}
def mat(c,rough=.55,emit=0,alpha=1):
    k=(c,rough,emit,alpha)
    if k in _m: return _m[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; col=hexc(c)
    b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=col; b.inputs['Emission Strength'].default_value=emit
    if alpha<1: b.inputs['Alpha'].default_value=alpha
    _m[k]=m; return m
def reset():
    _m.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='cycles')
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=40; s.cycles.use_denoising=True
    s.cycles.max_bounces=5; s.cycles.diffuse_bounces=3; s.cycles.device='CPU'
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def world(c,st):
    b=bpy.context.scene.world.node_tree.nodes['Background']
    b.inputs[0].default_value=hexc(c); b.inputs[1].default_value=st
def sun(rot=(50,0,-35),e=3,ang=8,c='#fff1dc'):
    l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.angle=R(ang); l.color=hexc(c)[:3]
    o=bpy.data.objects.new('sun',l); o.rotation_euler=[R(a) for a in rot]; bpy.context.collection.objects.link(o)
def area(loc,tgt,e,size=3,c='#ffffff'):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=hexc(c)[:3]
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.collection.objects.link(o)
def empty(loc=(0,0,0),parent=None,rot=(0,0,0)):
    o=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(o)
    o.parent=parent; o.location=loc; o.rotation_euler=[R(a) for a in rot]; return o
def fin(o,c,loc,rot,parent,smooth=True,**k):
    o.data.materials.append(c if not isinstance(c,str) else mat(c,**k)); o.location=loc; o.rotation_euler=[R(a) for a in rot]
    o.parent=parent
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    return o
import bmesh
def _obj(bm):
    me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o); return o
def box(size,loc,c,parent=None,rot=(0,0,0),bev=.06,**k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts); o=_obj(bm)
    fin(o,c,loc,rot,parent,**k)
    b=min(bev,min(size)*.45)
    if b>.002:
        m=o.modifiers.new('b','BEVEL'); m.width=b; m.segments=4 if b>.04 else 2; m.harden_normals=True
    else:
        for p in o.data.polygons: p.use_smooth=False
    return o
def cyl(r,h,loc,c,parent=None,rot=(0,0,0),r2=None,bev=.03,seg=32,**k):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h); o=_obj(bm)
    fin(o,c,loc,rot,parent,**k); m=o.modifiers.new('b','BEVEL'); m.width=min(bev,h*.4,max(r,.02)*.4); m.segments=3; m.limit_method='ANGLE'; m.harden_normals=True
    return o
def sph(r,loc,c,parent=None,scale=(1,1,1),rot=(0,0,0),**k):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=r); bmesh.ops.scale(bm,vec=scale,verts=bm.verts)
    return fin(_obj(bm),c,loc,rot,parent,**k)
def torus(r,t,loc,c,parent=None,rot=(0,0,0),scale=(1,1,1),**k):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=40,minor_segments=12); o=bpy.context.object
    o.scale=scale; return fin(o,c,loc,rot,parent,**k)
def text(s,loc,size,c,parent=None,rot=(90,0,0),ext=.03,emit=0):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_line=.85
    cu.font=bpy.data.fonts.load(FONT,check_existing=True); cu.materials.append(mat(c,.5,emit))
    o=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=[R(a) for a in rot]; o.parent=parent; return o
def cam(loc,tgt,res,lens=50,ortho=None,out=None,transparent=False,samples=None):
    s=bpy.context.scene; cd=bpy.data.cameras.new('c'); cd.lens=lens; cd.sensor_fit='VERTICAL' if res[1]>res[0] else 'HORIZONTAL'
    cd.sensor_height=36; cd.sensor_width=36
    if ortho: cd.type='ORTHO'; cd.ortho_scale=ortho; cd.sensor_fit='AUTO'
    o=bpy.data.objects.new('c',cd); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.collection.objects.link(o); s.camera=o; s.render.resolution_x,s.render.resolution_y=res; s.render.film_transparent=transparent
    if samples: s.cycles.samples=samples
    s.render.filepath=out; bpy.ops.render.render(write_still=True); print('DONE',out,flush=True)
# ---------- faces
def face_png(expr,brow='#1b1420',bandaid=False,lash=False,cheek=None):
    fn=f'/tmp/work/tex/{expr}_{brow[1:]}_{bandaid}_{lash}_{(cheek or "n")[-6:]}.png'
    S=1024; im=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(im); K='#17121c'
    def eye(cx,cy,w,h,look=(0,0)):
        d.ellipse((cx-w,cy-h,cx+w,cy+h),fill=K); q=w*.42; d.ellipse((cx-w*.1+look[0]-q,cy-h*.55-q+look[1],cx-w*.1+look[0]+q,cy-h*.55+q+look[1]),fill='white')
    def line(p,w=30,c=K):
        d.line(p,fill=c,width=w,joint='curve')
        for x,y in (p[0],p[-1]): d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c)
    def arc(cx,cy,rx,ry,a,b,w=30,c=K): line([(cx+rx*math.cos(R(t)),cy+ry*math.sin(R(t))) for t in range(a,b+1,5)],w,c)
    L,Rr=335,689; Y=470
    def brows(dl,inn=0,w=40,rise=0):
        line([(L-80,Y-165-rise-dl),(L+80,Y-165-rise+dl)],w,brow); line([(Rr-80,Y-165-rise+dl+inn),(Rr+80,Y-165-rise-dl+inn)],w,brow)
    if cheek: 
        for x in (L-105,Rr+105): d.ellipse((x-62,Y+110,x+62,Y+190),fill=cheek)
    if expr=='neutral': eye(L,Y,50,80);eye(Rr,Y,50,80);brows(0);line([(450,720),(574,720)])
    if expr=='happy': arc(L,Y+30,75,75,190,350,36);arc(Rr,Y+30,75,75,190,350,36);brows(-8,rise=20);d.chord((390,560,634,830),0,180,fill=K);d.chord((440,740,584,830),0,180,fill='#ef5a6f');d.rectangle((420,695,604,722),fill='white')
    if expr=='angry': eye(L,Y+10,50,66);eye(Rr,Y+10,50,66);brows(50,rise=-50);d.rounded_rectangle((400,680,624,800),40,fill=K);d.rounded_rectangle((420,695,604,735),14,fill='white')
    if expr=='shock':
        for x in (L,Rr): d.ellipse((x-95,Y-115,x+95,Y+115),fill='white',outline=K,width=20); d.ellipse((x-30,Y-34,x+30,Y+34),fill=K)
        brows(-14,rise=45); d.ellipse((440,660,584,860),fill=K); d.ellipse((475,775,549,850),fill='#ef5a6f')
    if expr=='cry':
        for x in (L,Rr): eye(x,Y,58,84); d.rounded_rectangle((x-34,Y+60,x+34,930),30,fill='#6cc7ff')
        brows(-40); arc(512,810,90,70,200,340,32)
    if expr=='smug':
        for x in (L,Rr): d.chord((x-62,Y-70,x+62,Y+75),0,180,fill=K); line([(x-75,Y),(x+75,Y)],26); d.ellipse((x+6,Y+12,x+32,Y+38),fill='white')
        line([(L-80,Y-120),(L+80,Y-105)],40,brow); line([(Rr-80,Y-190),(Rr+80,Y-205)],40,brow); arc(545,660,115,75,25,150,30)
    if expr=='tired':
        for x in (L,Rr): d.chord((x-60,Y-70,x+60,Y+72),0,180,fill=K); line([(x-75,Y),(x+75,Y)],24); arc(x,Y+70,62,34,20,160,16,'#9a6f8f')
        brows(-18); line([(440,735),(490,718),(535,738),(590,720)],26)
    if expr=='talk': eye(L,Y,50,80);eye(Rr,Y,50,80);brows(14,rise=10);d.ellipse((415,640,609,810),fill=K);d.chord((455,730,569,808),0,180,fill='#ef5a6f')
    if lash:
        for x,s in ((L,-1),(Rr,1)):
            line([(x+s*48,Y-45),(x+s*92,Y-78)],16); line([(x+s*52,Y-15),(x+s*102,Y-32)],16)
    if bandaid:
        t=Image.new('RGBA',(230,100),(0,0,0,0)); q=ImageDraw.Draw(t); q.rounded_rectangle((4,20,226,84),32,fill='#7fe3d4',outline='#3aa99a',width=6); q.rectangle((82,24,148,80),fill='#c9fff5'); t=t.rotate(24,expand=True,resample=Image.BICUBIC); im.alpha_composite(t,(700,600))
    im.resize((768,768),Image.LANCZOS).save(fn); return fn
def decal(fn,w,h,loc,parent,rot=(90,0,0)):
    m=bpy.data.materials.new('d'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(fn,check_existing=True)
    n.links.new(t.outputs['Color'],b.inputs['Base Color']); n.links.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.5
    me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): u.data[i].uv=c
    o=bpy.data.objects.new('p',me); me.materials.append(m); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=[R(a) for a in rot]; o.parent=parent; o.visible_shadow=False; return o
