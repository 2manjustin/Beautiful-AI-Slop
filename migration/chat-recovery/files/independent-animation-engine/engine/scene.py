"""Scene assembly from a machine-readable scene definition (schema: configs/scene.schema.json).
Runs inside Blender. Everything is rebuilt from versioned assets + the JSON file, so a scene
is fully reproducible and any single decision (camera, expression, motion) can be edited
and re-rendered without touching the rest.
"""
import bpy, json, os, math
from mathutils import Vector, Matrix
from . import assets, motion, face, camera, lighting, util as U

R = math.radians


class Scene:
    def __init__(self, spec, root):
        self.spec = spec; self.root = root; self.actors = {}; self.props = {}; self.cams = []
        self.sc = bpy.context.scene

    # -------------------------------------------------------------- setup
    def build(self):
        s = self.spec; sc = self.sc
        self.Q = lighting.quality(s.get("quality", "preview"), self.root, s.get("orientation", "horizontal"))
        sc.render.fps = s.get("fps", 24)
        self.n_frames = int(round(s["duration_s"] * sc.render.fps))
        sc.frame_start = 1; sc.frame_end = self.n_frames
        env = s.get("environment")
        self.layout = {"marks": {}, "surfaces": {}}
        if env:
            ed = os.path.join(self.root, "assets", "environments", env)
            assets.append_collection(os.path.join(ed, f"{env}.blend"), f"ENV_{env}")
            self.layout = json.load(open(os.path.join(ed, "layout.json")))
        # "wild walls": set pieces pulled for this scene's cameras (e.g. the front booth when shooting across the table)
        for pre in s.get("hide_set_pieces", []):
            for ob in bpy.data.objects:
                if ob.name.startswith(pre): ob.hide_render = True; ob.hide_viewport = True
        tgt = s.get("lighting_target", self.layout.get("lighting_target", [0, 0, 1]))
        lighting.apply(s.get("lighting", "warm_restaurant"), self.root, target=tgt)
        lighting.tune(self.Q)
        for c in s["characters"]:
            rig, body, coll = assets.load_character(c["id"], self.root)
            a = motion.Actor(rig, self.root, c.get("profile_override"))
            self.actors[c["id"]] = a
            self._place(a, c)
        for p in s.get("props", []): self._add_prop(p)
        return self

    def _mark(self, name):
        if isinstance(name, dict): return name
        return self.layout["marks"][name]

    def _place(self, a, c):
        m = self._mark(c["mark"]) if "mark" in c else {"pos": c.get("pos", [0, 0]), "heading": c.get("heading", 0)}
        pos = list(m["pos"]); off = c.get("offset", [0, 0])
        a.key_world(1, loc=(pos[0] + off[0], pos[1] + off[1], 0.0), heading=c.get("heading", m.get("heading", 0)))
        motion.rest(a, 1)
        sp = c.get("start_pose", "stand")
        if sp == "seated":
            motion.seated(a, 1, seat_height=m.get("seat_height", 0.45) + a.rig["dim_leg_d"] / 2, back=m.get("back", 0.0))
        face.set_face(a.rig, 1, c.get("expression", "neutral"))
        face.set_gaze(a.rig, 1, 0, 0)

    def _add_prop(self, p):
        """p: {id, instance, at: surface|mark|[x,y,z], offset, rot_deg}"""
        name = p.get("instance", p["id"])
        coll = assets.append_collection(os.path.join(self.root, "assets", "props", "props.blend"), "PROP_" + p["id"])
        coll.name = "PROP_" + name
        anchor = bpy.data.objects.new("prop_" + name, None); self.sc.collection.objects.link(anchor)
        for ob in list(coll.objects):
            if ob.parent is None: ob.parent = anchor
        at = p.get("at", [0, 0, 0])
        if isinstance(at, str):
            at = self.layout["surfaces"].get(at) or (self.layout["marks"][at]["pos"] + [0])
        off = p.get("offset", [0, 0, 0])
        anchor.location = Vector(at) + Vector(off); anchor.rotation_euler = [R(v) for v in p.get("rot_deg", [0, 0, 0])]
        self.props[name] = anchor

    # -------------------------------------------------------------- performance timeline
    def frame(self, t): return 1 + int(round(t * self.sc.render.fps))

    def perform(self):
        cursor = {cid: 1 for cid in self.actors}
        for ev in self.spec.get("performance", []):
            cid = ev.get("char"); a = self.actors.get(cid)
            fr = self.frame(ev["t"]) if "t" in ev else cursor.get(cid, 1)
            if "face" in ev:
                face.set_face(a.rig, fr, ev["face"]);  continue
            if "expression" in ev:
                face.set_expression(a.rig, fr, ev["expression"]); continue
            if "mouth" in ev:
                face.set_mouth(a.rig, fr, ev["mouth"]); continue
            if "gaze" in ev:
                face.set_gaze(a.rig, fr, *ev["gaze"]); continue
            if "attach" in ev:
                self._attach(ev, fr); continue
            m = ev["motion"]; params = dict(ev.get("params", {}))
            for k in ("target", "other", "face"):
                if isinstance(params.get(k), str) and params[k] in self.actors: params[k] = self.actors[params[k]]
                elif isinstance(params.get(k), str) and params[k] in self.layout.get("surfaces", {}): params[k] = self.layout["surfaces"][params[k]]
            if m in ("walk", "run") and isinstance(params.get("to"), str):
                params["to"] = self._mark(params["to"])["pos"]
            if m == "sit_down" and "mark" in params:
                mk = self._mark(params.pop("mark")); params.setdefault("seat_height", mk.get("seat_height", 0.45) + a.rig["dim_leg_d"] / 2)
            end = motion.REGISTRY[m](a, fr, **params)
            cursor[cid] = max(cursor.get(cid, 1), end or fr)
        # automatic idle life for anyone not explicitly animated through to the end + blinks everywhere
        for cid, a in self.actors.items():
            if self.spec.get("auto_blink", True): motion.auto_blink(a, 1, self.n_frames)

    def _attach(self, ev, fr):
        """Rigid prop hand-off with no pops: the prop's world transform is evaluated at the switch frame and preserved.
        ev: {attach: prop, char: CHAR_xx, bone: hand.R, grip_char: [x,y,z] (optional snap position in character space)}
            {attach: prop, release: true, settle_to: surface|[x,y,z]}"""
        prop = self.props[ev["attach"]]; sc = self.sc
        sc.frame_set(fr); W = prop.matrix_world.copy(); base = prop.matrix_basis.copy()
        for con in prop.constraints:   # switch previous holders off at this frame
            con.influence = 1.0 if con.influence > 0.5 else 0.0
            con.keyframe_insert("influence", frame=fr - 1); con.influence = 0.0; con.keyframe_insert("influence", frame=fr)
        if ev.get("release"):
            hold = bpy.data.objects.new(f"{prop.name}_rest{fr}", None); sc.collection.objects.link(hold)
            hold.matrix_world = Matrix.Identity(4)
            target = W.copy()
            con = prop.constraints.new('CHILD_OF'); con.target = hold
            con.inverse_matrix = Matrix.Identity(4)
            # Child Of: world = hold @ inverse @ base; with hold = W @ base^-1 and inverse = I  => world = W
            hold.matrix_world = W @ base.inverted(); hold.keyframe_insert("location", frame=fr); hold.keyframe_insert("rotation_euler", frame=fr)
            if "settle_to" in ev:
                st = ev["settle_to"]; st = self.layout["surfaces"].get(st, st) if isinstance(st, str) else st
                W2 = W.copy(); W2.translation = Vector(st) + Vector(ev.get("offset", (0, 0, 0)))
                hold.matrix_world = W2 @ base.inverted(); hold.keyframe_insert("location", frame=fr + ev.get("settle_frames", 6))
                hold.rotation_euler = hold.rotation_euler; hold.keyframe_insert("rotation_euler", frame=fr + ev.get("settle_frames", 6))
        else:
            a = self.actors[ev["char"]]; rig = a.rig; bone = ev.get("bone", "hand.R")
            if "grip_char" in ev:   # snap to a position in character space
                W = rig.matrix_world @ Matrix.Translation(Vector(ev["grip_char"])) @ Matrix.Rotation(R(ev.get("grip_yaw", 0)), 4, 'Z')
            Bw = rig.matrix_world @ rig.pose.bones[bone].matrix
            con = prop.constraints.new('CHILD_OF'); con.target = rig; con.subtarget = bone
            con.inverse_matrix = Bw.inverted() @ W @ base.inverted()
        con.influence = 0.0; con.keyframe_insert("influence", frame=max(0, fr - 1)); con.influence = 1.0; con.keyframe_insert("influence", frame=fr)
        for c2 in prop.constraints:
            if c2.id_data.animation_data and c2.id_data.animation_data.action:
                for fc in c2.id_data.animation_data.action.fcurves:
                    if "influence" in fc.data_path:
                        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

    # -------------------------------------------------------------- dialogue / lip sync
    def lipsync(self, viseme_file):
        """viseme_file: JSON {lines: [{char, t0, visemes: [[t, 'A'..'X'], ...], expression_after}]} from pipeline/audio.py"""
        if not viseme_file or not os.path.exists(viseme_file): return
        data = json.load(open(viseme_file))
        for ln in data["lines"]:
            a = self.actors[ln["char"]]
            for t, v in ln["visemes"]:
                face.set_mouth(a.rig, self.frame(ln["t0"] + t), "viseme:" + v)
            end = self.frame(ln["t0"] + ln["duration"]) + 1
            face.set_mouth(a.rig, end, "expr:" + (ln.get("expression_after") or face.expression_at(a.rig, end)))

    # -------------------------------------------------------------- cameras
    def cameras(self):
        """One camera object per shot; timeline markers switch the active camera (single render pass)."""
        sc = self.sc
        for i, sh in enumerate(self.spec["shots"]):
            f0 = self.frame(sh["start_s"]); f1 = self.frame(sh["end_s"]) - 1
            presets = json.load(open(os.path.join(self.root, "cameras", "presets.json")))["presets"]
            cspec = dict(presets.get(sh["camera"].get("preset"), {})); cspec.update(sh["camera"])
            cspec.setdefault("_bounds", self.layout.get("camera_bounds"))
            cam = camera.build(sc, cspec, f0, f1, name=f"CAM_{sh['id']}")
            mk = sc.timeline_markers.new(f"shot_{sh['id']}", frame=f0); mk.camera = cam
            self.cams.append((sh, cam, f0, f1))
        sc.camera = self.cams[0][1]
        sc.frame_set(1)
