s=open("cast_ep4.py",encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('(n * .85 + Vector((0, 0, .60))) * (1 - sm(t / .8))','Vector((0, 0, RISE)) * (1 - sm(t / .8))')
r('f.torso.rotation_euler.x = rad(lean + (4 - lean) * u); toy(u)','f.torso.rotation_euler.x = rad(lean + (4 - lean) * u + (6 - lean) * (1 - sm(t / .8))); toy(u)')
r('GRAB, GOUT = .40, .90','GRAB, GOUT, RISE = .40, .90, 1.35')
open("cast_ep4.py","w",encoding="utf-8").write(s)
s=open("stage2.py",encoding="utf-8").read()
r('("angry1", -1.35, -3.7, 14, "shouting"), ("angry2", 2.95, -2.4, -26, "shouting"), ("angry3", -2.55, -2.2, 24, "angry")','("angry1", -1.55, -3.7, 14, "shouting"), ("angry2", 3.15, -2.4, -26, "shouting"), ("angry3", -2.8, -2.45, 24, "angry")')
r('target=V(9.3, -2.6, 2.9), stretch=.9)','target=V(9.3, -2.6, 2.6), stretch=.72)')
r('    rg = "booth_four"; shoot(V(.3, -13.9, 5.6)','''    for o in bpy.data.objects:      # tables between the camera and the group: their cups and napkins would hang in the air once the table top is hidden
        if o.type == "MESH" and o.name.startswith(("laid_", "table_", "chair_")) and -13.9 < (o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)).y < -5: o.hide_render = True
    rg = "booth_four"; shoot(V(.3, -13.9, 5.6)''')
open("stage2.py","w",encoding="utf-8").write(s)
