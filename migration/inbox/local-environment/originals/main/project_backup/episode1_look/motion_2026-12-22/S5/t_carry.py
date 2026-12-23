import sys, traceback; sys.path.insert(0,'.'); sys.path.insert(0,'skill/scripts')
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import studio_build as B; K=B.kits(); f=K.cast_kit.make("TEEN",name="TEEN"); K.act_kit.place(f,dict(pos=(-5,-.55,0),rot=78)); p=K.props_kit.get("teapot",id="tp")
for k in ({},{"side":"R"}):
    try: K.act_kit.pose(f,"carry",prop=p,**k); print("ok",p.matrix_world.translation)
    except Exception: traceback.print_exc()
mv=K.move_kit; mv.begin()
try: print(mv.study(f,lambda:K.act_kit.pose(f,"carry",prop=p),props=[p])["rel"].keys())
except Exception: traceback.print_exc()
