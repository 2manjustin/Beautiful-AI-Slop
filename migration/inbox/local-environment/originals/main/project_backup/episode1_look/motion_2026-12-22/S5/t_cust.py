"""do customer1..5 have the same meshes and faces as in S2?  python t_cust.py s2|s5|s5raw"""
import sys, os, hashlib, json
H=os.path.dirname(os.path.abspath(__file__)); w=sys.argv[1]
sys.path.insert(0, os.path.join(os.path.join(H,"..","S2") if w=="s2" else H,"skill","scripts"))
if w!="s2": sys.path.insert(0,H)
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
if w=="s5": import studio_build as B; K=B.kits().cast_kit
else: import cast_kit as K
import cast_faces as CF; out={}
for i in range(1,6):
    n=f"customer{i}"; f=K.make(n,name="C%d"%i); bpy.context.view_layer.update(); L=[]
    for o in [f.root,*f.root.children_recursive]:
        if o.type=="MESH":
            v=np.empty(3*len(o.data.vertices)); o.data.vertices.foreach_get("co",v); L.append((o.name,len(v)//3,hashlib.md5((np.round(v,3)+0.).tobytes()).hexdigest()[:8]))
    im=(sys.modules["facepaint"].paint(f.cid,"flat",mix=(("flat",1.),)) if w=="s5" else CF.paint(f.cid,"flat")).convert("RGBA"); im.save(f"{H}/t_cust_{w}_{i}.png"); a=np.asarray(im); out[n]=dict(mesh=sorted(L),face=[float(a.astype(float).mean()),hashlib.md5(a.tobytes()).hexdigest()[:8]])
json.dump(out,open(os.path.join(H,f"t_cust_{w}.json"),"w")); print("ok",w)
