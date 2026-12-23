"""check_scene.py SHOT.blend [--see TEEN,MOM] [--json OUT.json]   tests a finished shot over ALL frames before anything is rendered.

It opens the file, plays every frame on the processor and measures. It never renders and never changes the file.
It prints PASS or FAIL for each check and ends with exit code 0 (all passed) or 1. It works on every scene made with
the figure kit, also on hand-written ones, because it finds the people by the names of their parts.

    elbow_flip      an elbow swings to the other side of the arm from one frame to the next
    jump            a hand, head, elbow, prop or the camera moves in one single frame, before and after it does not
    into_table      a hand, forearm, head or chest is inside a table top
    into_person     a hand, arm, head or chest is inside another person
    into_wall       chest, hips, head, hand or forearm is inside a wall, column, partition or door
    into_seat       the same for chairs, benches and booths. A soft back or cushion may give way as much as in approved shots
    into_thing      the same for every other thing that is not tiny. A hand may close round something it holds
    into_self       a hand is inside the person's own head or chest
    face_in_frame   eyes, nose and mouth are inside the picture
    face_visible    nothing stands in front of a face for longer than a moment, and the face looks towards us

Not tested: whether it looks good, feet on the floor, legs (also in chairs), things under .3 units, things the camera is told not to see,
two things in each other, cuffs, light."""
import json
import math
import re
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CHECKS = ("elbow_flip", "jump", "into_table", "into_person", "into_wall", "into_seat", "into_thing", "into_self", "face_in_frame", "face_visible")
LIMIT = dict(
    elbow=25.0,         # degrees round the line shoulder - hand, per frame, while the hand is still (motion_template.py) ...
    elbow_fast=150.0,   # ... and this much more per room unit the hand travels in that frame (approved shot episode2_s5a: 69 degrees at .48) ...
    elbow_most=100.0,   # ... but never more than this
    elbow_free=.06,     # an arm this straight has no side the elbow could flip to (ep3_motion.jumps)
    jump=.12,           # room units in one frame ...
    alone=2.5,          # ... and this many times more than the frames beside it (ep3_motion.jumps)
    camera_jump=.30, camera_turn=6.0,    # room units, degrees: the same rule for the camera
    table=.03, sleeve=.06, person=.05, self=.06,     # how deep, room units. Resting sleeves press in up to .05 in approved shots
    wall=.05,           # body or hand; sleeves as at the table (.06)
    seat=.08, soft=.26, # hard and soft parts of seats. Approved shot episode4_h1: hips .23 in the soft back of a booth
    thing=.06, thing_sleeve=.12,         # approved shots episode2_s1, episode3_s1: forearms .10 in the thin base of a laptop
    grip=.18, hand_size=1.0,             # a held thing, or one not longer than this, may be so deep in the hand (book .17, timer .16)
    tiny=.30,           # shorter things are not tested
    edge=.02,           # the face stays this far from the picture edge (1 = whole picture)
    seen=.60,           # this part of the face must be free (cam_kit.gate)
    moment=6)           # so many frames in a row a face may be covered, for example by a passing hand
SEE_THROUGH = ("steam", "stm", "dust", "beam", "halo", "spark", "smoke", "focus", "confetti", "glow", "wave", "puff", "flash")
NO_BODY = (*SEE_THROUGH, "flame", "fire", "sky", "water")      # nobody can bump into these
WALLS = r"wall_|column|div|door_|post|k2_(wall|side)|kit_(wall|side|part|front)|front_(wall|low|pil|rev|cap|foot)|bd_(wall|side)"
PARTS = {"_torso_m": "chest", "_pelvis": "hips", "_headm": "head", "hair": "hair"}
SEATS = r"chair|bench|booth_|hero_|cstool|stool|HCH|highchair"
SOFT = r"hero_(back|seat)|bench_(back|seat|cushion)|booth_.*_(back|seat)|.*_(pad|cush)$"


# ------------------------------------------------------------------ measuring tools
def shown(o):
    return o.type == "MESH" and not o.hide_render


