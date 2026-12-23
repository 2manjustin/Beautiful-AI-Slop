"""build_scene.py SHOT.json OUT_FOLDER [--search-hands]   builds one shot from a short text file. It never renders.

 -> OUT/<shot>.blend, OUT/<shot>_faces/<PERSON>/face_0001.png ... (keep this folder beside the file), OUT/<shot>.json (report)

The shot is checked with check_scene.py straight away: exit code 0 = built and passed, 1 = built but a check failed,
2 = a mistake in the text file (nothing is written).
--search-hands only looks for a resting pose in which no hand breaks through its white cuff (about 40 seconds a hand),
keeps it in resting_hands.json beside this program and stops. A stopped search goes on where it was. Build again afterwards.

The format is explained in README.md, examples are in examples/. For a special moment write your own function and name it
in the file: "code": "my_moment.py" with  def special(S): ...  It is called after the normal movements and before the camera."""
import importlib.util
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
import moves as MV  # noqa: E402
from moves import Mistake  # noqa: E402

KEYS = dict(
    shot={"shot", "note", "seconds", "fps", "size", "place", "people", "props", "camera", "light", "moves", "lines", "code"},
    place={"room", "mood", "focus", "night_outside"}, people={"who", "at", "turn", "shift", "pose", "pose_values", "mood", "life", "side"},
    props={"what", "name", "at", "on_table", "turn", "size", "values"}, light={"recipe", "strength", "on"},
    lines={"who", "at", "text", "words", "mouth", "wav", "stress"})
POSES = ("arms_on_table", "stand", "sit", "arms_crossed", "hands_on_hips", "think", "lean")
LID = (.68, 1.0, 1.0, 1.0, .42)        # blink over 5 frames, move_kit.Actor.LID


def known(part, given, where):
    wrong = set(given) - KEYS[part]
    if wrong:
        raise Mistake(f"{where}: unknown {sorted(wrong)}. Possible: {', '.join(sorted(KEYS[part]))}")


def need(d, key, where):
    if key not in d:
        raise Mistake(f"{where}: {key!r} is missing")
    return d[key]


def read(path):
    """reads the text file and finds the mistakes that need no Blender"""
    try:
        J = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise Mistake(f"no such file: {path}")
    except json.JSONDecodeError as e:
        raise Mistake(f"{path}: not readable at line {e.lineno}, column {e.colno}: {e.msg}")
    known("shot", J, "shot")
    for key in ("shot", "seconds", "place", "people", "camera"):
        need(J, key, "shot")
    if not .5 <= J["seconds"] <= 20:
        raise Mistake(f"seconds is {J['seconds']}, possible is .5 to 20")
    known("place", J["place"], "place")
    room = J["place"].get("room", "restaurant")
    if room not in kit.ROOMS:
        raise Mistake(f"place: room {room!r} is not known. Known: {', '.join(kit.ROOMS)}")
    mood = J["place"].get("mood", "evening")
    if mood not in kit.ROOMS[room]["moods"]:
        raise Mistake(f"place: {room} has no mood {mood!r}. Possible: {', '.join(kit.ROOMS[room]['moods'])}")
    known("light", J.get("light", {}), "light")
    names = []
    for p in J["people"]:
        known("people", p, "people")
        names.append(need(p, "who", "people"))
        need(p, "at", names[-1])
        if p.get("pose", "stand") not in POSES:
            raise Mistake(f"{names[-1]}: pose {p['pose']!r} is not known. Known: {', '.join(POSES)}")
    if len(set(names)) < len(names):
        raise Mistake("the same person is in the shot twice")
    props = []
    for p in J.get("props", []):
        known("props", p, "props")
        props.append(p.get("name") or need(p, "what", "props"))
        need(p, "at", props[-1])
    J["moves"] = J.get("moves", [])
    J["lines"] = J.get("lines", [])
    for i, m in enumerate(J["moves"]):
        where = f"move {i + 1} ({m.get('move')})"
        given = {k: v for k, v in m.items() if k not in ("who", "move", "at", "note")}
        if need(m, "who", where) not in names:
            raise Mistake(f"{where}: {m['who']!r} is not in the shot")
        if not 0 <= need(m, "at", where) < J["seconds"]:
            raise Mistake(f"{where}: at {m['at']} s is outside of the shot")
        m["values"] = MV.values_for(MV.MOVES, need(m, "move", where), given, where)
        to = m["values"].get("to")
        if m["move"] in ("look_at", "point", "turn_body") and isinstance(to, str) and to not in (*names, *props, "camera", "front"):
            raise Mistake(f"{where}: {to!r} is not a person or prop of this shot")
    c = dict(J["camera"])
    J["camera_kind"] = c.pop("kind", None)
    c.pop("note", None)
    if J["camera_kind"] is None:
        raise Mistake("camera: \"kind\" is missing")
    J["camera_values"] = MV.values_for(MV.CAMERAS, J["camera_kind"], c, "camera")
    who = J["camera_values"].get("who")
    for w in who if isinstance(who, list) else [who] if who else []:
        if w not in names:
            raise Mistake(f"camera: {w!r} is not in the shot")
    for i, q in enumerate(J["lines"]):
        where = f"line {i + 1}"
        known("lines", q, where)
        if need(q, "who", where) not in names:
            raise Mistake(f"{where}: {q['who']!r} is not in the shot")
        if not any(k in q for k in ("mouth", "words", "text")):
            raise Mistake(f"{where}: give \"mouth\", \"words\" or \"text\"")
        times = [float(m[0]) for m in q.get("mouth", [])] + [float(w[2]) for w in q.get("words", [])]
        if times and q.get("at", 0) + max(times) > J["seconds"]:
            raise Mistake(f"{where} of {q['who']} runs until {q.get('at', 0) + max(times):.2f} s, the shot ends at {J['seconds']} s")
        if any(b < a for a, b in zip(times, times[1:])):
            raise Mistake(f"{where} of {q['who']}: the times do not go forward")
    return J


