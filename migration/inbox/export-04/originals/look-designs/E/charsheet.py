"""python charsheet.py out.png [yaw1,yaw2..] [IDs] : figures close up on a neutral backdrop"""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "skill", "scripts"))
import bpy, brick_engine as E, figure_sculpt as FS, figure_e as FE
out = sys.argv[1]; yaws = [float(v) for v in sys.argv[2].split(",")]; ids = sys.argv[3].split(","); full = len(sys.argv) > 4
cam, tgt = E.reset_scene((240 * len(ids) if full else int(os.environ.get('PW', 330)) * len(ids), (int(os.environ.get('PX', 420))) * len(yaws)), engine="CYCLES", samples=20); FS.reset(); sc = bpy.context.scene
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.62, .5, .38, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .55
sc.view_settings.view_transform = "Standard"; h = 5.6 if full else 4.4; W = 3.2 if full else 3.45
for j, y in enumerate(yaws):
    for i, c in enumerate(ids):
        f = FE.Figure(f"{c}_{j}", cid=c); f.root.location = (i * W, 0, -j * h - (0 if full else f.head_z)); f.root.rotation_euler = (0, 0, math.radians(y))
        if j == 1:
            for sd in 'LR': f.arms[sd].rotation_euler = (-.5, 0, 0); f.elbows[sd].rotation_euler = (-1.3, 0, 0)
        if not full:
            keep = set(f.torso.children_recursive)
            for o in f.hips.children_recursive:
                if o not in keep: o.hide_render = True
cam.data.type = "ORTHO"; cam.data.dof.use_dof = False; cam.data.ortho_scale = max(W * len(ids), h * len(yaws)); cx = (len(ids) - 1) * W / 2; cz = -(len(yaws) - 1) * h / 2 + (2.6 if full else -.5)
cam.location = (cx, -40, cz + 5); tgt.location = (cx, 0, cz)
def area(loc, e, size, col):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new("a", l); o.location = loc; bpy.context.scene.collection.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
area((cx - 12, -16, cz + 14), 6500, 7, (1, .9, .78)); area((cx + 14, 6, cz + 8), 2500, 5, (1, .8, .6))
sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
