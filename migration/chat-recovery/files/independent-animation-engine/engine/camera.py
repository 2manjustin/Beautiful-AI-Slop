"""Cinematic camera library. Cameras are INDEPENDENT of performance: a shot samples the
already-animated subjects and builds its own path, so one performance can be re-shot
from any number of angles without touching the characters.

Shot spec (scene JSON "camera"):
  subject     : "CHAR_01" | ["CHAR_01","CHAR_04"] | [x,y,z]
  size        : extreme_close | close | medium_close | medium | medium_wide | wide | establishing   (start framing)
  size_to     : optional end framing (names or metres of visible frame height) (push-in / pull-out are size changes at fixed lens)
  angle       : azimuth in degrees relative to the (first) subject's facing; 0 = from the front, 90 = from their left
  angle_to    : optional end azimuth (orbit)
  height      : eye | low | high | overhead | <float metres relative to eye line>
  lens        : focal length mm (default 40 -> measured apparent FOV of the reference clips ~35-50mm)
  fstop       : depth of field (default 2.2 = shallow, background lanterns bloom into bokeh)
  move        : static | push_in | pull_out | orbit | track | pan | crane_up | crane_down | whip_out | whip_in | handheld | ots
  ease        : ease_in_out | ease_in | ease_out | linear
  drift       : micro drift amplitude (metres) - the reference "static" shots are never perfectly locked
  shake       : handheld shake amplitude (degrees)
  aim_offset  : [x,y,z] adjustment of the look-at point
  ots_over    : for move=ots, the character whose shoulder we look over
  move_span   : [a, b] fractions of the shot during which the move happens (hold before/after)
  pos / pos_to: explicit camera position(s) in metres (overrides framing distance)
"""
import bpy, math
from mathutils import Vector, Euler

R = math.radians
SIZES = {"extreme_close": 0.32, "close": 0.6, "medium_close": 0.95, "medium": 1.25, "medium_wide": 1.9, "wide": 3.2, "establishing": 6.0}
# visible frame HEIGHT in metres at the subject for each shot size (character head ~0.45 m)
SIZE_AIM_DZ = {"extreme_close": -0.02, "close": -0.04, "medium_close": -0.12, "medium": -0.25, "medium_wide": -0.45, "wide": -0.6, "establishing": -0.6}
def _size(v):
    """shot size name or frame height in metres"""
    return SIZES[v] if isinstance(v, str) else float(v)


def _dz(v):
    """aim offset for a size name or a metric size (interpolated between the named sizes)"""
    if isinstance(v, str): return SIZE_AIM_DZ.get(v, 0)
    pts = sorted((SIZES[k], SIZE_AIM_DZ[k]) for k in SIZES); v = float(v)
    if v <= pts[0][0]: return pts[0][1]
    for (a, da), (b, db) in zip(pts, pts[1:]):
        if v <= b: return da + (db - da) * (v - a) / (b - a)
    return pts[-1][1]


HEIGHTS = {"eye": -0.06, "low": -0.55, "high": 0.7, "overhead": 2.4}


def _ease(t, kind):
    if kind == "linear": return t
    if kind == "ease_in": return t * t * t
    if kind == "ease_out": return 1 - (1 - t) ** 3
    return t * t * (3 - 2 * t) if kind != "ease_in_out_strong" else (t ** 3 * (t * (6 * t - 15) + 10))


def subject_point(sc, subj, frame):
    """Eye-line point of a subject at a frame (after animation)."""
    if isinstance(subj, (list, tuple)) and len(subj) == 3 and not isinstance(subj[0], str):
        return Vector(subj), 0.0
    ids = subj if isinstance(subj, (list, tuple)) else [subj]
    sc.frame_set(frame)
    pts = []; heading = None
    for cid in ids:
        rig = bpy.data.objects[f"{cid}_rig"]
        hb = rig.pose.bones["head"]
        head_w = rig.matrix_world @ hb.head
        eye_h = (rig["dim_head_top"] - rig["dim_chin"]) * 0.5 + (rig["dim_chin"] - rig["dim_torso_top"])
        pts.append(head_w + (rig.matrix_world.to_3x3() @ (hb.matrix.to_3x3() @ Vector((0, eye_h, 0)))))
        if heading is None: heading = rig.matrix_world.to_euler().z
    p = sum(pts, Vector()) / len(pts)
    return p, heading


def _frame_dist(height_m, lens, sc):
    aspect = sc.render.resolution_x / sc.render.resolution_y
    sensor_h = 36.0 / aspect
    vfov = 2 * math.atan(sensor_h / 2 / lens)
    return height_m / 2 / math.tan(vfov / 2)


