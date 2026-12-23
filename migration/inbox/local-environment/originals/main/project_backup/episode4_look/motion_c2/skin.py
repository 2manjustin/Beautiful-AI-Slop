"""skin.py [frames] : camera rays on the packed scene -> work/skin.json: skin pixels per person, apart for rays that pass a red ring"""
import bpy, sys, os, json; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); B = json.load(open(H + "/work/built.json")); bpy.ops.wm.open_mainfile(filepath=f"{H}/work/pack/{B['code']}.blend"); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; R = {}
for f in eval(sys.argv[1]):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera.evaluated_get(dg); tr, br, bl, tl = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]; o0 = cam.matrix_world.translation.copy(); J = {}
    for y in range(4, 1920, 8):
        for x in range(4, 1080, 8):
            d = (tl + (tr - tl) * (x / 1080) + (bl - tl) * (y / 1920) - o0).normalized(); s0 = o0; ring = False
            for _ in range(20):
                ok, loc, nn, ix, ob, mw = sc.ray_cast(dg, s0, d)
                if not ok or not (ob.hide_render or not ob.visible_camera or ob.name.startswith("wave")): break
                ring |= ob.name.startswith("wave") and not ob.hide_render; s0 = loc + d * .002
            if ok:
                m = [s.material.name for s in ob.material_slots if s.material]; n = ob.name; par = ob.parent.name if ob.parent else ""
                k = "face" if any(v in n for v in ("_headm", "_shown", "_face", "_fc")) else "hand" if "_hand" in par or "thumb" in n else None
                if k: J.setdefault(n.split("_")[0].upper() + " " + k + (" ring" if ring else ""), []).append((x, y))
    R[f] = J; print("SKIN", f, {k: len(v) for k, v in J.items()})
json.dump(R, open(H + "/work/skin.json", "w"))
