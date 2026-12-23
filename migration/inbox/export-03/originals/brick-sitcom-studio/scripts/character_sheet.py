"""character_sheet.py — studio lineup render (beige cyclorama) of up to 4 cast members.
Usage: PY character_sheet.py NAME1,NAME2,NAME3,NAME4 SAMPLES OUT.png"""
import sys, time, math

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, brick_engine as E, figure_hq as FH, cast as C
names = sys.argv[-3].split(","); samples=int(sys.argv[-2]); outp=sys.argv[-1]
res = tuple(int(v) for v in os.environ.get("BRICK_SHEET_RES", "1600x900").split("x"))
cam, tgt = E.reset_scene(res=res, engine="CYCLES", samples=samples)
sc=bpy.context.scene
w=sc.world.node_tree.nodes["Background"]; w.inputs[0].default_value=(0.55,0.47,0.38,1); w.inputs[1].default_value=0.6
# cyclorama
bk = E.mat("cyc", E.hexc("#D9C7AE"), rough=0.9, coat=0)
import bmesh
me=bpy.data.meshes.new("cyc"); bm=bmesh.new()
pts=[(0,-20,0),(0,6,0)]+[(0,6+3*math.sin(a),3-3*math.cos(a)) for a in [i*math.pi/2/8 for i in range(1,9)]]+[(0,9,20)]
vs=[]
for x in (-40,40):
    for p in pts: vs.append(bm.verts.new((x,p[1],p[2])))
n=len(pts)
for i in range(n-1): bm.faces.new((vs[i],vs[i+1],vs[n+i+1],vs[n+i]))
bm.to_mesh(me); o=bpy.data.objects.new("cyc",me); o.data.materials.append(bk); E._link(o)
for p in o.data.polygons: p.use_smooth=True
def area(name, loc, rot, size, energy, color=(1,0.95,0.9)):
    ld=bpy.data.lights.new(name,"AREA"); ld.size=size; ld.energy=energy; ld.color=color
    lo=bpy.data.objects.new(name,ld); lo.location=loc; lo.rotation_euler=rot; E._link(lo)
area("key",(-8,-12,12),(math.radians(50),0,math.radians(-33)),8,3000,(1,0.93,0.85))
area("fill",(10,-10,6),(math.radians(70),0,math.radians(45)),10,1100,(0.9,0.93,1))
area("rim",(0,8,10),(math.radians(-50),0,0),8,1800,(1,0.95,0.9))
k=len(names); gap=3.0
for i,nm in enumerate(names):
    f=FH.Figure(nm, C.look(nm)); f.root.location=((i-(k-1)/2)*gap,0,0)
    sh = C.look(nm).get("sheet", {})  # per-character sheet expression, e.g. Mr. Wu's frown
    show={id(ob) for ob in f.mouths.get(sh.get("mouth","smile"),[])}
    for kk,objs in f.mouths.items():
        for ob in objs: ob.hide_render=id(ob) not in show
    for kk,objs in f.brows.items():
        for ob in objs: ob.hide_render=(kk!=sh.get("brows","neutral"))
    for kk,objs in f.extra_toggle.items():
        for ob in objs: ob.hide_render=(kk not in sh.get("extra",[]))
    if nm=="CHEF": f.arms["R"].rotation_euler=(0,math.radians(-140),0)
width=(k-1)*gap+2.5
cam.location=(0,-max(10,width*1.75),2.6); tgt.location=(0,0,2.35); cam.data.lens=50; cam.data.dof.aperture_fstop=8
sc.render.filepath=outp; t=time.time(); bpy.ops.render.render(write_still=True); print("T",time.time()-t)