def evaluated(o, dg):
    """points (own space of the object) and faces, with modifiers and shape keys"""
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    faces = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear()
    return a.reshape(-1, 3), faces


def surface_points(points, faces, n=500):
    """points spread evenly over the surface: flat sides have hardly any corners of their own"""
    tri = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])
    if not len(tri):
        return points
    a, b, c = (points[tri[:, i]] for i in range(3))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    if area.sum() <= 0:
        return points[:n]
    r = np.random.RandomState(1)
    k = r.choice(len(tri), n, p=area / area.sum())
    u, v = r.rand(n), r.rand(n)
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    return a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None]


def move(points, matrix):
    m = np.array(matrix)
    return points @ m[:3, :3].T + m[:3, 3]


class Solid:
    """a stiff thing: measured once in its own space, then points are brought to it"""

    def __init__(self, o, dg):
        self.o = o
        p, f = evaluated(o, dg)
        self.lo, self.hi = p.min(0), p.max(0)
        volume = sum(float(np.dot(p[q[0]], np.cross(p[q[i]], p[q[i + 1]]))) for q in f for i in range(1, len(q) - 1)) if len(f) < 6000 else 1
        self.tree = BVHTree.FromPolygons(p.tolist(), [q[::-1] for q in f] if volume < 0 else f)
        self.points = surface_points(p, f)

    def world(self):
        return move(self.points, self.o.matrix_world)

    def depth(self, points):
        """how deep the deepest of these room points is inside"""
        m = self.o.matrix_world
        q = move(points, m.inverted_safe())
        q = q[((q > self.lo) & (q < self.hi)).all(1)]
        best = 0.0
        for p in q.tolist():
            near, normal, _, d = self.tree.find_nearest(p)
            if near is None or d <= best:
                continue
            if (Vector(p) - near).dot(normal) < -.35 * d:
                best = d
        return best * m.median_scale

    def through(self, points):
        """how far these room points would have to be pushed to be on one side of a thin thing (wall, seat, shelf, sheet of paper).
        Openings such as doors and windows count as free"""
        k = int((self.hi - self.lo).argmin())
        other = [i for i in range(3) if i != k]
        q = move(points, self.o.matrix_world.inverted_safe())
        q = q[((q[:, other] > self.lo[other]) & (q[:, other] < self.hi[other])).all(1)]
        if not len(q) or q[:, k].max() <= self.lo[k] or q[:, k].min() >= self.hi[k]:
            return 0.0
        line = Vector([float(i == k) for i in range(3)])
        hit = []
        for p in q.tolist():
            start = Vector(p)
            start[k] = self.lo[k] - 1
            if self.tree.ray_cast(start, line)[0] is not None:
                hit.append(p[k])
        return max(0.0, min(max(hit) - self.lo[k], self.hi[k] - min(hit))) * self.o.matrix_world.median_scale if hit else 0.0


class Person:
    """one figure of the kit, found by the names of its parts"""

    def __init__(self, root):
        self.name = re.sub(r"_root(\.\d+)?$", "", root.name)
        self.tail = root.name[len(self.name) + 5:]
        part = lambda n: bpy.data.objects.get(f"{self.name}_{n}{self.tail}")
        self.root, self.torso, self.head = root, part("torso"), part("head")
        self.arm, self.elbow, self.hand = ({s: part(n + s) for s in "LR"} for n in ("arm", "elbow", "hand"))
        self.ok = all([self.torso, self.head, *self.arm.values(), *self.elbow.values(), *self.hand.values()])
        if not self.ok:
            return
        in_arm = {o for a in self.arm.values() for o in a.children_recursive}
        in_head = set(self.head.children_recursive)
        self.head_parts = in_head
        self.hands = {s: [o for o in self.hand[s].children_recursive if o.type == "MESH"] for s in "LR"}
        self.sleeves = {s: [o for o in self.arm[s].children_recursive if o.type == "MESH" and o not in self.hands[s]] for s in "LR"}
        self.trunk = [o for o in root.children_recursive if shown(o) and o not in in_arm
                      and (o in in_head and re.search(r"_headm|hair", o.name) or re.search(r"_torso_m|_pelvis|_flap", o.name))]
        skull = next((o for o in in_head if "_headm" in o.name), None)
        self.ok = skull is not None
        if self.ok:
            c = np.array([(self.head.matrix_world.inverted() @ skull.matrix_world @ Vector(q))[:] for q in skull.bound_box])
            lo, hi = c.min(0), c.max(0)
            w, h = (hi - lo)[0], (hi - lo)[2]
            self.face = [Vector((x * w, lo[1] - .01, lo[2] + z * h)) for z in (.28, .45, .62) for x in (-.28, 0, .28)]

    def hand_now(self, s):
        return [o for o in self.hands[s] if not o.hide_render]


