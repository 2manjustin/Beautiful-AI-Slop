import bpy,json
from mathutils import Vector
for c in ("1","4","6"):
    code=json.load(open(f"scenes/{c}/built.json"))["code"]; bpy.ops.wm.open_mainfile(filepath=f"scenes/{c}/{code}.blend"); sc=bpy.context.scene; sc.frame_set(sc.frame_end//2)
    def bb(o): b=[o.matrix_world@Vector(q) for q in o.bound_box]; return [round(f(v[i] for v in b),2) for f in(min,max) for i in range(3)]
    for n in ("table_hero_top","essay_laptop0_shell","essay_laptop0_base","essay_laptop0_screen","lan0","lan0_paper","lan0_wire","laid","laid_cup0","laid_cup0_t","k2_deck","k2_band","k2_hood","foam0_f","plate_stack0","plate_stack1","TEEN_headm","MOM_headm","pennant_felt","k2_shelf","k2_shelf.001"):
        o=sc.objects.get(n)
        if o: print(c,n,o.type,[round(x,2) for x in o.matrix_world.translation],[round(x,2) for x in o.rotation_euler],bb(o) if o.type=="MESH" else [q.name for q in o.children][:8], o.hide_render, bool(o.animation_data))
    if c=="1":
        o=sc.objects["essay_laptop0_shell"]; print("shell local",[tuple(round(x,2) for x in v) for v in o.bound_box], "parent",o.parent.name,[ (round(p.area,2),tuple(round(x,2) for x in p.normal),tuple(round(x,2) for x in p.center)) for p in sorted(o.data.polygons,key=lambda p:-p.area)[:3]])
