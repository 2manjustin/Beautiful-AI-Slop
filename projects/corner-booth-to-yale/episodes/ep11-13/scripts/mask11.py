import sys,os,json
arg,a,b,st=sys.argv[1:5]; os.chdir('/tmp/e11'); sys.path.insert(0,'.'); sys.argv=['shots.py']
import bpy,shots as SH,plan
from bpy_extras.object_utils import world_to_camera_view as W2C
from mathutils import Vector as V
s,n,off=arg.split(':'); S=SH.Shot(SH.KIND.get(s,'room')); S.len=int(n)/plan.FPS; S.off=float(off); S.b=plan.info(s)[2]; SH.ALL[s](S); sc=bpy.context.scene
def em(name,c):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree; N.nodes.clear(); e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); o=N.nodes.new('ShaderNodeOutputMaterial'); N.links.new(e.outputs[0],o.inputs[0]); return m
K,Wt=em('mk',(0,0,0)),em('mw',(1,1,1)); S.at(0); lid=bpy.data.objects['lap_lid']
C=[(-.775,-.024,.115),(.775,-.024,.115),(.775,-.024,1.025),(-.775,-.024,1.025)]
me=bpy.data.meshes.new('scrm'); me.from_pydata([(x,y-.004,z) for x,y,z in C],[],[(0,1,2,3)]); o=bpy.data.objects.new('scrm',me); sc.collection.objects.link(o); o.parent=lid; me.materials.append(Wt)
for q in bpy.data.objects:
    if q!=o and q.type in('MESH','CURVE','FONT','SURFACE'):
        if not q.data.materials: q.data.materials.append(K)
        for i in range(len(q.data.materials)): q.data.materials[i]=K
        for l in q.material_slots: l.material=K
    if q.type=='LIGHT': q.hide_render=True
sc.world.use_nodes=True; w=sc.world.node_tree.nodes.get('Background'); w and w.inputs[1].__setattr__('default_value',0)
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100; c=sc.cycles; c.samples=6; c.use_denoising=False; c.max_bounces=0; c.use_adaptive_sampling=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='BW'
D=f'/tmp/vo/mk_{s}'; os.makedirs(D,exist_ok=True); Q={}
for f in range(int(a),int(b)+1,int(st)):
    S.at((f-1)/plan.FPS); r.resolution_x,r.resolution_y=1080,1920; Q[f]=[((p:=W2C(sc,sc.camera,lid.matrix_world@V(q)))[0]*1080,(1-p[1])*1920) for q in C]; r.filepath=f'{D}/{f:04d}.png'; bpy.ops.render.render(write_still=True)
json.dump(Q,open(f'{D}/q_{a}.json','w'))
