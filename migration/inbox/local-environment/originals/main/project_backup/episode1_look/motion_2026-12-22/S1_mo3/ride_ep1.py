"""ride_ep1.py IN.blend OUT.blend CLIP : S3's camera move (ep1_moves.json) on a scene that already acts, + OUT.track.json for finish_kit"""
import bpy, sys, os, json, time, cam_kit as K
i, o, c = sys.argv[1:4]; t = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(i)); sc = bpy.context.scene; ob = bpy.data.objects; m = json.load(open("ep1_moves.json"))[c]; n = m["frames"]
f = [K.from_scene(q) for q in (m["figs"] or [q.name[:-5] for q in ob if q.name.endswith("_root")])]; x = K.ride((1, n), m["move"], m["amount"], m["anchor"], f, [ob[w] for w in m["whole"] if w in ob], name="ride_" + c)
print("MOVE", c, m["move"], "asked", m["amount"], "got", x["amount"], "path", x["path"], "fails", x["fails"], [w for w in m["whole"] if w not in ob], f"{time.time()-t:.0f}s", flush=True)
K.ride_track(x, os.path.abspath(o)[:-6] + ".track.json"); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(o), copy=True, compress=True); print("SAVED", o, "drivers", sum(len(d.animation_data.drivers) for d in [*ob, *bpy.data.materials] if d.animation_data))
