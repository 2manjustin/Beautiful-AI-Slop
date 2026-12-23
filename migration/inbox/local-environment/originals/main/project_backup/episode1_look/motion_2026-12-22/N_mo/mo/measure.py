"""measure.py IN.blend : on-screen motion (1920x1080 px) of heads, hands, pot from the saved file with plain frame_set; finds jumps"""
import bpy, sys, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); sc=bpy.context.scene; cam=sc.camera; O=bpy.data.objects; R={}; rel={"L":[],"R":[]}; cm=[]; shapes=[]
pts={"GP head":("GRANDPA_head",(0,-.4,.5)),"GP hand R":("GRANDPA_handR",(0,0,-.5)),"GP hand L":("GRANDPA_handL",(0,0,-.5)),"GP elbow R":("GRANDPA_elbowR",(0,0,0)),"Leo head":("TEEN_head",(0,-.4,.5)),"Leo hand R":("TEEN_handR",(0,0,-.5)),"Leo hand L":("TEEN_handL",(0,0,-.5)),"pot":("pot",(0,0,0))}
for f in range(1,121):
    sc.frame_set(f); cm.append(np.r_[np.array(cam.matrix_world).ravel(),cam.data.lens,cam.data.shift_y])
    for k,(o,p) in pts.items(): v=W(sc,cam,O[o].matrix_world@Vector(p)); R.setdefault(k,[]).append((v.x*1920,1080-v.y*1080))
    for s in "LR": rel[s].append(np.array((O["pot"].matrix_world.inverted()@O["TEEN_hand"+s].matrix_world).to_translation()))
    shapes.append([o.name for o in O["GRANDPA_handR"].children if not o.hide_render])
print("camera change over the clip",np.ptp(np.array(cm),axis=0).max())
for k,v in R.items():
    v=np.array(v); d=np.diff(v,axis=0); s=np.linalg.norm(d,axis=1); a=np.linalg.norm(np.diff(d,axis=0),axis=1); i=s.argmax(); print(f"{k:10s} px/frame: median {np.median(s):.2f} max {s.max():.1f} (f{i+1}->{i+2}); speed change max {a.max():.1f} (f{a.argmax()+2}); outside f50-66 max step {np.delete(s,range(49,66)).max():.2f}, max change {np.delete(a,range(48,66)).max():.2f}")
v=np.array(R["GP hand R"]); print("raise, px per frame f50-68:",np.round(np.linalg.norm(np.diff(v[49:68],axis=0),axis=1),0).astype(int).tolist())
for s in "LR": q=np.array(rel[s]); print("Leo hand",s,"slip on the pot (scene units, range)",np.ptp(q,axis=0).max().round(5))
print("one hand shape per frame:",all(len(x)==1 for x in shapes)); print("shape changes",[(i+1,x[0]) for i,x in enumerate(shapes) if i and x!=shapes[i-1]])
print("handlers/drivers:",[l for l in (bpy.app.handlers.frame_change_pre,) if l],sum(len(i.animation_data.drivers) for c in (O,bpy.data.shape_keys,bpy.data.materials,bpy.data.node_groups) for i in c if i.animation_data)); print("texts",len(bpy.data.texts),"sequences",[(i.filepath) for i in bpy.data.images if i.source=="SEQUENCE"],"unpacked",[i.name for i in bpy.data.images if i.source=="FILE" and not i.packed_file and i.users])