def people():
    out = [Person(o) for o in bpy.data.objects if re.search(r"_root(\.\d+)?$", o.name) and not o.hide_render]
    return sorted([p for p in out if p.ok], key=lambda p: p.name)


def tables():
    return [o for o in bpy.data.objects if shown(o) and re.match(r"table.*_top", o.name)]


def top_of(o):
    while o.parent:
        o = o.parent
    return o


class Surroundings:
    """walls, seats and things of the room: which of them is a piece of a body inside, and how deep"""

    def __init__(self, folk, stiff, lim):
        own = {o for p in folk for o in (p.root, *p.root.children_recursive)} | set(tables())
        self.stiff, self.lim = stiff, lim
        every = [o for o in bpy.data.objects if shown(o) and o.visible_camera and o not in own and len(o.data.polygons)
                 and not any(q in o.name.lower() for q in NO_BODY)]
        whole = {}
        for o in every:
            lo, hi = self.box(o)
            a, b = whole.get(top_of(o), (lo, hi))
            whole[top_of(o)] = np.minimum(a, lo), np.maximum(b, hi)
        self.size = {t: float((b - a).max()) for t, (a, b) in whole.items()}
        self.all = [o for o in every if self.size[top_of(o)] >= lim["tiny"]]
        self.kind = [self.kind_of(o) for o in self.all]
        self.moving = [i for i, o in enumerate(self.all) if self.moves(o)]
        boxes = [self.box(o) for o in self.all] or [(np.zeros(3), np.zeros(3))]
        self.lo, self.hi = (np.array([b[k] for b in boxes]) for k in (0, 1))

    @staticmethod
    def box(o):
        p = move(np.array([c[:] for c in o.bound_box]), o.matrix_world)
        return p.min(0), p.max(0)

    @staticmethod
    def moves(o):
        while o:
            if o.animation_data or o.constraints:
                return True
            o = o.parent
        return False

    @staticmethod
    def kind_of(o):
        if re.match(WALLS, o.name):
            return "into_wall"
        return "into_seat" if re.match(SEATS, o.name) else "into_thing"

    def next_frame(self):
        for i in self.moving:
            self.lo[i], self.hi[i] = self.box(self.all[i])

    def touched(self, points, solids):
        """-> [(check, object, how deep)] for one piece of a body: its room points and, if it is stiff, its solids"""
        if not self.all or not len(points):
            return []
        lo, hi = points.min(0), points.max(0)
        out = []
        for i in np.where(((self.lo < hi) & (self.hi > lo)).all(1))[0]:
            o = self.all[i]
            t = self.stiff(o)
            size = (t.hi - t.lo) * o.matrix_world.median_scale
            d = t.depth(points)
            if d > size.min() / 2 + .001:          # only possible if the thing is an open shell and has no inside
                d = 0.0
            if size.min() < .3:
                d = max(d, t.through(points))
            if (self.hi[i] - self.lo[i]).max() < 3:            # a thin post inside a chest: no point of the chest is in the post
                d = max([d, *(q.depth(t.world()) for q in solids)])
            if d > .005:
                out.append((self.kind[i], o, d))
        return out

    def allowed(self, check, o, piece, held):
        lim = self.lim
        if check == "into_wall":
            return lim["sleeve" if piece == "forearm" else "wall"]
        if check == "into_seat" and piece == "body":
            return lim["soft" if re.match(SOFT, o.name) else "seat"]
        if piece == "forearm":
            return lim["thing_sleeve"]
        if piece == "hand" and check == "into_thing" and (held or self.size[top_of(o)] <= lim["hand_size"]):
            return lim["grip"]
        return lim["thing"]


