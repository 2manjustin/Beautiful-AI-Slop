"""measure.py DIR FRAMES : Leo's hands against his cuffs (read only)"""
import bpy, sys, json, numpy as np
sys.path.append("D:/AI slop for claude/render_work/swarm/look4/E2_v3/b7c"); import tuck as TK
d = sys.argv[1]; bpy.ops.wm.open_mainfile(filepath=f"{d}/pack/{json.load(open(d + '/built.json'))['code']}.blend"); sc = bpy.context.scene; B = bpy.data.objects
print("NAMES", sorted(o.name for o in B if o.name.startswith("TEEN") and any(k in o.name for k in ("hand", "elbow", "slab", "cuff", "arm")))[:60])
for q in "LR":
    for o in B["TEEN_hand" + q].children_recursive: print("HAND", q, o.name, o.type, "hidden", o.hide_render, "verts", len(o.data.vertices) if o.type == "MESH" else 0, "keys", len(o.data.shape_keys.key_blocks) if o.type == "MESH" and o.data.shape_keys else 0, "mods", [m.type for m in o.modifiers])
for f in eval(sys.argv[2]):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); r = []
    for q in "LR":
        o = next(o for o in B["TEEN_hand" + q].children_recursive if o.type == "MESH" and not o.hide_render); ev = o.evaluated_get(dg); v = np.array([x.co for x in ev.data.vertices]); m = np.array(B["TEEN_elbow" + q].matrix_world.inverted() @ o.matrix_world); p = v @ m[:3, :3].T + m[:3, 3]; ax = m[:3, 2] / np.linalg.norm(m[:3, 2]); out = TK.outside(p); b = (out > .002) & (p[:, 2] > TK.Z0 + .002); wz = [(o.matrix_world @ x.co).z for x in ev.data.vertices]; r.append((q, o.name, "bend", round(float(np.degrees(np.arccos(np.clip(ax[2], -1, 1))))), "out", round(float(np.minimum(out, p[:, 2] - TK.Z0)[b].max()), 3) if b.any() else 0, "origin", [round(float(c), 3) for c in m[:3, 3]], "low", round(min(wz), 3)))
    print("M", f, *r)
print("TABLE", max((B["table_hero_top"].matrix_world @ x.co).z for x in B["table_hero_top"].data.vertices))
