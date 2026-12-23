"""Reusable, parameterised motion library for the rigid block-anatomy cast.

Every motion is a function  motion(actor, start_frame, **params) -> end_frame  that writes
keyframes. Motions only key the channels they own; Bezier (auto-clamped) interpolation
between successive keys gives ease-in/ease-out and seamless blends between motions.
Per-character performance profiles (animations/profiles.json) scale timing and amplitude,
so the SAME walk call produces the protagonist's bouncy walk or the grandmother's gentle one.

Semantic channels (degrees) -> measured rig axes (see docs in animations/README.md):
  arm.<S>/hand.<S>:  fwd (+ = raise forward)   out (+ = away from body)   twist
  leg.<S>:           fwd (+ = swing forward)   out
  spine/head/hips:   pitch (+ = lean forward / nod down)   roll (+ = tilt to own left)   yaw (+ = turn to own left)
  hips location:     up, fwd, side (metres, character space)
Anatomy is rigid: no channel can bend or stretch a part, so the design can never deform.
"""
import bpy, math, json, os
from mathutils import Vector, Matrix
from . import face

R = math.radians


# ------------------------------------------------------------------ actor wrapper
class Actor:
    def __init__(self, rig, root, profile=None):
        self.rig = rig; self.cid = rig["char_id"]; self.root = root
        P = json.load(open(os.path.join(root, "animations", "profiles.json")))
        self.p = dict(P["default"]); self.p.update(P["characters"].get(self.cid, {}))
        if profile: self.p.update(profile)
        self.leg_len = rig["dim_leg_len"]; self.fps = bpy.context.scene.render.fps
        if not rig.animation_data: rig.animation_data_create()
        if not rig.animation_data.action: rig.animation_data.action = bpy.data.actions.new(f"{self.cid}_perf")
        self.seed = sum(ord(c) for c in self.cid)
        # limbs: abduction (Z) applied before flexion (X) so "out" stays outward even with the arm overhead
        for pb in rig.pose.bones:
            if pb.name.startswith(("arm.", "leg.", "hand.")): pb.rotation_mode = 'ZYX'
            else: pb.rotation_mode = 'XYZ'
        face._TIMELINE.pop(rig.name, None)

    def f(self, seconds):
        """Seconds -> frames, scaled by the character's tempo (slower characters take longer)."""
        return max(1, int(round(seconds * self.fps / self.p["tempo"])))

    def rnd(self, i):   # deterministic pseudo-random in [0,1)
        x = math.sin((i + 1) * 12.9898 + self.seed * 78.233) * 43758.5453
        return x - math.floor(x)

    # -------- motion boundaries: hold the previous pose until this motion starts
    def start_motion(self, frame):
        self._ms = frame; self._held = set()

    def _hold(self, bone, frame):
        """Before the first key a motion writes on a bone, pin that bone's current (evaluated) value at the
        motion's start frame, so motions blend from where the previous one left off instead of from frame 1."""
        ms = getattr(self, "_ms", None)
        if ms is None or bone in self._held or frame <= ms: self._held.add(bone) if ms is not None else None; return
        self._held.add(bone)
        act = self.rig.animation_data.action
        for path in (f'pose.bones["{bone}"].rotation_euler', f'pose.bones["{bone}"].location'):
            for i in range(3):
                fc = act.fcurves.find(path, index=i)
                if fc and len(fc.keyframe_points) and not any(abs(k.co[0] - ms) < 0.5 for k in fc.keyframe_points):
                    fc.keyframe_points.insert(ms, fc.evaluate(ms))

    # -------- low-level keying
    def key_bone(self, bone, frame, **ch):
        self._hold(bone, frame)
        pb = self.rig.pose.bones[bone]; side = bone.split(".")[-1] if "." in bone else None
        e = list(pb.rotation_euler)
        if bone.startswith(("arm.", "leg.", "hand.")):
            if "fwd" in ch: e[0] = -R(ch["fwd"])
            if "out" in ch: e[2] = -R(ch["out"]) if side == "L" else R(ch["out"])
            if "twist" in ch: e[1] = R(ch["twist"]) * (1 if side == "L" else -1)
        else:
            if "pitch" in ch: e[0] = R(ch["pitch"])
            if "roll" in ch: e[2] = -R(ch["roll"])
            if "yaw" in ch: e[1] = R(ch["yaw"])
        pb.rotation_euler = e
        pb.keyframe_insert("rotation_euler", frame=frame)
        if bone == "hips" and any(k in ch for k in ("up", "fwd_m", "side")):
            l = list(pb.location)
            if "side" in ch: l[0] = ch["side"]
            if "up" in ch: l[1] = ch["up"]
            if "fwd_m" in ch: l[2] = ch["fwd_m"]
            pb.location = l; pb.keyframe_insert("location", frame=frame)

    def key_pose(self, frame, pose):
        """pose: {bone: {channel: value}}"""
        for b, ch in pose.items(): self.key_bone(b, frame, **ch)

    def key_world(self, frame, loc=None, heading=None):
        """Character placement in the world. heading in degrees, 0 = facing -Y (towards default camera)."""
        if loc is not None:
            self.rig.location = (loc[0], loc[1], loc[2] if len(loc) > 2 else self.rig.location.z)
            self.rig.keyframe_insert("location", frame=frame)
        if heading is not None:
            self.rig.rotation_euler = (0, 0, R(heading)); self.rig.keyframe_insert("rotation_euler", frame=frame)

    def heading(self):
        return math.degrees(self.rig.rotation_euler.z)

    def forward(self):
        h = self.rig.rotation_euler.z
        return Vector((math.sin(h), -math.cos(h), 0))   # local -Y in world