def held(touch):
    """[(frame, hand matrix, thing matrix)] of the touching frames -> the thing is carried: it moves, and always together with the hand"""
    thing = np.array([t.translation for _, _, t in touch])
    seen = np.array([h.inverted_safe() @ t.translation for _, h, t in touch])
    if len(touch) < 3 or np.ptp(thing, axis=0).max() < .03:
        return False
    return float(np.linalg.norm(np.diff(seen, axis=0), axis=1).max()) < .02


def loose_things(folk):
    """everything else that moves by itself (props, doors): the top object of each"""
    own = {o for p in folk for o in (p.root, *p.root.children_recursive)}
    keyed = lambda o: o.animation_data and o.animation_data.action
    return [o for o in bpy.data.objects if keyed(o) and o not in own and o.type in ("EMPTY", "MESH")
            and not any(q in o.name.lower() for q in (*SEE_THROUGH, "target", "tgt"))]


def lonely(steps, i, limit, alone):
    """is step i large although the steps beside it are small?"""
    side = [steps[k] for k in (i - 1, i + 1) if 0 <= k < len(steps)]
    return steps[i] > limit and steps[i] > alone * max(side + [limit / 6])


def there_and_back(p, i, limit):
    """one frame lies far off, the next one is back again"""
    if i + 2 >= len(p):
        return False
    a, b = np.linalg.norm(p[i + 1] - p[i]), np.linalg.norm(p[i + 2] - p[i + 1])
    return min(a, b) > limit and np.linalg.norm(p[i + 2] - p[i]) < .3 * (a + b)


def spans(frames):
    """[3, 4, 5, 9] -> "3-5, 9" """
    out = []
    for f in frames:
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out[:6]) + (" ..." if len(out) > 6 else "")


