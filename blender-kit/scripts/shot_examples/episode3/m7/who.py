"""who.py DIR frame x,y x,y ... : which visible object is at these picture points (1080x1920). Reads only"""
import bpy, sys, json
d = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{json.load(open(d + '/built.json'))['code']}.blend"); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
[setattr(o, "hide_viewport", o.hide_render) for o in sc.objects]; sc.frame_set(int(sys.argv[2])); [setattr(o, "hide_viewport", o.hide_render) for o in sc.objects]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = sc.camera; M = c.matrix_world; q = [M @ v for v in c.data.view_frame(scene=sc)]
for a in sys.argv[3:]:
    x, y = map(float, a.split(",")); u, w = x / 1080, y / 1920; p = (q[3] * (1 - u) + q[0] * u) * (1 - w) + (q[2] * (1 - u) + q[1] * u) * w; h = sc.ray_cast(dg, M.translation, (p - M.translation).normalized()); print("WHO", a, h[0] and (h[4].name, h[4].parent and h[4].parent.name, [m.name for m in h[4].data.materials if m][:3], [round(v, 2) for v in h[1]]))
