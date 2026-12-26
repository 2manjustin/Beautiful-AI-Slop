"""check_shot.py WORK SHOT FRAME.. : rebuilds an exported shot from scene.json + blob.bin alone (no Roblox) and renders small pictures -> WORK/check/SHOT_F.png"""
import bpy,sys,json,os,math,numpy as np
from mathutils import Matrix
W=os.path.abspath(sys.argv[1]);s=sys.argv[2];J=json.load(open(f'{W}/shots/{s}/scene.json'));B=np.memmap(f'{W}/shots/{s}/blob.bin',np.uint8,'r');A=lambda r,t:np.frombuffer(B[r[0]:r[0]+r[1]].tobytes(),t)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;im={}
def img(k):
    if k not in im: i=J['images'][k];a=A(i['data'],np.uint8).reshape(i['hh'],i['w'],4)[::-1]/255.;b=bpy.data.images.new(f'i{k}',i['w'],i['hh'],alpha=True);b.pixels.foreach_set(a.astype(np.float32).ravel());b.pack();im[k]=b
    return im[k]
P=[]
for d in J['parts']:
    v=A(d['v'],'<f4').reshape(-1,3);t=A(d['t'],'<u2').reshape(-1,3).astype(int);uv=A(d['uv'],'<f4').reshape(-1,2);me=bpy.data.meshes.new(d['name']);me.from_pydata(v.tolist(),[],t.tolist());l=me.uv_layers.new();u=uv[t.ravel()].copy();u[:,1]=1-u[:,1];l.data.foreach_set('uv',u.astype(np.float32).ravel());[setattr(p,'use_smooth',True) for p in me.polygons]
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];x=nt.nodes.new('ShaderNodeTexImage');nt.links.new(x.outputs[0],p.inputs['Base Color']);d.get('blend') and nt.links.new(x.outputs[1],p.inputs['Alpha']);p.inputs['Roughness'].default_value=.6
    if d.get('emit'): nt.links.new(x.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=min(d['emit'],1.)
    if 'alpha' in d: p.inputs['Alpha'].default_value=d['alpha']
    o=bpy.data.objects.new(d['name'],me);me.materials.append(m);S.collection.objects.link(o);P.append((d,o,x,v))
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.sensor_fit='VERTICAL';C=A(J['cam'],'<f4').reshape(-1,12)
M=lambda q:Matrix(((q[3],q[4],q[5],q[0]),(q[6],q[7],q[8],q[1]),(q[9],q[10],q[11],q[2]),(0,0,0,1)))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.25;L=bpy.data.lights.new('l','POINT');L.energy=900;L.shadow_soft_size=1.5;lo=bpy.data.objects.new('l',L);S.collection.objects.link(lo)
S.render.engine='CYCLES';S.cycles.samples=8;S.cycles.use_denoising=True;S.cycles.max_bounces=2;S.cycles.transparent_max_bounces=8;S.render.resolution_x,S.render.resolution_y=324,576;S.view_settings.view_transform='Standard';os.makedirs(W+'/check',exist_ok=True)
for f in sys.argv[3:]:
    f=min(int(f)*J.get('sub',1),J['frames']-1)
    for d,o,x,v in P:
        k=d['imgseq'][f] if 'imgseq' in d else J['pal'][0] if d.get('pal') else d['img'];x.image=img(k);T=Matrix.Translation(d['center']);o.matrix_world=(M(A(d['cf'],'<f4').reshape(-1,12)[f]) if 'cf' in d else M(d['cf0']) if 'cf0' in d else Matrix())@T;o.hide_render=bool(d.get('hidden') and d['hidden'][f])
        if 'df' in d: g=next(q for q in d['df'][f::-1] if q);o.data.vertices.foreach_set('co',A(g[0],'<f4'));o.data.update()
    co.matrix_world=M(C[f]);c.angle=math.radians(J['vfov'][f]);lo.location=co.matrix_world.translation+co.matrix_world.to_3x3().col[1]*2;S.render.filepath=f'{W}/check/{s}_{int(f)//J.get("sub",1):03d}.png';bpy.ops.render.render(write_still=True)
