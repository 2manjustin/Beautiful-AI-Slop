"""Automated quality control on the animated scene (before rendering) - Blender side.
Identity is enforced structurally (frozen assets + fingerprints); motion/camera/scale problems are measured."""
import bpy, json, os, math, hashlib
from mathutils import Vector


def fingerprint(body, rig):
    h = hashlib.sha256()
    for v in body.data.vertices: h.update(("%.5f,%.5f,%.5f;" % tuple(v.co)).encode())
    for m in body.data.materials:
        h.update(m.name.split(".")[0].encode()); h.update(("%.4f,%.4f,%.4f" % tuple(m.diffuse_color[:3])).encode())
    for b in rig.data.bones: h.update(b.name.encode()); h.update(("%.5f,%.5f,%.5f" % tuple(b.head_local)).encode())
    return h.hexdigest()


def run(scene_obj, root):
    S = scene_obj; sc = S.sc; res = {"checks": [], "pass": True}
    def add(name, ok, detail, severity="error"):
        res["checks"].append(dict(check=name, ok=bool(ok), severity=severity, detail=detail))
        if not ok and severity == "error": res["pass"] = False
    canon = json.load(open(os.path.join(root, "canon", "characters.json")))
    # 1 identity + 2 scale
    for cid, a in S.actors.items():
        lock = json.load(open(os.path.join(root, "assets", "characters", cid, "lock.json")))
        body = next(o for o in a.rig.children if o.type == 'MESH')
        fp = fingerprint(body, a.rig)
        add(f"identity:{cid}", fp == lock["fingerprint"], f"fingerprint {fp[:12]} vs lock {lock['fingerprint'][:12]}")
        mods = [m.type for m in body.modifiers]
        add(f"no_deformers:{cid}", mods == ['ARMATURE'] and not body.data.shape_keys, f"modifiers={mods}")
        sc_ok = all(abs(v - 1) < 1e-6 for v in a.rig.scale) and all(abs(v - 1) < 1e-6 for v in body.scale)
        add(f"scale:{cid}", sc_ok, f"rig scale {tuple(round(v, 4) for v in a.rig.scale)} (characters may never be resized)")
        for pb in a.rig.pose.bones:
            if any(abs(v - 1) > 1e-6 for v in pb.scale): add(f"bone_scale:{cid}:{pb.name}", False, "bone scaled -> geometry would deform")
    # 3 feet: sliding + floor penetration (sampled every frame)
    contact_ok = S.spec.get("contact_ok", [])
    feet = {cid: {"L": [], "R": []} for cid in S.actors}
    cams = {}
    for fr in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(fr)
        for cid, a in S.actors.items():
            for s in "LR":
                t = a.rig.matrix_world @ a.rig.pose.bones[f"leg.{s}"].tail
                feet[cid][s].append((fr, t.copy(), bool(a.rig.get("_seated", 0)), a.rig.pose.bones["hips"].location[1]))
        if sc.camera: cams[fr] = (sc.camera.matrix_world.translation.copy(), sc.camera.matrix_world.to_quaternion())
        # 5 interpenetration between characters (capsule test on the root xy)
        ids = list(S.actors)
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                A, B = S.actors[ids[i]].rig, S.actors[ids[j]].rig
                d = (A.matrix_world.translation.xy - B.matrix_world.translation.xy).length
                lim = (A["dim_torso_w"] + B["dim_torso_w"]) / 2 * 0.85
                allowed = any(c[0] <= (fr - 1) / sc.render.fps <= c[1] and set(c[2:4]) == {ids[i], ids[j]} for c in contact_ok)
                if d < lim and not allowed:
                    res.setdefault("_inter", []).append((fr, ids[i], ids[j], round(d, 3)))
    inter = res.pop("_inter", [])
    add("character_intersection", not inter, f"{len(inter)} frames, first: {inter[:3]}")
    # rigid legs: the stance foot is the SLOWER of the two each frame; it should be ~stationary
    fps = sc.render.fps; worst_slide = 0; worst_pen = 0; slide_frames = 0; slide_at = []
    for cid, ff in feet.items():
        L, Rr = ff["L"], ff["R"]
        for k in range(1, len(L)):
            if L[k][2] or L[k - 1][2]: continue
            worst_pen = min(worst_pen, L[k][1].z - 0.02, Rr[k][1].z - 0.02)
            vL = (L[k][1].xy - L[k - 1][1].xy).length * fps; vR = (Rr[k][1].xy - Rr[k - 1][1].xy).length * fps
            v = min(vL, vR); worst_slide = max(worst_slide, v)
            if v > 0.35: slide_frames += 1; slide_at.append((cid, L[k][0], round(v, 2)))
    add("foot_sliding", slide_frames <= 6, f"planted-foot max speed {worst_slide:.2f} m/s, frames over 0.35 m/s: {slide_frames} worst: {sorted(slide_at, key=lambda x: -x[2])[:6]}", severity="warning")
    add("floor_penetration", worst_pen > -0.03, f"lowest foot sole {worst_pen:+.3f} m")
    # 6 camera continuity inside shots (whip pans exempt)
    jumps = []
    for sh in S.spec["shots"]:
        f0 = S.frame(sh["start_s"]); f1 = S.frame(sh["end_s"]) - 1
        if sh["camera"].get("move", "").startswith("whip"): continue
        for fr in range(f0 + 1, f1 + 1):
            if fr in cams and fr - 1 in cams:
                dp = (cams[fr][0] - cams[fr - 1][0]).length; da = math.degrees(cams[fr][1].rotation_difference(cams[fr - 1][1]).angle)
                if dp > 0.2 or da > 12: jumps.append((sh["id"], fr, round(dp, 3), round(da, 1)))
    add("camera_continuity", not jumps, f"{len(jumps)} discontinuities {jumps[:3]}")
    # 6b subject visibility: ray-cast camera -> subject eye line (sampled), flags set pieces blocking the shot
    dg = bpy.context.evaluated_depsgraph_get(); occl = []
    for sh in S.spec["shots"]:
        subj = sh["camera"]["subject"]; ids = subj if isinstance(subj, list) else [subj]
        if not all(isinstance(i, str) for i in ids): continue
        f0 = S.frame(sh["start_s"]); f1 = S.frame(sh["end_s"]) - 1
        for fr in (f0, (f0 + f1) // 2, f1):
            sc.frame_set(fr)
            cam = bpy.data.objects.get(f"CAM_{sh['id']}")
            for cid in ids:
                rig = bpy.data.objects[f"{cid}_rig"]
                eye = rig.matrix_world @ rig.pose.bones["head"].tail - Vector((0, 0, (rig["dim_hair_top"] - rig["dim_chin"]) * 0.45))
                o = cam.matrix_world.translation; d = eye - o; dist = d.length
                hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, d.normalized(), distance=dist - 0.05)
                if hit and not ob.name.startswith(cid):
                    occl.append((sh["id"], fr, cid, ob.name))
    add("subject_visible", not occl, f"{len(occl)} occluded samples {occl[:3]}", severity="warning")
    # 7 relative scale against canon (heights must match the lineup ratios)
    for cid, a in S.actors.items():
        exp = canon["relative_height_measured"][cid] * 1.80
        add(f"height:{cid}", abs(a.rig["dim_hair_top"] - exp) < 0.03, f"{a.rig['dim_hair_top']:.3f} m vs canon {exp:.3f} m")
    # 8 props above floor
    for n, pr in S.props.items():
        sc.frame_set(sc.frame_end); z = pr.matrix_world.translation.z
        add(f"prop_floor:{n}", z > -0.01, f"z={z:.3f}", severity="warning")
    sc.frame_set(1)
    return res
