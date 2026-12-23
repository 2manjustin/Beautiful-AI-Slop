import re; s=open("out/sw2.py",encoding="utf-8").read().split("for n,x,y,r in ((")[0]; exec(s)
bpy.ops.wm.open_mainfile(filepath="blend/clip9.blend"); dg=bpy.context.evaluated_depsgraph_get()
G=np.concatenate([A._co(o)[0] for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("GRANDPA_") and not o.hide_render])
for k in ("chair_4","table_table4","table_hero","hero_"): print("SW",k,round(A.Solid(F_((k,))).depth(G)[0],3))
