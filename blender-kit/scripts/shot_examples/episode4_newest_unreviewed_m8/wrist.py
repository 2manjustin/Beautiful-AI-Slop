"""wrist.py SRC OUT "frame:value,..." [FREF] : Leo's wrist ends tucked into his sleeve openings, one shape key per visible hand, computed at FREF. Hand pose, contact with the table, camera, light, all other frames untouched. SRC is only read."""
import bpy, sys, os, json, time, hashlib, shutil, numpy as np
sys.path.append("D:/AI slop for claude/render_work/swarm/look4/E2_v3/b7c"); import tuck as TK
a, o = (os.path.abspath(p).replace("\\", "/") for p in sys.argv[1:3]); KV = [tuple(map(float, x.split(":"))) for x in sys.argv[3].split(",")]; FR = int(sys.argv[4]); assert "/m8/" in o and not os.path.exists(o)
b = json.load(open(a + "/built.json")); c = b["code"]; bpy.ops.wm.open_mainfile(filepath=f"{a}/pack/{c}.blend"); bpy.context.preferences.filepaths.save_version = 0; sc = bpy.context.scene; B = bpy.data.objects
IN, BAND = float(os.environ.get("IN", .02)), float(os.environ.get("BAND", .13))
for q in "LR":
    sc.frame_set(FR); h = next(x for x in B["TEEN_hand" + q].children_recursive if x.type == "MESH" and not x.hide_render)
    if h.data.users > 1: h.data = h.data.copy()
    me = h.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); m = np.array(B["TEEN_elbow" + q].matrix_world.inverted() @ h.matrix_world); p = v @ m[:3, :3].T + m[:3, 3]
    k_ = np.array([TK.HX, TK.HY]) - IN - TK.R; core = np.clip(p[:, :2], -k_, k_); r = p[:, :2] - core; n = np.hypot(r[:, 0], r[:, 1]); t = core + r * np.minimum(1, TK.R / np.maximum(n, 1e-9))[:, None]; w = TK.sm((p[:, 2] - TK.Z0 + BAND) / BAND)
    new = p.copy(); new[:, :2] += (t - p[:, :2]) * w[:, None]; i = np.linalg.inv(m); co = new @ i[:3, :3].T + i[:3, 3]; h.shape_key_add(name="Basis", from_mix=False); k = h.shape_key_add(name="wrist", from_mix=False); k.data.foreach_set("co", co.ravel())
    for f, x in KV: k.value = x; k.keyframe_insert("value", frame=f)
    for c_ in [c_ for l in h.data.shape_keys.animation_data.action.layers for s in l.strips for g in s.channelbags for c_ in g.fcurves]: [setattr(z, "interpolation", "LINEAR") for z in c_.keyframe_points]
    print("WRIST", q, h.name, "largest move", round(float(np.abs(co - v).max()), 3))
sc.frame_set(1); os.makedirs(o + "/pack"); n = hashlib.md5(f"{o}{time.time()}".encode()).hexdigest()[:10]; s = f"{a}/pack/{c}_seq"; os.path.isdir(s) and shutil.copytree(s, f"{o}/pack/{c}_seq"); bpy.ops.wm.save_as_mainfile(filepath=f"{o}/pack/{n}.blend", relative_remap=False, compress=True); b.update(code=n, wrist=dict(source=a, source_code=c, keys=KV)); json.dump(b, open(o + "/built.json", "w"), indent=1); print("WRIST saved", n)
