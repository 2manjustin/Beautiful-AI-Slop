"""pierce.py BLEND f0 f1 step : how deep the pencil goes into Leo's sleeves, torso and head (world units, only visible meshes), tip height over the page"""
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b,f0,f1,st=sys.argv[1],*map(int,sys.argv[2:5]); bpy.ops.wm.open_mainfile(filepath=b); sc=bpy.context.scene
pen=bpy.data.objects['pen0']; pm=[o for o in [pen,*pen.children_recursive] if o.type=='MESH']
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('TEEN') and not o.hide_render and 'cup' not in o.name and 'mitt' not in o.name and 'hand' not in o.name.lower()]
worst={}
for f in range(f0,f1+1,st):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); pts=np.concatenate([np.array([o.evaluated_get(dg).matrix_world@v.co for v in o.evaluated_get(dg).data.vertices]) for o in pm]); hit={}
    for o in body:
        if o.hide_render: continue
        e=o.evaluated_get(dg); t=BVHTree.FromObject(e,dg); mi=e.matrix_world.inverted(); n=0
        for p in pts[::3]:
            q=mi@Vector(p); r=t.find_nearest(q,.35)
            if r[0] is not None and (q-r[0]).dot(r[1])<-.004: n=max(n,r[3])
        if n: hit[o.name]=round(n,3)
    if hit: print('f',f,hit,flush=True)
print('done', len(body), [o.name for o in body][:30])