# ------------------------------------------------------------------ the checks
def check(see=None, limit=None, say=print):
    """tests the scene that is open now -> dict(ok, results={check: (passed, text)}). see = names of the people whose face
    must be seen ({name: [(first frame, last frame), ...]} or a list); without it: what the scene file says, else everybody
    who is in the picture for at least half of the shot"""
    from bpy_extras.object_utils import world_to_camera_view as to_picture
    lim = {**LIMIT, **(limit or {})}
    sc = bpy.context.scene
    first, last, keep = sc.frame_start, sc.frame_end, sc.frame_current
    folk = people()
    bad = {c: [] for c in CHECKS}
    worst = {c: (0.0, "") for c in CHECKS}
    if see is None and sc.get("must_see"):
        see = json.loads(sc["must_see"])
    if isinstance(see, (list, tuple)):
        see = {n: [(first, last)] for n in see}
    unknown = set(see or {}) - {p.name for p in folk}
    if unknown:
        raise SystemExit(f"STOP: not in this scene: {sorted(unknown)}. People here: {[p.name for p in folk]}")
    sc.frame_set(first)
    solid, table = {}, []

    def stiff(o):
        key = o.name
        if key not in solid:
            solid[key] = Solid(o, bpy.context.evaluated_depsgraph_get())
        return solid[key]

    def note(what, value, text):
        if value > worst[what][0]:
            worst[what] = (value, text)

    table = [stiff(o) for o in tables()]
    room, touches = Surroundings(folk, stiff, lim), {}

    def bump(p, piece, name, points, solids, hand=None):
        for what, o, d in room.touched(points, solids):
            touches.setdefault((what, p.name, piece, name, o.name), []).append((f, d, hand and hand.matrix_world.copy(), o.matrix_world.copy()))

    cuff = (0.0, "")
    loose = loose_things(folk)
    way, bend, inside, free, camera = {}, {}, {p.name: [] for p in folk}, {p.name: [] for p in folk}, []
    for f in range(first, last + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        cam = sc.camera.evaluated_get(dg).matrix_world
        camera.append((np.array(cam.translation), cam.to_3x3().normalized().col[2].copy()))
        arm_points, trunk_points = {}, {}
        room.next_frame()
        for p in folk:
            back = p.torso.matrix_world.to_3x3().inverted_safe()
            way.setdefault((p.name, "head"), []).append(np.array(p.head.matrix_world @ p.face[4]))
            trunk_points[p.name] = np.concatenate([stiff(o).world() for o in p.trunk])
            for s in "LR":
                sh, el, wr = (q[s].matrix_world.translation for q in (p.arm, p.elbow, p.hand))
                line = (wr - sh).normalized()
                off = (el - sh) - line * (el - sh).dot(line)
                bend.setdefault((p.name, s), []).append(((back @ line).normalized(), back @ off.normalized(), off.length, back @ (wr - sh)))
                way.setdefault((p.name, "elbow " + s), []).append(np.array(el))
                way.setdefault((p.name, "hand " + s), []).append(np.array(p.hand[s].matrix_world @ Vector((0, 0, -.4))))
                hand = [stiff(o).world() for o in p.hand_now(s)]
                if p.name == "TEEN" and hand:
                    c = through_cuff(np.concatenate(hand), p.elbow[s].matrix_world)
                    if c > cuff[0]:
                        cuff = (c, f"{p.name} hand {s}, frame {f}")
                sleeve = [move(q, o.matrix_world) for o in p.sleeves[s] if shown(o) for q in [evaluated(o, dg)[0]] if len(q)]
                sleeve = np.concatenate(sleeve) if sleeve else np.empty((0, 3))
                d = np.array(wr - el)
                along = (sleeve - np.array(el)) @ d / max(1e-9, d @ d)
                arm_points[p.name, s] = (np.concatenate(hand) if hand else np.empty((0, 3)), sleeve[along > .3][::3])
        for o in loose:
            seen = not o.hide_render and min(abs(v) for v in o.matrix_world.to_scale()) > .01
            way.setdefault(("thing", o.name), []).append(np.array(o.matrix_world.translation) if seen else np.full(3, np.nan))
        for p in folk:
            for o in p.trunk:
                part = next((v for k, v in PARTS.items() if k in o.name), "shirt")
                bump(p, "body", part, stiff(o).world(), [stiff(o)])
            for s in "LR":
                hand, sleeve = arm_points[p.name, s]
                bump(p, "hand", f"hand {s}", hand, [stiff(o) for o in p.hand_now(s)], p.hand[s])
                bump(p, "forearm", f"forearm {s}", sleeve, [])
                for what, pts in ((f"hand {s}", hand), (f"forearm {s}", sleeve)):
                    if not len(pts):
                        continue
                    d = max([t.depth(pts) for t in table] or [0])
                    note("into_table", d, f"{p.name} {what}, frame {f}")
                    if d > lim["table" if pts is hand else "sleeve"]:
                        bad["into_table"].append((f, f"{p.name} {what}", d))
                    for q in folk:
                        if q is not p:
                            d = max(stiff(o).depth(pts) for o in [*q.trunk, *q.hand_now("L"), *q.hand_now("R")])
                            note("into_person", d, f"{p.name} {what} in {q.name}, frame {f}")
                            if d > lim["person"]:
                                bad["into_person"].append((f, f"{p.name} {what} in {q.name}", d))
                if len(hand):
                    d = max(stiff(o).depth(hand) for o in p.trunk)
                    note("into_self", d, f"{p.name} hand {s}, frame {f}")
                    if d > lim["self"]:
                        bad["into_self"].append((f, f"{p.name} hand {s}", d))
            d = max([t.depth(trunk_points[p.name]) for t in table] or [0])
            note("into_table", d, f"{p.name} head or chest, frame {f}")
            if d > lim["table"]:
                bad["into_table"].append((f, f"{p.name} head or chest", d))
            for q in folk:
                if q.name > p.name:
                    d = max(stiff(o).depth(trunk_points[p.name]) for o in q.trunk)
                    note("into_person", d, f"{p.name} and {q.name}, head or chest, frame {f}")
                    if d > lim["person"]:
                        bad["into_person"].append((f, f"{p.name} and {q.name}, head or chest", d))
            face = [p.head.matrix_world @ v for v in p.face]
            view = [to_picture(sc, sc.camera, v) for v in face]
            inside[p.name].append(min(min(v.x, 1 - v.x, v.y, 1 - v.y) if v.z > 0 else -1 for v in view))
            look = (p.head.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
            towards = look.dot((cam.translation - face[4]).normalized())
            free[p.name].append(0.0 if towards < .1 else sum(open_way(sc, dg, cam.translation, v, p.head_parts) for v in face) / len(face))
    sc.frame_set(keep)

    # walls, seats, things
    for (what, n, piece, part, thing), v in touches.items():
        carried = piece == "hand" and held([(f, h, t) for f, _, h, t in v])
        most = room.allowed(what, bpy.data.objects[thing], piece, carried)
        for f, d, _, _ in v:
            note(what, d, f"{n} {part} in {thing}, frame {f}" + (", held" if carried else ""))
            if d > most:
                bad[what].append((f, f"{n} {part} in {thing}", d))
    # arms
    for (n, s), a in bend.items():
        for i in range(1, len(a)):
            (l0, o0, r0, w0), (l1, o1, r1, w1) = a[i - 1], a[i]
            if min(r0, r1) < lim["elbow_free"]:
                continue
            turn = math.degrees((l0.rotation_difference(l1) @ o0).angle(o1, 0))
            note("elbow_flip", turn, f"{n} elbow {s}, frame {first + i}")
            if turn > min(lim["elbow_most"], lim["elbow"] + lim["elbow_fast"] * (w1 - w0).length):
                bad["elbow_flip"].append((first + i, f"{n} elbow {s}", turn))
    # sudden jumps
    for (n, what), p in way.items():
        p = np.array(p)
        step = np.nan_to_num(np.linalg.norm(np.diff(p, axis=0), axis=1))
        for i in range(len(step)):
            hit = lonely(step, i, lim["jump"], lim["alone"]) or there_and_back(p, i, lim["jump"])
            note("jump", float(step[i]) if hit else 0.0, f"{n} {what}, frame {first + i + 1}")
            if hit:
                bad["jump"].append((first + i + 1, f"{n} {what}", float(step[i])))
    place = np.array([c for c, _ in camera])
    step = np.linalg.norm(np.diff(place, axis=0), axis=1)
    turn = [math.degrees(a[1].angle(b[1], 0)) for a, b in zip(camera, camera[1:])]
    for i in range(len(step)):
        if lonely(step, i, lim["camera_jump"], lim["alone"]) or lonely(turn, i, lim["camera_turn"], lim["alone"]):
            bad["jump"].append((first + i + 1, "camera", max(float(step[i]), turn[i])))
    # faces
    if see is None:
        see = {n: [(first, last)] for n, v in inside.items() if sum(x > 0 for x in v) * 2 >= len(v)}
    judged = {}
    for n, when in see.items():
        frames = [f for f in range(first, last + 1) if any(a <= f <= b for a, b in when)]
        judged[n] = spans(frames)
        out = [f for f in frames if inside[n][f - first] < lim["edge"]]
        bad["face_in_frame"] += [(f, f"{n} face", inside[n][f - first]) for f in out]
        run = 0
        for f in frames:
            run = run + 1 if free[n][f - first] < lim["seen"] else 0
            if run > lim["moment"]:
                bad["face_visible"].append((f, f"{n} face", free[n][f - first]))
        if frames:
            m = min(inside[n][f - first] for f in frames)
            note("face_in_frame", 1 - m, f"{n}: smallest distance to the edge {m:.2f}")
            v = min(free[n][f - first] for f in frames)
            note("face_visible", 1 - v + 1e-6, f"{n}: at worst {v * 100:.0f} % free")

    unit = dict(elbow_flip="degrees in one frame", jump="units in one frame",
                into_table="units deep", into_person="units deep", into_self="units deep",
                into_wall="units deep", into_seat="units deep", into_thing="units deep")
    results = {}
    say(f"CHECK {last - first + 1} frames, people: {', '.join(p.name for p in folk) or 'none'}, faces judged: "
        + (", ".join(f"{n} (frames {t})" for n, t in judged.items()) or "none"))
    for c in CHECKS:
        if bad[c]:
            who = {}
            for f, n, v in bad[c]:
                who.setdefault(n, []).append((f, v))
            text = "; ".join(f"{n}: frames {spans(sorted({f for f, _ in v}))}, worst {(min if c.startswith('face') else max)(x for _, x in v):.2f}"
                             for n, v in list(who.items())[:8]) + (f"; and {len(who) - 8} more" if len(who) > 8 else "")
        elif c in unit:
            text = f"at most {worst[c][0]:.2f} {unit[c]}" + (f" ({worst[c][1]})" if worst[c][0] > 0 else "") if c != "jump" else "no lonely step"
        else:
            text = worst[c][1] or "NOT TESTED: no face to judge in this shot"
        results[c] = (not bad[c], text)
        say(f"{'PASS' if not bad[c] else 'FAIL'}  {c:14} {text}")
    if cuff[0] > .02:
        say(f"LOOK  cuff           {cuff[1]}: the hand comes {cuff[0]:.2f} through the white cuff (only a hint, known for Leo; "
            "see --search-hands or blender-kit/scripts/shot_examples/E2_v3/b7c/tuck.py)")
    ok = all(r[0] for r in results.values()) and bool(folk)
    say("CHECK RESULT: " + ("PASS" if ok else "FAIL" + ("" if folk else ", no people found")))
    return dict(ok=ok, frames=last - first + 1, results=results, judged=judged, cuff=round(cuff[0], 3))


def through_cuff(points, elbow, size=(.340, .410, .07, -.70)):
    """how far a hand reaches out of the sideways walls of Leo's sleeve (rest_hand.cuff_out with its measured cuff)"""
    hx, hy, r, z0 = size
    p = move(points, elbow.inverted_safe())
    p = p[p[:, 2] > z0]
    if not len(p):
        return 0.0
    d = np.abs(p[:, :2]) - [hx - r, hy - r]
    return float((np.hypot(np.maximum(d[:, 0], 0), np.maximum(d[:, 1], 0)) + np.minimum(d.max(1), 0) - r).max())


def open_way(sc, dg, eye, point, own):
    """True if nothing stands between camera and this point of a face (parts of the same head do not count)"""
    d = point - eye
    length = d.length
    d.normalize()
    t = 0.0
    for _ in range(14):
        hit, at, _, _, o, _ = sc.ray_cast(dg, eye + d * t, d, distance=max(0.0, length - t))
        if not hit:
            return True
        t = (at - eye).length + .0015
        o = o.original
        if o in own or o.hide_render or not o.visible_camera or any(q in o.name.lower() for q in SEE_THROUGH):
            continue
        return False
    return True


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    option = lambda n: args[args.index(n) + 1] if n in args else None
    bpy.ops.wm.open_mainfile(filepath=args[0])
    report = check(option("--see").split(",") if option("--see") else None)
    if option("--json"):
        with open(option("--json"), "w", encoding="utf-8") as h:
            json.dump(report, h, indent=1)
    sys.exit(0 if report["ok"] else 1)
