"""hop11.py mask|plate : i1 of Midnight Rush: where Leo stands in the pictures 1 to 13, and the same picture without him"""
import sys,os; M=sys.argv[1]; os.chdir('/tmp/e11'); sys.path.insert(0,'.'); sys.argv=['shots.py']
import bpy,shots as SH,plan
s,n,off='i1',73,.4; S=SH.Shot(SH.KIND.get(s,'room')); S.len=n/plan.FPS; S.off=off; S.b=dict(plan.info(s)[2]); S.b['green']=.38; SH.ALL[s](S); sc=bpy.context.scene; S.at(0)
leo=next(f for f,_ in S.P.values() if f.cid in("TEEN","leo")); own={leo.root,*leo.root.children_recursive}; r=sc.render; c=sc.cycles; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100; r.image_settings.file_format='PNG'; D='/tmp/vo/hop'; os.makedirs(D,exist_ok=True); c.device='CPU'
if M=='mask':
    def em(name,v):
        m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree; N.nodes.clear(); e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(v,v,v,1); o=N.nodes.new('ShaderNodeOutputMaterial'); N.links.new(e.outputs[0],o.inputs[0]); return m
    K,W=em('mk',0),em('mw',1)
    def paint():
        for q in bpy.data.objects:
            if q.type in('MESH','CURVE','FONT','SURFACE'):
                if not q.data.materials: q.data.materials.append(K)
                for l in q.material_slots: l.link='OBJECT'; l.material=W if q in own else K
            if q.type=='LIGHT': q.hide_render=True
    paint(); sc.world.node_tree.nodes['Background'].inputs[1].default_value=0; c.samples=6; c.use_denoising=False; c.max_bounces=0; c.use_adaptive_sampling=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; r.image_settings.color_mode='BW'
    for f in range(1,14): S.at((f-1)/30); paint(); r.filepath=f'{D}/m{f:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    for o in own: o.hide_render=True
    S.hooks.append(lambda t:[setattr(o,'hide_render',True) for o in own]); c.samples=20; c.use_denoising=True; c.max_bounces=3; S.at(6/30); [setattr(o,'hide_render',True) for o in own]; r.filepath=f'{D}/plate.png'; bpy.ops.render.render(write_still=True)