class Person:
    def __init__(self, name, fig, spec):
        self.name, self.fig, self.spec = name, fig, spec
        self.side = spec.get("side", "R")
        self.moods = [(-1.0, spec.get("mood", "deadpan"))]
        self.mouths, self.stress, self.actor = [], [], None
        self.seated = self.at_table = self.in_booth = False


class Shot:
    """everything a movement, a camera or your own code may need"""

    def __init__(self, J, out):
        self.J, self.out = J, Path(out).resolve()
        self.name, self.seconds, self.fps = J["shot"], float(J["seconds"]), int(J.get("fps", 24))
        self.frames = round(self.seconds * self.fps)
        self.size = tuple(J.get("size", (1080, 1920)))
        self.K = kit.load(self.out)
        import mathutils
        self.V = lambda *a: mathutils.Vector(a)
        self.unseen, self.people, self.props, self.notes = [], {}, {}, []
        C4 = self.K.C4
        self.moods = {*C4.CF.MOODS, *C4.MOODS, *C4.LEO, *self.K.M.EX}

    # ---- places
    def mark(self, m):
        if isinstance(m, str):
            if m not in self.room["marks"]:
                raise Mistake(f"no place called {m!r}. Known: {', '.join(sorted(self.room['marks']))}")
            return dict(self.room["marks"][m])
        if not isinstance(m, (list, tuple)) or len(m) < 2:
            raise Mistake(f"a place is a name of the room or [x, y], not {m!r}")
        return dict(pos=tuple(m), rot=0, seated=False)

    def target(self, to):
        if to in ("camera", "front"):
            return to
        if isinstance(to, str):
            thing = self.people.get(to) or self.props.get(to)
            if thing is None:
                raise Mistake(f"{to!r} is not a person or prop of this shot")
            return thing.fig if isinstance(thing, Person) else thing
        if not isinstance(to, (list, tuple)) or len(to) != 3:
            raise Mistake(f"a target is a name, \"camera\", \"front\" or [x, y, z], not {to!r}")
        return self.V(*to)

    def face(self, who):
        f = self.people[who].fig
        return self.K.M.wm(f.head) @ self.V(0, -f.hd / 2, f.CH + f.hh * .5)

    def front(self, who):
        """the direction the body of a person looks"""
        d = self.people[who].fig.root.matrix_world.to_3x3() @ self.V(0, -1, 0)
        d.z = 0
        return d.normalized()

    def turned(self, v, degrees):
        from mathutils import Matrix
        return Matrix.Rotation(math.radians(degrees), 3, "Z") @ v

    def tip_up(self, p, q, degrees):
        """a resting hand (rotation in the room) with the fingers lifted by some degrees"""
        from mathutils import Quaternion
        fingers = q @ self.V(0, 0, -1)
        return Quaternion(fingers.cross(self.V(0, 0, 1)).normalized(), math.radians(degrees)) @ q

    def camera_place(self, t):
        return self.V(*self.path(t)[0])

    # ---- building
    def stage(self, search):
        K, J = self.K, self.J
        self.cam, self.aim = K.env.start(self.size)
        sc = self.scene = K.bpy.context.scene
        place = J["place"]
        self.room_name, mood = place.get("room", "restaurant"), place.get("mood", "evening")
        self.rule = kit.ROOMS[self.room_name]
        focus = place.get("focus", J["people"][0]["at"])
        if self.room_name in ("booth_two", "street") and "focus" not in place:
            focus = dict(booth_two=(10.5, .8), street=(-6.7, -9.5))[self.room_name]       # places/stage.py
        focus = focus if isinstance(focus, str) else tuple(focus)
        self.room = kit.room(K, self.room_name, mood, focus, place.get("night_outside", mood == "evening"))
        self.table = self.room["tables"][self.rule["table"]]["obj"] if self.rule["table"] else None
        self.table_z = K.A.table_z(self.table) if self.table else self.rule["surface"]
        for spec in J["people"]:
            self.people[spec["who"]] = self.seat(spec, search)
        for p in J.get("props", []):
            self.props[p.get("name") or p["what"]] = self.prop(p)
        K.M.begin()
        K.A.upd()
        for p in self.people.values():
            p.actor = K.M.actor(p.fig)
            p.actor.life = p.spec.get("life", 1.0)
            self.elbow_sides(p)
            if p.at_table:
                for s in "LR":
                    p.actor.hands[s][0][1]["rests"] = True
            else:
                self.hang_on_body(p)
        values = dict(J["camera_values"])
        self.fstop = values["fstop"]
        self.path = MV.CAMERAS[J["camera_kind"]]["fn"](self, **values)
        self.cam.data.shift_y = 0
        self.focus = K.bpy.data.objects.new("focus", None)
        sc.collection.objects.link(self.focus)
        self.key_camera()

    def seat(self, spec, search):
        A, who = self.K.A, spec["who"]
        p = Person(who, kit.person(self.K, who), spec)
        if p.moods[0][1] not in self.moods:
            raise Mistake(f"{who}: mood {p.moods[0][1]!r} is not known. Known: {', '.join(sorted(self.moods))}")
        m = self.mark(spec["at"])
        x, y = spec.get("shift", (0, 0))
        m.update(pos=(m["pos"][0] + x, m["pos"][1] + y, *m["pos"][2:]), rot=m["rot"] + spec.get("turn", 0))
        p.seated = bool(m.get("seated"))
        near = str(spec["at"]).startswith(self.rule["near"])
        pose = spec.get("pose", "arms_on_table" if p.seated and near else "sit" if p.seated else "stand")
        p.in_booth = near and p.seated
        p.at_table = pose in ("arms_on_table", "lean") and near
        if pose == "arms_on_table" and not near:
            raise Mistake(f"{who}: arms_on_table works only at places that start with "
                          f"{' or '.join(self.rule['near']) or '(none in this room)'}")
        table = self.table if near and (p.seated or p.at_table) else None
        A.place(p.fig, m, table=table)
        A.pose(p.fig, pose, table=table, **spec.get("pose_values", {}))
        if p.at_table:
            self.rest(p, m, pose, search)
        if p.seated and near:
            for leg in p.fig.legs.values():        # they are under the table and must not poke into the picture (shot_template.py)
                for o in [leg, *leg.children_recursive]:
                    o.visible_camera = False
        return p

    def rest(self, p, m, pose, search):
        """known resting poses of the hands, so that the white cuffs stay whole. They are kept as seen from the person (turn and
        place of the seat taken out, height over the table), so one search per person and pose is enough for every seat of that table height"""
        from mathutils import Quaternion
        RH, A = self.K.RH, self.K.A
        file = HERE / "resting_hands.json"
        book = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
        key = f"{p.fig.cid} {pose} {json.dumps(p.spec.get('pose_values', {}), sort_keys=True)}"
        here = self.V(*m["pos"][:2], self.table_z)
        turn = Quaternion((0, 0, 1), math.radians(m["rot"]))
        for s, out in (("R", 1), ("L", -1)):
            q = book.get(key, {}).get(s)
            if q is None and search:
                q = RH.rest(A, p.fig, s, self.table_z, out=out)
                q = dict(q, W=turn.inverted() @ (q["W"] - here), Q=turn.inverted() @ q["Q"])
                q = {k: v if k == "k" else [round(float(x), 5) for x in v] for k, v in q.items()}
                book.setdefault(key, {})[s] = q
                file.write_text(json.dumps(book, indent=1) + "\n", encoding="utf-8")
            if q:
                RH.put(A, p.fig, s, dict(W=here + turn @ self.V(*q["W"]), Q=turn @ Quaternion(q["Q"]), p=self.V(*q["p"]), k=q["k"]))
            elif p.fig.cid == "TEEN":
                through = RH.cuff_out(p.fig, s)
                if through > .02:
                    self.notes.append(f"{p.name}: the {s} hand comes {through:.2f} through its white cuff. Run once with --search-hands")
            else:
                self.notes.append(f"{p.name}: resting pose of hand {s} not searched, look at the cuff (or run once with --search-hands)")

    def prop(self, p):
        K, what, values = self.K, p["what"], p.get("values", {})
        name = p.get("name") or what
        if what == "physics_book":
            o = K.C4.physics_book(name, **values)
        elif what in K.P.REG:
            o = K.P.get(what, id=name, **values)
        else:
            raise Mistake(f"prop {what!r} is not known. Known: physics_book, {', '.join(sorted(K.P.REG))}")
        z = self.table_z + .002 if p.get("on_table", True) else 0
        o.location = (*p["at"][:2], p["at"][2] if len(p["at"]) > 2 else z)
        o.rotation_euler.z = math.radians(p.get("turn", 0))
        if "size" in p:
            o.scale = (p["size"],) * 3
        return o

    def elbow_sides(self, p):
        """the engine starts with "elbow points along the upper arm". On the way to another pose that can throw the elbow over
        (measured: 54 degrees in one frame). The direction straight away from the line shoulder - hand is stable"""
        M, f = self.K.M, p.fig
        for s in "LR":
            shoulder, elbow, wrist = (M.wm(o).translation for o in (f.arms[s], f.elbows[s], f.props["hand" + s]))
            line = (wrist - shoulder).normalized()
            off = (elbow - shoulder) - line * (elbow - shoulder).dot(line)
            if off.length > .03:
                p.actor.hands[s][0][1]["pole"] = (M.rot(M.wm(f.torso)).inverted() @ off).normalized()

    def hang_on_body(self, p):
        """hands that do not rest on the table belong to the body and go along when it leans or walks"""
        from mathutils import Vector
        M, f = self.K.M, p.fig
        T = M.wm(f.torso)
        for s in "LR":
            t0, h, d, e = p.actor.hands[s][0]
            q = M.rot(T).to_quaternion().inverted() @ h["Q"]
            p.actor.hands[s][0] = (t0, dict(TW=T.inverted() @ Vector(h["W"]), Q=q, pole=h["pole"], kind=h["kind"]), d, e)

    # ---- acting
    def act(self):
        J = self.J
        for i, m in enumerate(J["moves"]):
            p, rule = self.people[m["who"]], MV.MOVES[m["move"]]
            for n in rule["needs"]:
                ok = dict(table=p.at_table, standing=not p.seated).get(n, p.seated and not p.in_booth)
                if not ok:
                    raise Mistake(f"move {i + 1} ({m['move']}): {p.name} must have: {n}")
            rule["fn"](self, p, m["at"], **m["values"])
        for q in J["lines"]:
            self.speak(self.people[q["who"]], q)
        if J.get("code"):
            file = Path(J["_folder"]) / J["code"]
            spec = importlib.util.spec_from_file_location("special_moment", file)
            own = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(own)
            own.special(self)
            self.notes.append(f"own code was used: {J['code']}")

    def speak(self, p, q):
        """mouth from shapes with times ("mouth"), word times ("words"), or only the text (estimated)"""
        at = q.get("at", 0)
        if "mouth" in q:
            good = set(self.K.C4.CF.VISEMES) | {None}
            wrong = {s for _, s in q["mouth"]} - good
            if wrong:
                raise Mistake(f"line of {p.name}: unknown mouth shapes {sorted(wrong)}. Known: {', '.join(sorted(good - {None}))}")
            p.mouths.append([(at + t, s) for t, s in q["mouth"]] + ([(at + q["mouth"][-1][0] + .15, None)] if q["mouth"][-1][1] else []))
        elif q.get("wav"):
            self.K.M.talk(p.fig, wav=str(Path(self.J["_folder"]) / q["wav"]), text=q.get("text"), t0=at)
        elif "words" in q:
            self.K.M.talk(p.fig, words=[tuple(w) for w in q["words"]], t0=at)
        else:
            self.K.M.talk(p.fig, text=q["text"], t0=at)
            end = p.actor.talks[-1].end
            self.notes.append(f"{p.name}: mouth for \"{q['text'][:40]}\" is only ESTIMATED from the text, until {end:.2f} s")
            if end > self.seconds:
                raise Mistake(f"line of {p.name}: \"{q['text'][:40]}\" needs until {end:.2f} s, the shot ends at {self.seconds} s")
        p.stress += [at + t for t in q.get("stress", [])]

    def face_now(self, p, t):
        """(mood, mouth, lid, gaze, brows) of this moment"""
        a = p.actor
        mood = [m for t0, m in sorted(p.moods, key=lambda x: x[0]) if t0 <= t + 1e-6][-1]
        shape = None
        for line in p.mouths:
            if line[0][0] - .001 <= t:
                shape = next(s for t0, s in reversed(line) if t0 <= t + .001) or shape
        o, w, on, loud = a.v
        if shape is None and on > .3:
            shape = (round(o * on * 20) / 20, round(w * 10) / 10, 0)
        lid = max([LID[int((t - b) * 24 + .01)] for b in a.blinks if -.01 <= (t - b) * 24 < 4.98] or [0.0])
        gaze = tuple(round(g * 2) / 2 + 0.0 for g in a.gaze)
        return mood, shape, lid, gaze, round(a.now["browup"] * 2) / 2 + 0.0

    def film(self):
        """plays the time line and writes one key per frame"""
        K, sc = self.K, self.scene
        M, C4 = K.M, K.C4
        kind_changes = lambda a, s: [(x[1]["kind"], y[1]["kind"]) for x, y in zip(a.hands[s], a.hands[s][1:]) if x[1]["kind"] != y[1]["kind"]]
        for p in self.people.values():
            a = p.actor
            for s in "LR":
                for x, y in kind_changes(a, s):
                    if "point" not in (x, y):              # the pointing hand is switched in the middle of the move, as in act_kit.blend
                        M.morph_hands(p.fig, s, x, y)
            if a.auto:                                      # natural blinks, as in move_kit.bake
                import random
                g = random.Random(a.seed)
                t = g.uniform(.5, 2.4)
                while t < self.seconds - .2:
                    if all(abs(t - b) > 1.1 for b in a.blinks):
                        a.blinks.append(t)
                    t += g.uniform(2.2, 4.6)
            for t in p.stress:                              # a small nod on every stressed word (motion_template.nod)
                a.adds.append(("pitch", t - .05, t + .6, stress_nod))
        used = {n: [] for n in self.people}
        pictures = {}
        for i in range(self.frames):
            t, f = i / self.fps, i + 1
            eye, look, lens = self.path(t)
            self.cam.location, self.aim.location = eye, look
            self.focus.location = look
            sc.frame_current = f
            for p in self.people.values():
                a = p.actor
                a.body(t)
                if any(a.T["leg" + s].k for s in "LR") or a.walks:
                    M._knees(p.fig)
                self.lift_elbows(p)
                for s in "LR":
                    a.sethand(s, t)
                    self.one_hand(p, s, t)
                K.A.key(p.fig, f)
                state = self.face_now(p, t)
                key = (p.name, *state)
                if key not in pictures:
                    pictures[key] = self.paint(p, *state)
                used[p.name].append(pictures[key])
            self.key_focus(t, f)
        for p in self.people.values():
            self.film_the_face(p, used[p.name])
            short = max(p.actor.miss.values())
            if short > .05:
                self.notes.append(f"{p.name}: an arm is {short:.2f} too short for its goal at the worst moment")
        sc.frame_start, sc.frame_end, sc.render.fps = 1, self.frames, self.fps
        self.tidy_keys()
        K.FE.bake([p.fig for p in self.people.values()], 1, self.frames)      # sleeves and knees: drivers become plain keys
        self.pictures = len(pictures)
        r = sc.render
        r.use_motion_blur, r.motion_blur_shutter, r.motion_blur_position = True, .4, "CENTER"
        self.light()
        self.tell_checker()

    def lift_elbows(self, p):
        """when the body leans over resting hands, the elbows go outwards and up; otherwise the sleeves sink into the table"""
        lean = math.degrees(p.fig.torso.rotation_euler.x - p.actor.t0.x)
        for s, sx in (("R", 1), ("L", -1)):
            for _, pose, _, _ in p.actor.hands[s]:
                if pose.get("rests"):
                    first = pose.setdefault("pole0", pose["pole"].normalized())
                    k = max(0.0, min(10.0, lean)) * .1
                    pose["pole"] = first + self.V(sx * .9, 0, .9) * k

    def one_hand(self, p, s, t):
        """if the engine asks for an in-between hand that does not exist (pointing), one of the two real hands is shown"""
        hands = p.fig.hands[s]
        if any(not o.hide_render for o in hands.values()):
            return
        keys = [k for k in p.actor.hands[s] if k[0] <= t]
        (t0, new, d, _), old = keys[-1], keys[-2][1]
        p.fig.set_hand(s, (new if (t - t0) / d > .5 else old)["kind"])

    def paint(self, p, mood, shape, lid, gaze, brows):
        C4, f = self.K.C4, p.fig
        C4.show(f, mood, shape, lid=lid, gaze=gaze, browup=brows)
        o = f.faces[("shown", False)][0]
        node = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        return self.K.bpy.path.abspath(node.image.filepath)

    def film_the_face(self, p, used):
        """one face object for the whole shot, only its picture changes (motion_template.film_the_face)"""
        folder = self.out / f"{self.name}_faces" / p.fig.name
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        for i, file in enumerate(used, 1):
            shutil.copyfile(file, folder / f"face_{i:04d}.png")
        o = p.fig.faces[("shown", False)][0]
        node = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
        im = self.K.bpy.data.images.load(str(folder / "face_0001.png"), check_existing=False)
        im.name, im.source, node.image = f"faceseq_{p.fig.name}", "SEQUENCE", im
        u = node.image_user
        u.frame_duration, u.frame_start, u.frame_offset, u.use_auto_refresh, u.use_cyclic = len(used), 1, 0, True, False
        self.sequences = getattr(self, "sequences", []) + [(im, p.fig.name)]

    # ---- camera, light, file
    def key_camera(self):
        d = self.cam.data.dof
        d.use_dof, d.focus_object, d.aperture_fstop = True, self.focus, self.fstop
        for i in range(self.frames):
            eye, look, lens = self.path(i / self.fps)
            self.cam.location, self.aim.location, self.cam.data.lens = eye, look, lens
            for o in (self.cam, self.aim):
                o.keyframe_insert("location", frame=i + 1)
            self.cam.data.keyframe_insert("lens", frame=i + 1)

    def key_focus(self, t, f):
        who = self.J["camera_values"].get("who") or self.J["people"][0]["who"]
        if hasattr(self.path, "focus"):
            who = self.path.focus(t)
        names = who if isinstance(who, list) else [who]
        eye = self.V(*self.path(t)[0])
        faces = [self.face(n) for n in names]
        self.focus.location = min(faces, key=lambda q: (q - eye).length)
        self.focus.keyframe_insert("location", frame=f)

    def tidy_keys(self):
        """angles never run the long way round; switches switch, everything else is straight from frame to frame (motion_template)"""
        for a in self.K.bpy.data.actions:
            for c in [c for q in a.layers for s in q.strips for b in s.channelbags for c in b.fcurves]:
                last = None
                for k in c.keyframe_points:
                    if "rotation" in c.data_path:
                        y = k.co.y
                        while last is not None and y - last > math.pi:
                            y -= 2 * math.pi
                        while last is not None and y - last < -math.pi:
                            y += 2 * math.pi
                        k.co.y = last = y
                    k.interpolation = "CONSTANT" if "hide" in c.data_path else "LINEAR"

    def light(self):
        """the approved light on the people. Last, because it needs camera and faces as they are in the middle of the shot"""
        K, L = self.K, self.J.get("light", {})
        recipe = L.get("recipe", self.rule["recipe"])
        good = ["street"] if self.room_name == "street" else ["room_rig", *K.PL.RIG]
        if recipe not in good:
            raise Mistake(f"light recipe {recipe!r} is not possible here. Possible: {', '.join(good)}")
        self.scene.frame_set(max(1, self.frames // 2))
        on = L.get("on") or self.J["camera_values"].get("who") or [p for p in self.people]
        faces = [self.face(n) for n in (on if isinstance(on, list) else [on])]
        middle = sum(faces, self.V(0, 0, 0)) / len(faces)
        eyes = [self.V(*self.path(t)[0]) for t in (0, self.seconds / 2, self.seconds)]
        kit.light(K, self.room_name, self.room, eyes[1], middle, recipe, L.get("strength", .9))
        hidden = kit.clear_view(K, self.room_name, self.room, eyes, faces)
        if hidden:
            self.notes.append(f"hidden from the camera because it stood in the way: {', '.join(map(str, hidden))}")
        self.scene.frame_set(1)

    def tell_checker(self):
        """whose face must be seen in which frames; frames of a whip turn are left out"""
        cam = self.J["camera_values"].get("who")
        spans = []
        first = 1
        for a, b in self.unseen:
            spans.append([first, a - 1])
            first = b + 1
        spans.append([first, self.frames])
        spans = [s for s in spans if s[1] >= s[0]]
        if self.J["camera_kind"] == "whip_turn":
            see = {self.people[cam[0]].fig.name: spans[:1], self.people[cam[1]].fig.name: spans[-1:]}
        else:
            names = cam if isinstance(cam, list) else [cam] if cam else list(self.people)
            see = {self.people[n].fig.name: spans for n in names}
        self.scene["must_see"] = json.dumps(see)

    def save(self):
        """pictures are packed; the films of the faces cannot be packed and lie beside the file"""
        bpy = self.K.bpy
        path = self.out / f"{self.name}.blend"
        self.scene["built_from"] = json.dumps({k: v for k, v in self.J.items() if not k.startswith("_")})
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
        for im, name in self.sequences:
            im.filepath = f"//{self.name}_faces/{name}/face_0001.png"
        bpy.ops.wm.save_mainfile(relative_remap=False, compress=True)
        return path


def stress_nod(u):
    """degrees; up in .07 s, then it dies away (motion_template.nod)"""
    t = u * .65
    return 3.5 * (MV.smooth(t / .07) if t < .07 else math.exp(-(t - .07) / .14))


def search_hands(file, out):
    J = read(file)
    J["_folder"] = str(Path(file).resolve().parent)
    Shot(J, out).stage(True)


def build(file, out):
    """-> (Shot, report of the checks)"""
    J = read(file)
    J["_folder"] = str(Path(file).resolve().parent)
    t0 = time.time()
    S = Shot(J, out)
    S.stage(False)
    S.act()
    S.film()
    path = S.save()
    built = time.time() - t0
    import check_scene
    report = check_scene.check()
    report.update(shot=S.name, blend=str(path), frames=S.frames, notes=S.notes, seconds_to_build=round(built, 1),
                  seconds_to_check=round(time.time() - t0 - built, 1), face_pictures=S.pictures, seen_by_a_person=False)
    (S.out / f"{S.name}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return S, report


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(args) != 2:
        sys.exit(__doc__)
    try:
        if "--search-hands" in sys.argv:
            search_hands(*args)
            sys.exit(print("The resting hands are in resting_hands.json. Now build the shot."))
        shot, rep = build(*args)
    except Mistake as e:
        print(f"MISTAKE IN THE SHOT FILE: {e}")
        sys.exit(2)
    for n in shot.notes:
        print("NOTE", n)
    print(f"BUILT {rep['blend']} {rep['frames']} frames, {os.path.getsize(rep['blend']) / 1e6:.1f} MB, "
          f"build {rep['seconds_to_build']} s, check {rep['seconds_to_check']} s. Nobody has seen it yet.")
    sys.exit(0 if rep["ok"] else 1)