NEUTRAL = {"spine": dict(pitch=0, roll=0, yaw=0), "head": dict(pitch=0, roll=0, yaw=0),
           "hips": dict(pitch=0, roll=0, yaw=0, up=0, fwd_m=0, side=0),
           "arm.L": dict(fwd=0, out=3, twist=0), "arm.R": dict(fwd=0, out=3, twist=0),
           "hand.L": dict(fwd=0, out=0, twist=0), "hand.R": dict(fwd=0, out=0, twist=0),
           "leg.L": dict(fwd=0, out=0, twist=0), "leg.R": dict(fwd=0, out=0, twist=0)}


def rest(a, frame, posture=True):
    """Key the neutral standing pose (with the character's habitual posture)."""
    pose = json.loads(json.dumps(NEUTRAL))
    if posture:
        pose["spine"]["pitch"] = a.p["posture_pitch"]; pose["head"]["pitch"] = a.p["head_pitch"]
        pose["arm.L"]["out"] = pose["arm.R"]["out"] = a.p["arm_rest_out"]
    a.key_pose(frame, pose)
    return frame


# ------------------------------------------------------------------ idle / breathing / blinks
def idle(a, start, duration=3.0, intensity=1.0, blinks=True, **_):
    """Alive-while-still: breathing, slow weight shift, head micro-motion, blinks."""
    n = a.f(duration); amp = a.p["idle_amp"] * intensity
    step = max(6, a.f(0.5))
    for i, fr in enumerate(range(start, start + n + 1, step)):
        t = (fr - start) / a.fps
        br = math.sin(t * 2 * math.pi / a.p["breath_period"])
        sway = math.sin(t * 2 * math.pi / 5.3 + a.seed)
        a.key_bone("spine", fr, pitch=a.p["posture_pitch"] + 0.8 * br * amp, roll=0.6 * sway * amp)
        a.key_bone("hips", fr, roll=1.0 * sway * amp, side=0.006 * sway * amp, up=0.002 * br * amp, pitch=0, yaw=0, fwd_m=0)
        a.key_bone("head", fr, pitch=a.p["head_pitch"] + 1.2 * math.sin(t * 1.3 + 1) * amp, yaw=2.0 * math.sin(t * 0.7 + a.seed) * amp, roll=0.8 * sway * amp)
        for s in "LR":
            a.key_bone(f"arm.{s}", fr, fwd=1.2 * br * amp, out=a.p["arm_rest_out"] + 0.6 * br * amp)
    if blinks: auto_blink(a, start, start + n)
    return start + n


def auto_blink(a, start, end):
    fr = start + int(a.fps * 0.6 * a.rnd(1)); i = 0
    while fr < end - 4:
        face.blink(a.rig, fr, dur=3)
        i += 1; fr += int(a.fps * a.p["blink_interval"] * (0.6 + 0.8 * a.rnd(i)))


# ------------------------------------------------------------------ locomotion
def _leg_drop(a, theta_deg):
    """Hips must drop by L(1-cos θ) when rigid legs are spread, so both feet stay on the floor."""
    return -a.leg_len * (1 - math.cos(R(theta_deg)))


