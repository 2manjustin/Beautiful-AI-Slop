"""tip.py BLEND : height of the pencil tip over the page, frame by frame"""
import bpy, sys, numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc=bpy.context.scene; pen=bpy.data.objects['pen0']; own=set(o.name for o in [pen,*pen.children_recursive]); H=[]; O=[]
nb=[o for o in bpy.data.objects if o.name.startswith('notebook') and o.type=='EMPTY' and o.parent is None][0]; kids=set(o.name for o in nb.children_recursive)
for f in range(1,sc.frame_end+1):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); V=[o.evaluated_get(dg).matrix_world@v.co for o in [pen,*pen.children_recursive] if o.type=='MESH' for v in o.evaluated_get(dg).data.vertices]; t=min(V,key=lambda v:v.z); p=Vector((t.x,t.y,t.z+1)); z=None
    q=Vector((t.x,t.y,t.z+.05))
    for _ in range(12):
        h,l,n,i,o,m=sc.ray_cast(dg,q,(0,0,-1))
        if not h: break
        if o.name in own: q=l-Vector((0,0,.0005)); continue
        z=(t.z-l.z,o.name); break
    H.append(z[0] if z else 9); O.append(z[1] if z else None)
H=np.array(H); print('TIP over page: median %.4f min %.4f max %.4f'%(np.median(H),H.min(),H.max()),'surfaces',sorted(set(map(str,O))),'lifted (>.02) frames',[i+1 for i in np.where(H>.02)[0]])