def build(sc, spec, f0, f1, name="CAM"):
    cam_data = bpy.data.cameras.new(name); cam = bpy.data.objects.new(name, cam_data); sc.collection.objects.link(cam)
    lens = spec.get("lens", 40); cam_data.lens = lens; cam_data.sensor_width = 36
    cam_data.clip_start = 0.05; cam_data.clip_end = 200
    focus = bpy.data.objects.new(name + "_focus", None); sc.collection.objects.link(focus)
    cam_data.dof.use_dof = spec.get("fstop", 2.2) < 16; cam_data.dof.aperture_fstop = spec.get("fstop", 2.2); cam_data.dof.focus_object = focus
    move = spec.get("move", "static"); ease = spec.get("ease", "ease_in_out")
    subj = spec["subject"]
    size0 = spec.get("size", "medium"); size1 = spec.get("size_to", {"push_in": _tighter(size0), "pull_out": _wider(size0)}.get(move, size0))
    az0 = spec.get("angle", 0.0); az1 = spec.get("angle_to", az0 + (spec.get("orbit_deg", 25) if move == "orbit" else 0))
    hgt = spec.get("height", "eye"); h = HEIGHTS.get(hgt, hgt) if isinstance(hgt, str) else hgt
    h1 = spec.get("height_to", h + (0.6 if move == "crane_up" else -0.6 if move == "crane_down" else 0))
    aim_off = Vector(spec.get("aim_offset", (0, 0, 0)))
    drift = spec.get("drift", 0.01); shake = spec.get("shake", 0.6 if move == "handheld" else 0.0)
    step = 1 if move.startswith("whip") else 4
    # lock base framing on the first frame (camera follows only for 'track'/'ots')
    p_start, heading0 = subject_point(sc, subj, f0)
    frames = list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else [])
    for fr in frames:
        t = (fr - f0) / max(1, f1 - f0)
        a_, b_ = spec.get("move_span", (0.0, 1.0)); t = min(1.0, max(0.0, (t - a_) / max(1e-6, b_ - a_)))
        e = _ease(t, ease)
        if move in ("track", "ots") or move.startswith("whip"):
            p, heading = subject_point(sc, subj, fr)
            heading = heading0 if move.startswith("whip") else heading
        else:
            p, heading = p_start, heading0
        size = _size(size0) + (_size(size1) - _size(size0)) * e
        dist = _frame_dist(size, lens, sc)
        az = R(az0 + (az1 - az0) * e)
        # direction from subject toward camera, in world; subject faces -Y rotated by heading
        d = Vector((math.sin(heading + az), -math.cos(heading + az), 0))
        hh = h + (h1 - h) * e
        aim = p + Vector((0, 0, _dz(size0) * (1 - e) + _dz(size1) * e)) + aim_off
        if move == "ots":
            over = bpy.data.objects[f"{spec['ots_over']}_rig"]; sc.frame_set(fr)
            sh = over.matrix_world @ over.pose.bones["head"].head
            toward = (p - sh); toward.z = 0; toward.normalize()
            side = Vector((-toward.y, toward.x, 0)) * spec.get("ots_side", 0.32)
            loc = sh - toward * 0.65 + side + Vector((0, 0, 0.12))
        else:
            loc = aim + d * dist + Vector((0, 0, hh - (_dz(size0) * (1 - e) + _dz(size1) * e)))
        if "pos" in spec:   # explicit camera position (absolute, metres) overrides the framing distance
            loc = Vector(spec["pos"]) + (Vector(spec["pos_to"]) - Vector(spec["pos"])) * e if "pos_to" in spec else Vector(spec["pos"])
        bounds = spec.get("_bounds")
        if bounds:   # keep the camera inside the set: slide toward the aim point until inside
            for _ in range(40):
                if all(bounds[i][0] <= loc[i] <= bounds[i][1] for i in range(3)): break
                loc = aim + (loc - aim) * 0.93
        # micro drift (measured in reference 'static' shots) + optional handheld shake
        ph = fr / sc.render.fps
        loc += Vector((math.sin(ph * 0.9) * drift, math.sin(ph * 0.7 + 1) * drift * 0.5, math.sin(ph * 1.1 + 2) * drift * 0.6))
        look = aim - loc
        rot = look.to_track_quat('-Z', 'Y').to_euler()
        if move in ("pan",):
            rot.z += R(spec.get("pan_deg", 20)) * (e - 0.5)
        if move.startswith("whip"):
            # whip pan: 90-degree yaw over the first (whip_in) or last (whip_out) 7 frames, motion-blurred
            n = spec.get("whip_frames", 7)
            if move == "whip_out" and fr > f1 - n: rot.z += R(90) * ((fr - (f1 - n)) / n) ** 2
            if move == "whip_in" and fr < f0 + n: rot.z -= R(90) * (1 - (fr - f0) / n) ** 2
        if shake:
            rot.x += R(shake) * math.sin(ph * 7.3) * 0.5 + R(shake) * math.sin(ph * 13.1) * 0.25
            rot.z += R(shake) * math.sin(ph * 5.7 + 1) * 0.5
        cam.location = loc; cam.rotation_euler = rot
        cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_euler", frame=fr)
        focus.location = p; focus.keyframe_insert("location", frame=fr)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if step == 1 else 'BEZIER'
    return cam


_ORDER = ["extreme_close", "close", "medium_close", "medium", "medium_wide", "wide", "establishing"]


def _tighter(s):
    if not isinstance(s, str): return float(s) * 0.75
    i = _ORDER.index(s); return _ORDER[max(0, i - 1)]


def _wider(s):
    if not isinstance(s, str): return float(s) * 1.4
    i = _ORDER.index(s); return _ORDER[min(len(_ORDER) - 1, i + 1)]