def walk(a, start, to, speed=1.0, style=None, arm_swing=1.0, settle=True, gaze_ahead=True, face=None, **_):
    """Walk in a straight line to `to` (x, y). Turns toward the target first if needed.
    speed scales cadence; style in {None,'happy','sad','tired','hurried','sneak'}.
    face: final heading in degrees, or an Actor / [x,y] to turn toward on arrival."""
    rig = a.rig; p = a.p
    st = dict(happy=(1.15, 1.2, -2, 1.5), sad=(0.8, 0.6, 6, -0.5), tired=(0.75, 0.5, 8, -1), hurried=(1.3, 1.1, 5, 0.5), sneak=(0.7, 0.4, 10, 0)).get(style, (1, 1, 0, 0))
    cad, amp, lean, bounce = st
    theta = p["stride_deg"] * min(1.2, amp * 0.6 + 0.4)
    swing = p["arm_swing_deg"] * arm_swing * amp
    half = max(4, int(round(a.fps * p["step_time"] / (speed * cad))))   # frames per step
    step_len = 2 * a.leg_len * math.sin(R(theta))
    p0 = rig.location.copy(); p1 = Vector((to[0], to[1], p0.z)); dist = (p1 - p0).length
    if dist < 1e-3: return start
    # turn first (anticipatory head turn leads the body)
    want = math.degrees(math.atan2((p1 - p0).x, -(p1 - p0).y))
    fr = start
    rig.location = p0   # walks are planned from the evaluated start position

    if abs(((want - a.heading()) + 180) % 360 - 180) > 15:
        fr = turn(a, fr, want)
    a.key_world(fr, loc=p0)
    steps = max(1, round(dist / step_len)); step_len = dist / steps
    # anticipation: small weight shift onto the stance leg
    a.key_bone("hips", fr, roll=2, side=0.01, up=0, fwd_m=0, pitch=0, yaw=0)
    a.key_bone("spine", fr, pitch=p["posture_pitch"] + lean * 0.3, roll=-1, yaw=0)
    fr0 = fr + max(2, half // 3)
    for i in range(steps + 1):
        f_ = fr0 + i * half
        sgn = 1 if i % 2 == 0 else -1
        th = theta if 0 < i < steps else theta * 0.6
        if i == steps: th = 0
        a.key_bone("leg.L", f_, fwd=sgn * th); a.key_bone("leg.R", f_, fwd=-sgn * th)
        sw = swing if 0 < i < steps else swing * 0.5
        if i == steps: sw = 0
        a.key_bone("arm.L", f_, fwd=-sgn * sw, out=p["arm_rest_out"]); a.key_bone("arm.R", f_, fwd=sgn * sw, out=p["arm_rest_out"])
        a.key_bone("hips", f_, up=_leg_drop(a, th), yaw=sgn * 3 * amp, roll=0, side=0, fwd_m=0, pitch=0)
        a.key_bone("spine", f_, pitch=p["posture_pitch"] + lean, yaw=-sgn * 4 * amp, roll=0)
        a.key_bone("head", f_, pitch=p["head_pitch"] + (lean * 0.5 if style in ("sad", "tired") else 0), yaw=sgn * 2 * amp, roll=0)
        if i < steps:   # passing position: legs together, body highest (+ bounce)
            fp = f_ + half // 2
            a.key_bone("leg.L", fp, fwd=0); a.key_bone("leg.R", fp, fwd=0)
            a.key_bone("hips", fp, up=p["bob"] * (1 + bounce) * 0.5, yaw=0, roll=0, side=0, fwd_m=0, pitch=0)
        pos = p0 + (p1 - p0) * (i / steps)
        a.key_world(f_, loc=pos)
    end = fr0 + steps * half
    # body travels at constant velocity during the cycle (linear location keys)
    _linear(rig, "location", fr0, end)
    if settle:   # follow-through: slight overshoot of the torso, then settle
        a.key_bone("spine", end + 3, pitch=p["posture_pitch"] - 2, roll=0, yaw=0)
        a.key_bone("head", end + 5, pitch=p["head_pitch"] + 2, yaw=0, roll=0)
        rest(a, end + a.f(0.45))
        end = end + a.f(0.45)
    if face is not None:
        if isinstance(face, Actor): tgt = face.rig.location
        elif isinstance(face, (list, tuple)): tgt = Vector((face[0], face[1], 0))
        else: tgt = None
        hd = face if tgt is None else math.degrees(math.atan2((tgt - rig.location).x, -(tgt - rig.location).y))
        end = turn(a, end, hd)
    return end


def run(a, start, to, **kw):
    """Run = walk with the character's run profile (bigger stride and swing, more lean, faster cadence)."""
    prof = dict(a.p); a.p = dict(a.p, stride_deg=a.p["run_stride_deg"], arm_swing_deg=a.p["run_arm_swing_deg"],
                                 step_time=a.p["run_step_time"], bob=a.p["bob"] * 2.2, posture_pitch=a.p["posture_pitch"] + 8)
    try: return walk(a, start, to, **kw)
    finally: a.p = prof


def turn(a, start, heading, duration=None, **_):
    """Step-turn in place: head leads, body follows with two small steps."""
    h0 = a.heading(); dh = ((heading - h0) + 180) % 360 - 180
    n = a.f(duration or (0.35 + abs(dh) / 180 * 0.6))
    a.key_world(start, heading=h0)
    a.key_bone("head", start, yaw=0, pitch=a.p["head_pitch"], roll=0)
    a.key_bone("head", start + n // 3, yaw=max(-50, min(50, dh * 0.5)), pitch=a.p["head_pitch"], roll=0)   # eyes/head lead
    face.set_gaze(a.rig, start, 0, 0); face.set_gaze(a.rig, start + max(1, n // 6), 1 if dh > 0 else -1, 0)
    for k, fr in enumerate((start + n // 3, start + 2 * n // 3)):
        s = "L" if k == 0 else "R"
        a.key_bone(f"leg.{s}", fr, fwd=10); a.key_bone(f"leg.{'R' if s == 'L' else 'L'}", fr, fwd=-4)
        a.key_bone("hips", fr, up=_leg_drop(a, 10), roll=0, side=0, fwd_m=0, pitch=0, yaw=0)
    a.key_world(start + n, heading=h0 + dh)
    a.key_bone("head", start + n, yaw=0, pitch=a.p["head_pitch"], roll=0)
    face.set_gaze(a.rig, start + n, 0, 0)
    for s in "LR": a.key_bone(f"leg.{s}", start + n, fwd=0)
    a.key_bone("hips", start + n, up=0, roll=0, side=0, fwd_m=0, pitch=0, yaw=0)
    return start + n


def _linear(rig, path, f0, f1):
    fcs = [fc for fc in rig.animation_data.action.fcurves if fc.data_path == path]
    for fc in fcs:
        for kp in fc.keyframe_points:
            if f0 <= kp.co[0] < f1: kp.interpolation = 'LINEAR'


# ------------------------------------------------------------------ sitting
def sit_down(a, start, seat_height=0.47, back=0.0, duration=1.2, **_):
    """Anticipate (lean forward), lower hips onto the seat, legs swing to horizontal, settle back.
    Rigid legs: seated legs point straight forward (no knees), the canon toy pose."""
    p = a.p; n = a.f(duration)
    hip_h = a.rig["dim_torso_bot"]; drop = seat_height - hip_h
    rest(a, start)
    a.key_bone("spine", start + n // 4, pitch=p["posture_pitch"] + 18, roll=0, yaw=0)     # anticipation lean
    for s in "LR": a.key_bone(f"arm.{s}", start + n // 4, fwd=14, out=p["arm_rest_out"] + 4)
    a.key_bone("hips", start + n // 4, up=0, fwd_m=0, pitch=0, roll=0, yaw=0, side=0)
    a.key_bone("hips", start + 3 * n // 4, up=drop + 0.02, fwd_m=-back - 0.06, pitch=0, roll=0, yaw=0, side=0)
    for s in "LR": a.key_bone(f"leg.{s}", start + 3 * n // 4, fwd=70)
    a.key_bone("hips", start + n, up=drop, fwd_m=-back, pitch=0, roll=0, yaw=0, side=0)   # land + settle
    for s in "LR":
        a.key_bone(f"leg.{s}", start + n, fwd=90)
        a.key_bone(f"arm.{s}", start + n, fwd=8, out=p["arm_rest_out"])
    a.key_bone("spine", start + n, pitch=p["posture_pitch"] - 2, roll=0, yaw=0)
    a.key_bone("spine", start + n + a.f(0.3), pitch=p["posture_pitch"], roll=0, yaw=0)
    a.rig["_seated"] = 1; a.rig["_seat_drop"] = drop; a.rig["_seat_back"] = back
    return start + n + a.f(0.3)


def seated(a, start, seat_height=0.47, back=0.0, **_):
    """Key an already-seated pose (for shots that open with the character sitting)."""
    drop = seat_height - a.rig["dim_torso_bot"]
    a.key_bone("hips", start, up=drop, fwd_m=-back, pitch=0, roll=0, yaw=0, side=0)
    for s in "LR": a.key_bone(f"leg.{s}", start, fwd=90); a.key_bone(f"arm.{s}", start, fwd=8, out=a.p["arm_rest_out"])
    a.key_bone("spine", start, pitch=a.p["posture_pitch"], roll=0, yaw=0); a.key_bone("head", start, pitch=a.p["head_pitch"], yaw=0, roll=0)
    a.rig["_seated"] = 1; a.rig["_seat_drop"] = drop; a.rig["_seat_back"] = back
    return start


def stand_up(a, start, duration=1.1, **_):
    p = a.p; n = a.f(duration)
    drop = a.rig.get("_seat_drop", 0); back = a.rig.get("_seat_back", 0)
    a.key_bone("spine", start, pitch=p["posture_pitch"], roll=0, yaw=0)
    a.key_bone("spine", start + n // 3, pitch=p["posture_pitch"] + 22, roll=0, yaw=0)    # weight forward over feet
    for s in "LR": a.key_bone(f"arm.{s}", start + n // 3, fwd=20, out=p["arm_rest_out"] + 5)
    a.key_bone("hips", start + n // 3, up=drop, fwd_m=-back, pitch=0, roll=0, yaw=0, side=0)
    for s in "LR": a.key_bone(f"leg.{s}", start + n // 3, fwd=90)
    a.key_bone("hips", start + 3 * n // 4, up=0.01, fwd_m=0, pitch=0, roll=0, yaw=0, side=0)
    for s in "LR": a.key_bone(f"leg.{s}", start + 3 * n // 4, fwd=0)
    rest(a, start + n)
    a.rig["_seated"] = 0
    return start + n


# ------------------------------------------------------------------ head, eyes, attention
def look(a, start, yaw=0, pitch=0, duration=0.5, hold=0.0, **_):
    """Eyes lead the head by ~1/4 of the move (natural attention shift). Large turns are shared
    with the torso (head max ~50 deg), like a real look-over-the-shoulder."""
    n = a.f(duration)
    if abs(yaw) > 35:
        sy = (abs(yaw) - 35) * (1 if yaw > 0 else -1); yaw -= sy
        a.key_bone("spine", start + n, yaw=min(35, max(-35, sy)), pitch=a.p["posture_pitch"], roll=0)
    gx = max(-1, min(1, yaw / 30)); gy = max(-1, min(1, -pitch / 20))
    face.set_gaze(a.rig, start, 0, 0); face.set_gaze(a.rig, start + max(1, n // 4), gx, gy)
    a.key_bone("head", start + n, yaw=yaw, pitch=a.p["head_pitch"] + pitch, roll=0)
    face.set_gaze(a.rig, start + n + a.f(0.25), gx * 0.3, gy * 0.3)   # eyes re-centre as head arrives
    return start + n + a.f(hold)


def look_at(a, start, target, duration=0.5, hold=0.0, **_):
    """target: world (x,y,z) or another Actor."""
    if isinstance(target, Actor):
        t = target.rig.location + Vector((0, 0, target.rig["dim_chin"] + 0.1))
    else: t = Vector(target)
    head = a.rig.location + Vector((0, 0, a.rig["dim_chin"] + 0.1)); d = t - head
    ang = math.degrees(math.atan2(d.x, -d.y)) - a.heading(); ang = (ang + 180) % 360 - 180
    pitch = -math.degrees(math.atan2(d.z, max(0.05, d.xy.length)))
    return look(a, start, yaw=max(-70, min(70, ang)), pitch=max(-30, min(30, pitch)), duration=duration, hold=hold)


def nod(a, start, times=2, depth=10, **_):
    n = a.f(0.28)
    hp = a.p["head_pitch"]; fr = start
    for i in range(times):
        a.key_bone("head", fr, pitch=hp, yaw=0, roll=0); a.key_bone("head", fr + n // 2, pitch=hp + depth * (1 - 0.25 * i), yaw=0, roll=0); fr += n
    a.key_bone("head", fr, pitch=hp, yaw=0, roll=0)
    return fr


def shake_head(a, start, times=2, angle=14, **_):
    n = a.f(0.3); fr = start
    for i in range(times):
        a.key_bone("head", fr + n // 2, yaw=angle, pitch=a.p["head_pitch"], roll=0); a.key_bone("head", fr + n, yaw=-angle, pitch=a.p["head_pitch"], roll=0); fr += n
    a.key_bone("head", fr + n // 2, yaw=0, pitch=a.p["head_pitch"], roll=0)
    return fr + n // 2


# ------------------------------------------------------------------ gestures / social
def wave(a, start, hand="R", times=3, **_):
    p = a.p; n = a.f(0.25); amp = p["gesture_amp"]
    a.key_bone(f"arm.{hand}", start, fwd=0, out=p["arm_rest_out"])
    up = start + a.f(0.3)
    a.key_bone(f"arm.{hand}", up, fwd=20, out=150 * min(1, amp + 0.2))
    fr = up
    for i in range(times):
        a.key_bone(f"arm.{hand}", fr + n // 2, fwd=20, out=130 * min(1, amp + 0.2)); a.key_bone(f"arm.{hand}", fr + n, fwd=20, out=160 * min(1, amp + 0.2)); fr += n
    a.key_bone(f"arm.{hand}", fr + a.f(0.4), fwd=0, out=p["arm_rest_out"])
    return fr + a.f(0.4)


def point(a, start, target=None, hand="R", hold=1.0, **_):
    """Point the rigid arm straight at a world target (or straight ahead)."""
    fwd, out = 75, 10
    if target is not None:
        t = Vector(target); sh = a.rig.matrix_world @ a.rig.pose.bones[f"arm.{hand}"].head
        d = a.rig.matrix_world.inverted().to_3x3() @ (t - sh)   # character space
        fwd = math.degrees(math.atan2(-d.y, -d.z)); out = math.degrees(math.atan2(d.x if hand == "L" else -d.x, max(0.05, -d.y)))
    n = a.f(0.35)
    a.key_bone(f"arm.{hand}", start, fwd=0, out=a.p["arm_rest_out"])
    a.key_bone(f"arm.{hand}", start + n // 3, fwd=-8, out=a.p["arm_rest_out"])   # anticipation
    a.key_bone(f"arm.{hand}", start + n, fwd=fwd + 4, out=out)                    # overshoot
    a.key_bone(f"arm.{hand}", start + n + a.f(0.12), fwd=fwd, out=out)
    end = start + n + a.f(hold)
    a.key_bone(f"arm.{hand}", end, fwd=fwd, out=out); a.key_bone(f"arm.{hand}", end + a.f(0.4), fwd=0, out=a.p["arm_rest_out"])
    return end + a.f(0.4)


def talk(a, start, duration=2.0, intensity=1.0, hands=True, **_):
    """Conversational body: beat gestures on alternating hands, head accents, torso lean-in.
    Mouth shapes come from the dialogue/lip-sync track, not from here."""
    p = a.p; n = a.f(duration); amp = p["gesture_amp"] * intensity
    beat = a.f(p["gesture_beat"]); fr = start; i = 0
    while fr < start + n:
        h = "R" if i % 2 == 0 else "L"
        r = a.rnd(i + 7)
        if hands and r > 0.25:
            a.key_bone(f"arm.{h}", fr, fwd=4, out=p["arm_rest_out"])
            a.key_bone(f"arm.{h}", fr + beat // 3, fwd=(28 + 20 * r) * amp, out=p["arm_rest_out"] + 8 * amp, twist=-10)
            a.key_bone(f"hand.{h}", fr + beat // 3, fwd=10 * amp)
            a.key_bone(f"arm.{h}", fr + beat, fwd=(10 + 8 * r) * amp, out=p["arm_rest_out"], twist=0)
            a.key_bone(f"hand.{h}", fr + beat, fwd=0)
        a.key_bone("head", fr + beat // 3, pitch=p["head_pitch"] + (4 if r > 0.5 else -2) * amp, yaw=(r - 0.5) * 10 * amp, roll=(r - 0.5) * 4)
        a.key_bone("spine", fr + beat // 2, pitch=p["posture_pitch"] + 3 * amp * r, roll=0, yaw=(r - 0.5) * 4)
        fr += beat; i += 1
    for h in "LR": a.key_bone(f"arm.{h}", start + n + a.f(0.3), fwd=a.rig.get("_seated", 0) * 8, out=p["arm_rest_out"], twist=0)
    return start + n + a.f(0.3)


def listen(a, start, duration=2.0, **_):
    """Attentive listening: head tilt, slow acknowledging nods, still hands, blinks."""
    n = a.f(duration); hp = a.p["head_pitch"]
    a.key_bone("head", start + a.f(0.4), roll=6, pitch=hp + 2, yaw=0)
    fr = start + a.f(0.9)
    while fr < start + n - a.f(0.8):
        a.key_bone("head", fr, roll=6, pitch=hp + 2, yaw=0); a.key_bone("head", fr + a.f(0.25), roll=5, pitch=hp + 8, yaw=0)
        a.key_bone("head", fr + a.f(0.5), roll=6, pitch=hp + 2, yaw=0); fr += a.f(1.4 + a.rnd(fr))
    a.key_bone("head", start + n, roll=0, pitch=hp, yaw=0)
    auto_blink(a, start, start + n)
    return start + n


def reach(a, start, hand="R", fwd=70, out=10, hold=0.4, retract=True, **_):
    n = a.f(0.5)
    a.key_bone(f"arm.{hand}", start, fwd=0, out=a.p["arm_rest_out"])
    a.key_bone("spine", start + n, pitch=a.p["posture_pitch"] + 6, roll=0, yaw=(8 if hand == "R" else -8))
    a.key_bone(f"arm.{hand}", start + n, fwd=fwd, out=out)
    end = start + n + a.f(hold)
    if retract:
        a.key_bone(f"arm.{hand}", end, fwd=fwd, out=out)
        a.key_bone(f"arm.{hand}", end + a.f(0.45), fwd=0, out=a.p["arm_rest_out"])
        a.key_bone("spine", end + a.f(0.45), pitch=a.p["posture_pitch"], roll=0, yaw=0); end += a.f(0.45)
    return end


def carry_pose(a, start, style="tray", **_):
    """tray: both forearms forward, palms up (rigid arms ~80deg).  box: arms forward + inward hug."""
    fw = {"tray": 78, "box": 60, "plate": 70}[style]; ou = {"tray": 2, "box": -8, "plate": 4}[style]
    a.key_bone("arm.L", start, fwd=fw, out=ou); a.key_bone("arm.R", start, fwd=fw, out=ou)
    a.key_bone("hand.L", start, fwd=-10); a.key_bone("hand.R", start, fwd=-10)
    return start


def release_arms(a, start, duration=0.5, **_):
    n = a.f(duration)
    for s in "LR": a.key_bone(f"arm.{s}", start + n, fwd=a.rig.get("_seated", 0) * 8, out=a.p["arm_rest_out"], twist=0); a.key_bone(f"hand.{s}", start + n, fwd=0)
    return start + n


def hug(a, start, other=None, duration=2.0, **_):
    """Embrace: lean in, both rigid arms forward and inward around the partner, head tilt, hold, release."""
    p = a.p; n = a.f(0.6); h = a.f(duration)
    a.key_bone("arm.L", start, fwd=0, out=p["arm_rest_out"]); a.key_bone("arm.R", start, fwd=0, out=p["arm_rest_out"])
    a.key_bone("spine", start + n, pitch=p["posture_pitch"] + 8, roll=0, yaw=0)
    for s in "LR": a.key_bone(f"arm.{s}", start + n, fwd=72, out=-14)
    a.key_bone("head", start + n, roll=10, pitch=p["head_pitch"] + 5, yaw=12)
    # gentle squeeze during the hold (secondary motion)
    for s in "LR": a.key_bone(f"arm.{s}", start + n + h // 2, fwd=74, out=-18)
    end = start + n + h
    for s in "LR": a.key_bone(f"arm.{s}", end, fwd=72, out=-14)
    for s in "LR": a.key_bone(f"arm.{s}", end + a.f(0.6), fwd=0, out=p["arm_rest_out"])
    a.key_bone("spine", end + a.f(0.6), pitch=p["posture_pitch"], roll=0, yaw=0); a.key_bone("head", end + a.f(0.6), roll=0, pitch=p["head_pitch"], yaw=0)
    return end + a.f(0.6)


def comfort_shoulder(a, start, hand="L", duration=2.0, **_):
    """Hand resting on a seated/standing partner's shoulder with small reassuring pats."""
    n = a.f(0.6)
    a.key_bone(f"arm.{hand}", start + n, fwd=62, out=-6)
    a.key_bone("spine", start + n, pitch=a.p["posture_pitch"] + 10, roll=0, yaw=0)
    a.key_bone("head", start + n, roll=8, pitch=a.p["head_pitch"] + 8, yaw=0)
    fr = start + n
    while fr < start + n + a.f(duration) - a.f(0.5):
        a.key_bone(f"arm.{hand}", fr + a.f(0.2), fwd=58, out=-6); a.key_bone(f"arm.{hand}", fr + a.f(0.4), fwd=62, out=-6); fr += a.f(0.8)
    end = start + n + a.f(duration)
    a.key_bone(f"arm.{hand}", end + a.f(0.5), fwd=0, out=a.p["arm_rest_out"])
    a.key_bone("spine", end + a.f(0.5), pitch=a.p["posture_pitch"], roll=0, yaw=0); a.key_bone("head", end + a.f(0.5), roll=0, pitch=a.p["head_pitch"], yaw=0)
    return end + a.f(0.5)


# ------------------------------------------------------------------ emotional body language
def celebrate(a, start, duration=1.6, jump=True, **_):
    """Anticipation crouch, arms shoot up with overshoot, bounce, settle (ref clip 070050)."""
    p = a.p; seated_ = a.rig.get("_seated", 0)
    a.key_bone("spine", start, pitch=p["posture_pitch"], roll=0, yaw=0)
    for s in "LR": a.key_bone(f"arm.{s}", start, fwd=seated_ * 8, out=p["arm_rest_out"])
    an = start + a.f(0.18)
    a.key_bone("spine", an, pitch=p["posture_pitch"] + 8, roll=0, yaw=0)               # anticipation
    for s in "LR": a.key_bone(f"arm.{s}", an, fwd=-10, out=p["arm_rest_out"] + 5)
    up = an + a.f(0.22)
    for s in "LR": a.key_bone(f"arm.{s}", up, fwd=172, out=22)                         # overshoot
    a.key_bone("spine", up, pitch=p["posture_pitch"] - 8, roll=0, yaw=0); a.key_bone("head", up, pitch=-12, yaw=0, roll=0)
    fr = up
    n = a.f(duration); k = 0
    while fr < up + n:
        bounce = 0.03 if (jump and not seated_) else 0.012
        a.key_bone("hips", fr + a.f(0.15), up=(a.rig.get("_seat_drop", 0) if seated_ else 0) + bounce, fwd_m=-a.rig.get("_seat_back", 0) if seated_ else 0, pitch=0, roll=0, yaw=0, side=0)
        a.key_bone("hips", fr + a.f(0.3), up=a.rig.get("_seat_drop", 0) if seated_ else 0, fwd_m=-a.rig.get("_seat_back", 0) if seated_ else 0, pitch=0, roll=0, yaw=0, side=0)
        for s in "LR": a.key_bone(f"arm.{s}", fr + a.f(0.15), fwd=160 + 6 * (k % 2), out=26 - 6 * (k % 2))
        a.key_bone("spine", fr + a.f(0.15), pitch=p["posture_pitch"] - 6, roll=3 * (1 if k % 2 else -1), yaw=0)
        fr += a.f(0.3); k += 1
    return fr


def dejected(a, start, duration=2.0, **_):
    """Weight sinks: head drops, shoulders/arms fall inward, slow exhale."""
    p = a.p; n = a.f(0.9)
    a.key_bone("head", start + n, pitch=p["head_pitch"] + 24, yaw=-4, roll=-3)
    a.key_bone("spine", start + n, pitch=p["posture_pitch"] + 9, roll=0, yaw=0)
    for s in "LR": a.key_bone(f"arm.{s}", start + n, fwd=a.rig.get("_seated", 0) * 8 + 3, out=-2)
    a.key_bone("head", start + n + a.f(duration), pitch=p["head_pitch"] + 26, yaw=-4, roll=-3)
    return start + n + a.f(duration)


def recover(a, start, duration=0.8, **_):
    """Return from any emotional posture to the character's neutral posture."""
    n = a.f(duration); p = a.p
    a.key_bone("head", start + n, pitch=p["head_pitch"], yaw=0, roll=0)
    a.key_bone("spine", start + n, pitch=p["posture_pitch"], roll=0, yaw=0)
    for s in "LR": a.key_bone(f"arm.{s}", start + n, fwd=a.rig.get("_seated", 0) * 8, out=p["arm_rest_out"], twist=0)
    return start + n


def think(a, start, duration=2.0, hand="R", **_):
    n = a.f(0.6)
    a.key_bone(f"arm.{hand}", start + n, fwd=128, out=-26)    # rigid arm up, hand near chin
    a.key_bone("head", start + n, pitch=a.p["head_pitch"] - 6, yaw=10, roll=5)
    face.set_gaze(a.rig, start + n, 0.4, 0.8)
    end = start + n + a.f(duration)
    a.key_bone(f"arm.{hand}", end, fwd=128, out=-26)
    a.key_bone(f"arm.{hand}", end + a.f(0.5), fwd=a.rig.get("_seated", 0) * 8, out=a.p["arm_rest_out"])
    a.key_bone("head", end + a.f(0.5), pitch=a.p["head_pitch"], yaw=0, roll=0); face.set_gaze(a.rig, end + a.f(0.5), 0, 0)
    return end + a.f(0.5)


def exhausted(a, start, duration=3.0, **_):
    p = a.p; n = a.f(duration)
    a.key_bone("spine", start + a.f(1.0), pitch=p["posture_pitch"] + 12, roll=-2, yaw=0)
    a.key_bone("head", start + a.f(1.0), pitch=p["head_pitch"] + 14, roll=-5, yaw=0)
    for s in "LR": a.key_bone(f"arm.{s}", start + a.f(1.0), fwd=a.rig.get("_seated", 0) * 8, out=0)
    face.set_expression(a.rig, start, "exhausted")
    fr = start + a.f(1.2)
    while fr < start + n - 10:   # slow heavy blinks
        face.set_expression(a.rig, fr, "exhausted", blink=True); face.set_expression(a.rig, fr + a.f(0.4), "exhausted", blink=False); fr += a.f(1.6)
    return start + n


def cry(a, start, duration=2.5, **_):
    p = a.p; n = a.f(duration)
    face.set_face(a.rig, start, "crying")
    a.key_bone("head", start + a.f(0.5), pitch=p["head_pitch"] + 18, roll=0, yaw=0)
    fr = start + a.f(0.5); k = 0
    while fr < start + n:   # sob: small quick spine/shoulder shudders
        a.key_bone("spine", fr, pitch=p["posture_pitch"] + 8 + (2 if k % 2 else 0), roll=1.5 * (1 if k % 2 else -1), yaw=0); fr += a.f(0.18); k += 1
    return start + n


def laugh(a, start, duration=1.8, **_):
    p = a.p; n = a.f(duration)
    face.set_face(a.rig, start, "laughing")
    a.key_bone("head", start + a.f(0.2), pitch=p["head_pitch"] - 12, roll=0, yaw=0)
    fr = start + a.f(0.2); k = 0
    while fr < start + n:
        a.key_bone("spine", fr, pitch=p["posture_pitch"] - 3 + (4 if k % 2 else 0), roll=0, yaw=0); fr += a.f(0.16); k += 1
    a.key_bone("head", start + n, pitch=p["head_pitch"], roll=0, yaw=0)
    return start + n


def fidget(a, start, duration=2.0, **_):
    """Nervous: weight shifts, hand twitches, glances (protagonist hesitation)."""
    n = a.f(duration); fr = start; k = 0
    while fr < start + n:
        s = "L" if k % 2 else "R"
        a.key_bone("hips", fr, side=0.012 * (1 if k % 2 else -1), roll=2 * (1 if k % 2 else -1), up=0, fwd_m=0, pitch=0, yaw=0)
        a.key_bone(f"arm.{s}", fr, fwd=14, out=-6, twist=0); a.key_bone(f"arm.{s}", fr + a.f(0.3), fwd=a.rig.get("_seated", 0) * 8, out=a.p["arm_rest_out"])
        face.set_gaze(a.rig, fr, (a.rnd(k) - 0.5) * 1.6, -0.3)
        fr += a.f(0.7 + 0.3 * a.rnd(k + 3)); k += 1
    face.set_gaze(a.rig, start + n, 0, 0)
    return start + n


def cross_arms(a, start, hold=1.5, **_):
    n = a.f(0.5)
    a.key_bone("arm.L", start + n, fwd=62, out=-32); a.key_bone("arm.R", start + n, fwd=58, out=-28)
    end = start + n + a.f(hold)
    a.key_bone("arm.L", end, fwd=62, out=-32); a.key_bone("arm.R", end, fwd=58, out=-28)
    return release_arms(a, end)


# ------------------------------------------------------------------ restaurant / work / study
def type_laptop(a, start, duration=3.0, intensity=1.0, **_):
    """Seated typing: forearms to the keys, alternating small hand taps, head slightly down."""
    n = a.f(duration)
    for s in "LR": a.key_bone(f"arm.{s}", start, fwd=62, out=-6)
    a.key_bone("head", start, pitch=a.p["head_pitch"] + 10, yaw=0, roll=0)
    fr = start; k = 0
    while fr < start + n:
        s = "L" if k % 2 else "R"
        a.key_bone(f"arm.{s}", fr, fwd=62 - 3 * intensity, out=-6); a.key_bone(f"arm.{s}", fr + 2, fwd=62, out=-6)
        fr += max(3, int(a.fps * 0.12 / intensity)); k += 1
    return start + n


def wipe_table(a, start, duration=2.5, hand="R", **_):
    n = a.f(duration); fr = start
    a.key_bone("spine", start + a.f(0.3), pitch=a.p["posture_pitch"] + 22, roll=0, yaw=0)
    k = 0
    while fr < start + n:
        a.key_bone(f"arm.{hand}", fr, fwd=58, out=18); a.key_bone(f"arm.{hand}", fr + a.f(0.25), fwd=66, out=-4); fr += a.f(0.5); k += 1
    a.key_bone("spine", start + n + a.f(0.4), pitch=a.p["posture_pitch"], roll=0, yaw=0); a.key_bone(f"arm.{hand}", start + n + a.f(0.4), fwd=0, out=a.p["arm_rest_out"])
    return start + n + a.f(0.4)


def stir_pot(a, start, duration=2.5, hand="R", **_):
    n = a.f(duration); fr = start; t = 0
    while fr < start + n:
        a.key_bone(f"arm.{hand}", fr, fwd=55 + 6 * math.sin(t), out=6 * math.cos(t), twist=0); fr += 3; t += 0.9
    return start + n


def count_money(a, start, duration=2.0, **_):
    n = a.f(duration)
    a.key_bone("arm.L", start, fwd=58, out=-10); a.key_bone("head", start, pitch=a.p["head_pitch"] + 16, yaw=0, roll=0)
    fr = start; k = 0
    while fr < start + n:
        a.key_bone("arm.R", fr, fwd=56, out=-12); a.key_bone("arm.R", fr + a.f(0.15), fwd=60, out=-4); fr += a.f(0.35); k += 1
    return start + n


def eat(a, start, duration=2.5, hand="R", **_):
    n = a.f(duration); fr = start
    while fr < start + n:
        a.key_bone(f"arm.{hand}", fr, fwd=40, out=4); a.key_bone(f"arm.{hand}", fr + a.f(0.4), fwd=112, out=-24)
        face.set_mouth(a.rig, fr + a.f(0.4), "viseme:D"); face.set_mouth(a.rig, fr + a.f(0.55), "viseme:A")
        for j in range(3): face.set_mouth(a.rig, fr + a.f(0.7 + 0.2 * j), "viseme:B" if j % 2 == 0 else "viseme:A")
        a.key_bone(f"arm.{hand}", fr + a.f(0.7), fwd=40, out=4); fr += a.f(1.4)
    face.set_mouth(a.rig, start + n, "expr:" + face.expression_at(a.rig, start + n))
    return start + n


def sleep(a, start, duration=3.0, seated_=True, **_):
    n = a.f(duration)
    face.set_expression(a.rig, start, "neutral", blink=True); face.set_mouth(a.rig, start, "viseme:X")
    a.key_bone("head", start + a.f(1.0), pitch=a.p["head_pitch"] + 26, roll=12, yaw=0)
    fr = start + a.f(1.0)
    while fr < start + n:
        a.key_bone("spine", fr, pitch=a.p["posture_pitch"] + 6, roll=0, yaw=0); a.key_bone("spine", fr + a.f(1.6), pitch=a.p["posture_pitch"] + 8, roll=0, yaw=0); fr += a.f(3.2)
    return start + n


def _wrap(fn):
    def run(a, start, **kw):
        a.start_motion(start)
        try: return fn(a, start, **kw)
        finally: a._ms = None
    run.__doc__ = fn.__doc__; run.__name__ = fn.__name__
    return run


REGISTRY = {k: _wrap(v) for k, v in dict(
    rest=rest, idle=idle, walk=walk, run=run, turn=turn, sit_down=sit_down, seated=seated, stand_up=stand_up,
    look=look, look_at=look_at, nod=nod, shake_head=shake_head, wave=wave, point=point, talk=talk, listen=listen,
    reach=reach, carry_pose=carry_pose, release_arms=release_arms, hug=hug, comfort_shoulder=comfort_shoulder,
    celebrate=celebrate, dejected=dejected, recover=recover, think=think, exhausted=exhausted, cry=cry, laugh=laugh,
    fidget=fidget, cross_arms=cross_arms, type_laptop=type_laptop, wipe_table=wipe_table, stir_pot=stir_pot,
    count_money=count_money, eat=eat, sleep=sleep).items()}
