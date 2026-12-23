"""moves.py : the library of movements and cameras. `python moves.py` prints the list.

Every movement is a short function: it only puts keys on the time line of a person. The proven engine of Episodes 1 to 3
(blender-kit .../move_kit.py) then plays them together: breathing, looks, gestures and speech add up, and the hands that
rest on the table stay there while the body moves.

    @move(name, source, meaning, value=(normal, smallest, largest, meaning), ...)
    def name(S, p, at, **values)          S = the shot (S.K = kits, S.people, S.table_z), p = the person, at = seconds
    @camera(name, source, meaning, ...)
    def name(S, **values) -> path(t)      path(t) gives (place, point it looks at, lens) for second t

The limits are checked before anything is built. A value outside of them stops the build with a clear sentence.
"proven" in the source means: this function or these numbers were used in a shot of that episode. "new numbers" means:
same engine, but these numbers were put together for this library."""
import functools
import math
import sys

MOVES, CAMERAS = {}, {}


class Mistake(ValueError):
    """something in the scene file is wrong; the text is written for the user"""


def _register(book, name, source, meaning, values, needs=()):
    def keep(fn):
        book[name] = dict(fn=fn, source=source, meaning=meaning, values=values, needs=needs)
        return fn
    return keep


def move(name, source, meaning, needs=(), **values):
    def keep(fn):
        @functools.wraps(fn)
        def safe(S, *a, **k):
            _exact(S.K.M)
            return fn(S, *a, **k)
        return _register(MOVES, name, source, meaning, values, needs)(safe)
    return keep


def _exact(M):
    """the engine's ease can end at 1.0000000000000002; the sine of that is below 0 and its power 1.5 stops the build
    ("Vector and complex"). It happened with `point`, by chance of the times. The result is kept between 0 and 1"""
    if not getattr(M.smooth, "exact", False):
        ease = M.smooth
        M.smooth = lambda u: min(1.0, max(0.0, ease(u)))
        M.smooth.exact = True


def camera(name, source, meaning, **values):
    return _register(CAMERAS, name, source, meaning, values)


def values_for(book, name, given, where):
    """fills in the normal values and checks the limits -> dict"""
    if name not in book:
        raise Mistake(f"{where}: {name!r} is not in the library. Known: {', '.join(sorted(book))}")
    rule = book[name]["values"]
    unknown = set(given) - set(rule)
    if unknown:
        raise Mistake(f"{where}: {name} does not know {sorted(unknown)}. It knows: {', '.join(rule) or 'no values'}")
    out = {}
    for key, (normal, low, high, text) in rule.items():
        v = given.get(key, normal)
        if v is None and normal is not None:
            v = normal
        if v is None and low == "needed":
            raise Mistake(f"{where}: {name} needs {key!r} ({text})")
        if isinstance(low, (int, float)) and v is not None:
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise Mistake(f"{where}: {key} of {name} must be a number, not {v!r}")
            if not low <= v <= high:
                raise Mistake(f"{where}: {key} of {name} is {v}, safe is {low} to {high} ({text})")
        if isinstance(low, (list, tuple)) and v not in low:
            raise Mistake(f"{where}: {key} of {name} is {v!r}, possible: {', '.join(map(str, low))}")
        out[key] = v
    return out


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


SIDE = (None, "R", "L", "both")
HOW_LONG = "seconds the movement takes"


# ------------------------------------------------------------------ head
@move("look_at", "move_kit.look; proven in almost every shot of Episodes 1 to 3",
      "eyes, then head go to a person, a prop, the camera or a point and stay there; moving targets are followed",
      to=(None, "needed", None, "name of a person or prop, \"camera\", \"front\", or a point [x, y, z] of the room"),
      seconds=(.40, .12, 1.5, HOW_LONG), amount=(.86, .3, 1.0, "how much of the turn the head does; the eyes do the rest"))
def look_at(S, p, at, to, seconds, amount):
    S.K.M.look(p.fig, S.target(to), at, seconds, amount)


@move("head_turn", "motion_template.py (yaw -20 in .45 s); channel move_kit.move",
      "turns the head to the side and back",
      yaw=(-20, -40, 40, "degrees, minus = to his right (left in the picture when he faces us)"), pitch=(0, -14, 16, "degrees, plus = down"),
      seconds=(.45, .25, 1.5, HOW_LONG), hold=(1.0, 0, 30, "seconds until the head goes back"))
def head_turn(S, p, at, yaw, pitch, seconds, hold):
    for part, v in (("yaw", yaw), ("pitch", pitch)):
        if v:
            S.K.M.move(p.fig, part, at, v, seconds)
            S.K.M.move(p.fig, part, at + seconds + hold, 0, seconds)


@move("nod", "move_kit.react \"nod\"; proven in Episodes 2 and 3 with .4 to 1.7",
      "nods twice, the second time less",
      amount=(.6, .3, 1.7, "1 = 9 degrees"), seconds=(.9, .42, 1.6, HOW_LONG))
def nod(S, p, at, amount, seconds):
    S.K.M.react(p.fig, "nod", at, amount, seconds)


@move("shake_head", "move_kit.react \"shake\"; in the engine since Episode 1, not found in a finished shot",
      "says no with the head", amount=(.7, .3, 1.2, "1 = 12 degrees"), seconds=(1.15, .8, 2.0, HOW_LONG))
def shake_head(S, p, at, amount, seconds):
    S.K.M.react(p.fig, "shake", at, amount, seconds)


@move("tilt_head", "move_kit.move \"roll\"; proven in Episodes 2 and 3 with 3 to 7 degrees",
      "leans the head to one side and back", degrees=(5, -8, 8, "plus or minus = the side"),
      seconds=(.40, .25, 1.2, HOW_LONG), hold=(1.0, 0, 30, "seconds until it goes back"))
def tilt_head(S, p, at, degrees, seconds, hold):
    S.K.M.move(p.fig, "roll", at, degrees, seconds)
    S.K.M.move(p.fig, "roll", at + seconds + hold, 0, seconds)


# ------------------------------------------------------------------ body
def _steady_elbows(S, p):
    """The builder lifts the elbows of resting hands when the body leans, so that sleeves stay out of the table. That also rolls
    the forearm round the hand: Leo's hand came .09 out of his cuff at 10 degrees. Sleeves that stay over the table without it
    are left alone; this is measured with the largest lean of the library"""
    M, f, a = S.K.M, p.fig, p.actor
    if not p.at_table or getattr(p, "steady", False):
        return
    p.steady = True
    most = MOVES["lean_in"]["values"]["degrees"][2]
    for s in "LR":
        pose = a.hands[s][0][1]
        if pose.get("rests"):
            keep = [(o, o.rotation_euler.copy()) for o in (f.torso, f.arms[s], f.elbows[s], f.props["hand" + s])]
            f.torso.rotation_euler.x = a.t0.x + math.radians(most)
            turn, bend, _, _ = M.solve(f, s, pose["W"], pose["pole"], a.lim[s])
            f.arms[s].rotation_euler, f.elbows[s].rotation_euler = turn.to_euler(), (bend, 0, 0)
            S.K.A.upd()
            low = min(q[2] for q in S.K.A.fore_pts(f, s))
            for o, was in keep:
                o.rotation_euler = was
            S.K.A.upd()
            pose["rests"] = bool(low < S.table_z)


@move("lean_in", "move_kit.move \"lean\"; proven in Episode 2 (E2_v3/b7c/shots3.py) with 1 to 9 degrees",
      "leans towards the table and back; a minus value leans back",
      degrees=(6, -5, 10, "how far"), seconds=(.45, .25, 1.5, HOW_LONG), hold=(1.0, 0, 30, "seconds until the body goes back"))
def lean_in(S, p, at, degrees, seconds, hold):
    _steady_elbows(S, p)
    S.K.M.move(p.fig, "lean", at, degrees, seconds)
    S.K.M.move(p.fig, "lean", at + seconds + hold, 0, max(.5, seconds))


@move("flinch", "move_kit.react \"flinch\"; proven in Episode 2 (E2_v3/b7c/shots7.py) with .8",
      "a small start: hops, leans back, blinks", amount=(.8, .4, 1.0, "strength"), seconds=(.7, .6, 1.2, HOW_LONG))
def flinch(S, p, at, amount, seconds):
    S.K.M.react(p.fig, "flinch", at, amount, seconds)


@move("sigh", "move_kit.react \"sigh\"; proven in Episode 2 (E2_v3/b7c/shots7.py) with 1.3",
      "breathes in, then sinks and drops the head", amount=(1.0, .5, 1.4, "strength"), seconds=(1.6, 1.0, 2.5, HOW_LONG))
def sigh(S, p, at, amount, seconds):
    _steady_elbows(S, p)
    S.K.M.react(p.fig, "sigh", at, amount, seconds)


@move("idle", "move_kit.idle; proven in every shot of Episodes 1 to 3 with .5 to 1",
      "breathing and tiny drift of the body. Runs from the first frame without being asked; use it to change the strength",
      life=(1.0, 0, 1.5, "0 = statue"))
def idle(S, p, at, life):
    if at <= 0:
        p.actor.life = life
    else:
        p.actor.calm.to(at, life / max(.01, p.actor.life), .3)


@move("blink", "move_kit.blink and its measured lid positions; proven in every shot",
      "one blink of 5 frames. Without any blink in the file, natural blinks are added")
def blink(S, p, at):
    p.actor.auto = False
    S.K.M.blink(p.fig, at)


@move("mood", "cast_ep4.show, the painted faces of Episode 4", "changes the face from this moment on (switches within one frame)",
      to=(None, "needed", None, "deadpan, focused, serene, angry, worried, smile, twitch, snap, disbelief, satisfied, uhoh ..."))
def mood(S, p, at, to):
    if to not in S.moods:
        raise Mistake(f"mood {to!r} is not known. Known: {', '.join(sorted(S.moods))}")
    p.moods.append((at, to))


# ------------------------------------------------------------------ hands
def _sides(p, side, both=False):
    side = side or ("both" if both else p.side)
    return "RL" if side == "both" else side


def _forearm(S, p, s, W, pole, lean):
    """(rotation of the forearm in the room, shoulder) for a wrist at W while the body leans by some degrees"""
    from mathutils import Matrix
    M, f, a = S.K.M, p.fig, p.actor
    keep = f.torso.rotation_euler.copy()
    f.torso.rotation_euler.x = a.t0.x + math.radians(lean)
    T = M.wm(f.torso)
    turn, bend, _, _ = M.solve(f, s, W, pole, a.lim[s])
    f.torso.rotation_euler = keep
    return M.rot(T) @ turn @ Matrix.Rotation(bend, 3, "X"), T @ f.arms[s].location


def _with_forearm(S, p, s, rest, W, lean, tip):
    """the hand keeps the angle to the forearm that it has at rest, plus `tip` degrees upwards. Otherwise the wrist is bent sideways
    (measured 33 degrees) and comes through the white cuff"""
    then, _ = _forearm(S, p, s, rest["W"], rest["pole"], 0)
    now, _ = _forearm(S, p, s, W, rest["pole"], lean)
    return S.tip_up(p, (now @ then.inverted()).to_quaternion() @ rest["Q"], tip)


def _not_straight(S, p, s, rest, most=.95):
    """where the hand lands: an arm that is almost straight throws its elbow .14 in the last frame, so it lands a little nearer"""
    _, shoulder = _forearm(S, p, s, rest["W"], rest["pole"], 0)
    line = rest["W"] - shoulder
    long, flat = most * p.actor.A * p.actor.k, line.xy.length
    if line.length <= long or long <= abs(line.z):
        return rest["W"].copy()
    keep = math.sqrt(long ** 2 - line.z ** 2) / flat
    return shoulder + S.V(line.x * keep, line.y * keep, line.z)


@move("table_slam",
      "body: Episode 2 \"three\" (E2_v3/b7c/shots3.py: 9 degrees in .17 s, one hard nod); ease move_kit.slam; the hand itself: new numbers",
      "lifts the hand and brings it down flat. `at` is the moment of the HIT, so sound and picture meet",
      needs=("table",), side=(None, SIDE, None, "which hand"), height=(.55, .25, .8, "room units over the table"),
      lift=(.40, .30, 1.0, "seconds for lifting"), lean=(5, 0, 7, "degrees the body goes with it"))
def table_slam(S, p, at, side, height, lift, lean):
    M, a = S.K.M, p.actor
    down = .17
    _steady_elbows(S, p)
    if at - down - lift < 0:
        raise Mistake(f"table_slam of {p.name}: the hit at {at} s is too early, the hand needs {lift + down:.2f} s before it")
    for s in _sides(p, side):
        rest = a.last(s, 0)
        sx = 1 if s == "R" else -1
        top = rest["W"] + S.V(sx * .06, .10, height)
        up = dict(rest, rests=False, W=top, Q=_with_forearm(S, p, s, rest, top, -.35 * lean, 8))
        a.to(s, at - down - lift, up, lift, "smooth", (0, 0, 0))
        a.to(s, at - down, dict(rest, W=_not_straight(S, p, s, rest)), down, "hit", (0, 0, 0))
    M.move(p.fig, "lean", at - down - lift, -.35 * lean, lift)
    M.move(p.fig, "lean", at - down, lean, down + .03, "snap")
    M.move(p.fig, "lean", at + .35, 0, .6)
    M.react(p.fig, "nod", at - .05, 1.0, .5)


def _out_and_back(S, p, at, side, pose, seconds, hold, both=False, ease="settle"):
    for s in _sides(p, side, both):
        rest = p.actor.last(s, at)
        p.actor.to(s, at, dict(pose), seconds, ease)
        p.actor.to(s, at + seconds + hold, dict(rest), max(.45, seconds), "smooth")


@move("point", "act_kit.pose \"point\" (hand with one finger; proven as a still pose in Episodes 1 to 4) moved by move_kit",
      "points at a person, a prop or a point, then the hand goes back",
      to=(None, "needed", None, "name of a person or prop, \"camera\", or a point [x, y, z]"), side=(None, (None, "R", "L"), None,
      "which hand; free = the nearer one"),
      stretch=(.80, .70, .95, "how straight the arm is; .7 stays inside a close shot"), seconds=(.45, .30, 1.0, HOW_LONG),
      hold=(.8, .2, 30, "seconds it points"))
def point(S, p, at, to, side, stretch, seconds, hold):
    A, M, f = S.K.A, S.K.M, p.fig
    p.actor.body(at)
    goal = S.target(to)
    where = M.wm(f.torso).inverted() @ (S.camera_place(at) if goal == "camera" else M.point_of(goal))
    side = side or ("R" if where.x >= 0 else "L")
    sx = 1 if side == "R" else -1
    way = where - f.arms[side].location
    way.normalize()
    if way.x * sx < -.5:
        raise Mistake(f"point of {p.name}: the {side} hand would have to reach across the body. Use the other side")
    A.point_hand(f, side)
    aim = (way.x * sx * stretch, -way.y * stretch, way.z * stretch)
    ease = "settle" if stretch <= .85 else "smooth"     # "settle" goes 3 % too far: a long arm became straight and the elbow jumped .3
    # elbow under the arm: the flat of the hand then lies along the flat of the sleeve (elbow to the side: .09 through Leo's cuff)
    _out_and_back(S, p, at, side, dict(at=aim, up=(0, .15, 1), pole=(.05, 0, -1), kind="point", loose=1.0), seconds, hold, ease=ease)


@move("arms_up", "cast_ep4.hands_up and n3/c3m.py (Episode 4, Leo's \"how is that MY problem\"); played by move_kit",
      "throws both hands up beside the head, palms to the front",
      height=(.30, .10, .52, "arm lengths over the shoulder"), seconds=(.30, .18, .8, HOW_LONG), hold=(.8, .1, 30, "seconds they stay up"),
      side=("both", SIDE, None, "both, or one hand"))
def arms_up(S, p, at, height, seconds, hold, side):
    _out_and_back(S, p, at, side, dict(at=(.34, .42, height), up=(0, -1, .1), pole=(.8, -.2, -1), kind="mitt", loose=1.0), seconds, hold, True)
    S.K.M.move(p.fig, "lean", at, -5, seconds)
    S.K.M.move(p.fig, "lean", at + seconds + hold, 0, .5)


@move("shrug", "move_kit.gesture \"shrug\" (table GEST); in the engine since Episode 1, not found in a finished shot",
      "both open hands out to the sides, shoulders and brows up, head to one side, then back",
      seconds=(1.6, 1.1, 5.0, "from start to end"))
def shrug(S, p, at, seconds):
    S.K.M.gesture(p.fig, "shrug", at, at + seconds)


@move("beat", "move_kit.gesture \"beat\"; proven in Episode 1 (ep1_clips.py, clip5)",
      "one hand is lifted in front of the body and beats time while he speaks, then goes back",
      seconds=(1.6, 1.1, 8.0, "from start to end"), side=(None, (None, "R", "L"), None, "which hand"))
def beat(S, p, at, seconds, side):
    S.K.M.gesture(p.fig, "beat", at, at + seconds, side or p.side)


# ------------------------------------------------------------------ the whole person
PACE = dict(walk=(25, 2.1), hurry=(30, 3.4), stroll=(20, 1.7))       # degrees of a leg, steps per second: move_kit.walk


def walk_time(S, p, at, goal, face, style):
    """(shortest, longest) seconds for a way: .5 to 1.3 times the easy steps per second of the engine. Without this, .5 s for a way
    of 1.1 units moved the hands .9 units in one frame"""
    M, f, a = S.K.M, p.fig, p.actor
    here, turned = M._state(a, at)
    way = S.V(*goal["pos"][:2]) - here.xy
    if way.length < .3:
        raise Mistake(f"step_to of {p.name}: the place is only {way.length:.2f} away. Use turn_body, or a place at least .3 away")
    along = math.atan2(way.y, way.x) + math.pi / 2
    end = goal.get("rot") if face is None else face
    turns = [M._norm(along - turned), 0 if end is None else M._norm(math.radians(end) - along)]
    turning = .55 * sum(.14 + .42 * abs(x) / 1.57 for x in turns)
    degrees, rate = PACE[style]
    steps = max(1, round(way.length / (2 * (f.hips_z - .12) * a.k * math.sin(math.radians(degrees)))))
    return math.ceil(100 * (turning + max(.6, steps / (rate * 1.3) + .35))) / 100, math.floor(100 * (turning + steps / (rate * .5) + .35)) / 100


def _look_along(S, p, at):
    """film staging of the engine: while the body turns, the head stays within 60 degrees of the camera and the eyes go on. The engine
    does that only for somebody who looks at something, so a person without a look_at gets one straight ahead"""
    if not any(m["who"] == p.name and m["move"] == "look_at" and m["at"] <= at for m in S.J["moves"]):
        S.K.M.look(p.fig, "front", max(0, at - .4), .4, 1.0)


def _turned_away(S, p, end, move_name):
    """says before the check does that a face cannot be seen"""
    where, turned = S.K.M._state(p.actor, end)
    to_camera = S.camera_place(min(end, S.seconds)) - where
    off = abs(math.degrees(S.K.M._norm(math.atan2(to_camera.y, to_camera.x) + math.pi / 2 - turned)))
    if off > SEEN:
        S.notes.append(f"{p.name}: after {move_name} the body is turned {off:.0f} degrees away from the camera. "
                       f"The face is seen up to about {SEEN}")


SEEN = 100


@move("step_to", "move_kit.walk; proven in Episode 1 (ep1_clips.py, clip8, Grandpa steps up)",
      "walks to a place; the standing foot does not slide. Only for people who stand",
      needs=("standing",), to=(None, "needed", None, "a mark of the room, or [x, y]"), face=(None, -360, 360,
      "degrees he is turned to at the end, 0 = towards us"),
      seconds=(None, .6, 20, "free = an easy pace; what is possible depends on the way"),
      style=("walk", ("walk", "stroll", "hurry"), None, "kind of walk"))
def step_to(S, p, at, to, face, seconds, style):
    goal = S.mark(to)
    quick, slow = walk_time(S, p, at, goal, face, style)
    if seconds and not quick <= seconds <= slow:
        raise Mistake(f"step_to of {p.name}: {seconds} s does not fit this way, possible is {quick:.2f} to {slow:.2f} s "
                      f"({style}). Leave `seconds` out for an easy pace")
    _look_along(S, p, at)
    end = S.K.M.walk(p.fig, goal, at, at + seconds if seconds else None, face=face, style=style)
    _turned_away(S, p, end, "step_to")


@move("turn_body", "move_kit.turn_to; in the engine since Episode 1, not found in a finished shot",
      "turns on the spot with two small steps. Only for people who stand",
      needs=("standing",), to=(None, "needed", None, "a person, a prop, \"camera\", a point, or degrees (0 = towards us)"),
      seconds=(None, .25, 3, "free = by the size of the turn"))
def turn_body(S, p, at, to, seconds):
    goal = to if isinstance(to, (int, float)) else S.target(to)
    _look_along(S, p, at)
    end = S.K.M.turn_to(p.fig, S.camera_place(at) if goal == "camera" else goal, at, seconds)
    _turned_away(S, p, end, "turn_body")


ROUND_HIPS = .25


def _free_seat(S, p, stool):
    """sits the person down again without a table and lets the feet carry the movement.
    1. The seats of the room are 1.3 high: behind a table nobody sees it, but on a free seat the soles hang .5 over the floor.
    2. Sitting sinks the hip joints by .16 (figure_e.sit). move_kit.stand left them there: the soles ended .16 under the floor.
    3. move_kit.stand opens the legs faster than it lifts the body: the soles went up to .2 through the floor on the way.
       Now the feet stand still and the body rises over them"""
    if getattr(p, "free", False):
        return
    p.free, p.rise = True, None
    f, a, M = p.fig, p.actor, S.K.M
    height, g = S.K.SK.SEAT, getattr(f, "knee_geo", None)
    if stool and g:                 # shins upright, soles on the floor: figure_e.sit_on with no gap
        height = f.root.scale.x * (g["shin"] + g["h"] - g["half"])
    S.K.A.place(f, dict(pos=tuple(a.r0[:2]), rot=math.degrees(a.rr.z), seated=True, seat=height))
    if stool:
        S.K.SK.stool(f"stool_{p.name}", height).location = (*a.r0[:2], 0)
    a.r0 = f.root.location.copy()
    a.leg0 = {s: f.legs[s].rotation_euler.x for s in "LR"}
    front = S.front(p.name)
    shoes = [o for o in f.root.children_recursive if o.type == "MESH" and "_shoe" in o.name and not o.hide_render]
    play = a.body

    def feet():
        """(how far in front of the hips the feet are, height of the soles)"""
        q = [M.wm(o) @ S.V(*c) for o in shoes for c in o.bound_box]
        return sum((v - f.root.location).dot(front) for v in q) / len(q), min(v.z for v in q)

    def legs():
        for leg in f.legs.values():
            leg.location.z = -.12 - .16 * max(0.0, min(1.0, -math.degrees(leg.rotation_euler.x) / 62))
        M._knees(f)

    legs()
    seated = feet()
    for leg in f.legs.values():
        leg.rotation_euler.x = 0
    legs()
    p.step = seated[0] - feet()[0]              # so far he comes forward when the feet stay where they are
    for s in "LR":
        f.legs[s].rotation_euler.x = a.leg0[s]
    legs()

    def body(t):
        play(t)
        legs()
        if p.rise and t > p.rise[0]:
            at, seconds, forward = p.rise
            u = smooth((t - at) / seconds)
            ahead, low = feet()
            goal = a.r0 + front * (seated[0] - ahead + (forward - p.step) * u)
            f.root.location = (goal.x, goal.y, f.root.location.z + seated[1] * (1 - u) - low)
    a.body = body


def _table_in_the_way(S, p, forward):
    front = S.front(p.name)
    across = S.V(-front.y, front.x, 0)
    hips = p.actor.r0
    for o in S.K.bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("table") and o.name.endswith("_top") and not o.hide_render:
            to_table = o.matrix_world.inverted()
            low, high = ([f(c[i] for c in o.bound_box) for i in (0, 1)] for f in (min, max))
            for ahead in (0, .5, 1):
                for side in (-.6, 0, .6):
                    q = to_table @ (hips + front * ahead * (forward + .4) + across * side)
                    if low[0] < q.x < high[0] and low[1] < q.y < high[1]:
                        raise Mistake(f"stand_up of {p.name}: the table {o.name} is in the way. Give the person a free place with "
                                      f"`shift` and `turn`")


@move("stand_up", "move_kit.stand; exists in the engine, but NO finished shot uses it: look at it very carefully",
      "gets up from a free seat. Not from a booth: the legs would go through the table",
      needs=("seat without table",), seconds=(.8, .6, 1.6, HOW_LONG),
      forward=(None, .7, 1.3, "room units he comes off the seat; free = the feet stay where they are"),
      seat=("stool", ("stool", "as it is"), None, "stool = puts a round stool under him, so low that his feet stand on the floor; "
      "as it is = he sits on a chair of the room, feet in the air"))
def stand_up(S, p, at, seconds, forward, seat):
    _free_seat(S, p, seat == "stool")
    forward = forward or p.step
    _table_in_the_way(S, p, forward)
    p.rise = (at, seconds, forward)
    _look_along(S, p, at)
    S.K.M.stand(p.fig, at, seconds, forward=forward)
    front = S.front(p.name)
    for s, out in (("R", 1), ("L", -1)):            # the hands go round the hips; straight down they went .09 into Leo's body
        p.actor.hands[s][-1][1]["arc"] = S.V(-front.y, front.x, 0) * out * ROUND_HIPS


# ------------------------------------------------------------------ cameras
def _ease(kind, u):
    return smooth(u) if kind == "soft" else 1 - (1 - max(0, min(1, u))) ** 1.8


def _still(eye, look, lens):
    return lambda t: (eye, look, lens)


TRAVEL = ("step_to", "turn_body", "stand_up")


def _journey(S, who, path):
    """where the face of a person is in every frame if this person walks, turns or stands up; None if not. The movements are played
    once on the figure and taken back again. The camera is made before the movements, so it must look ahead"""
    p, a = S.people[who], S.people[who].actor
    base = S.face(who)
    trips = [m for m in S.J["moves"] if m["who"] == who and m["move"] in TRAVEL]
    if not trips:
        return None
    f, notes, S.path = p.fig, list(S.notes), path
    for m in trips:
        if m["move"] == "stand_up" and p.seated and not p.in_booth:
            _free_seat(S, p, m["values"]["seat"] == "stool")
    parts = [f.root, f.torso, f.head, *f.legs.values()]
    pose = [(o, o.location.copy(), o.rotation_euler.copy()) for o in parts]
    lists = {k: list(getattr(a, k)) for k in ("walks", "adds", "looks", "blinks")}
    hands, tracks, seat = {s: list(v) for s, v in a.hands.items()}, {k: list(v.k) for k, v in a.T.items()}, a.seat
    for m in trips:
        MOVES[m["move"]]["fn"](S, p, m["at"], **m["values"])
    out = []
    for i in range(S.frames + 1):
        a.body(i / S.fps)
        out.append(S.K.M.wm(f.head) @ S.V(0, -f.hd / 2, f.CH + f.hh * .5))
    for k, v in lists.items():
        setattr(a, k, v)
    for k, v in tracks.items():
        a.T[k].k = v
    a.hands, a.seat, S.notes = hands, seat, notes
    for o, place, turn in pose:
        o.location, o.rotation_euler = place, turn
    S.K.A.upd()
    return base, out


def _follow(S, who, path, pan=False):
    """a camera on one person goes along when this person walks or stands up (pan: it stays where it is and only turns)"""
    trip = _journey(S, who, path)
    if trip is None:
        return path
    base, way = trip
    reach = round(.5 * S.fps)               # the way of the face, averaged over a second: no steps and no bobbing in the camera
    weight = [1 + math.cos(math.pi * k / (reach + 1)) for k in range(-reach, reach + 1)]
    last = len(way) - 1
    soft = [sum((way[max(0, min(last, i + k))] * w for k, w in zip(range(-reach, reach + 1), weight)), S.V(0, 0, 0)) / sum(weight)
            for i in range(last + 1)]
    if max((q - base).length for q in soft) < .1:
        return path

    def along(t):
        x = max(0.0, min(last, t * S.fps))
        i = min(last - 1, int(x))
        off = soft[i].lerp(soft[i + 1], x - i) - base
        eye, look, lens = path(t)
        return eye if pan else eye + off, look + off, lens
    return along


@camera("close_up",
        "Episode 4 v5a (ep4.py: lens 86, 2.62 in front of the face, f/5); normal values here are looser (new numbers), so that the whole head fits",
        "locked: does not move, but goes along when the person walks. Face fills most of the width",
        who=(None, "needed", None, "whose face"), distance=(5.0, 2.4, 8, "room units from the face"), side=(-.10, -1.5, 1.5,
        "room units to the side"),
        height=(.17, -.6, 1.2, "room units over the middle of the face"), look_down=(.02, -.3, .5, "how far it looks under the middle of the face"),
        lens=(60, 45, 100, "millimetres"), fstop=(5, 2, 11, "smaller = softer background"))
def close_up(S, who, distance, side, height, look_down, lens, fstop):
    face = S.face(who)
    way = S.front(who)
    across = S.V(-way.y, way.x, 0)
    return _follow(S, who, _still(face + way * distance + across * side + S.V(0, 0, height), face - S.V(0, 0, look_down), lens))


@camera("slow_push", "motion_template.py and Episode 4 (c3m.py .55, c8m.py .80): eye (1.05, -7.6, 3.95), lens 40, f/3.6",
        "chest-up view that glides slowly towards the face and goes along when the person walks (with `eye` it only turns)",
        who=(None, "needed", None, "whose face"), way=(.45, 0, .9, "room units it moves during the shot; 0 = locked"),
        eye=(None, None, None, "[x, y, z] in the room; free = in front of the person as in Episode 4"), look_down=(.42, 0, 1.0,
        "how far it looks under the middle of the face"),
        lens=(40, 28, 70, "millimetres"), fstop=(3.6, 1.4, 11, "smaller = softer background"))
def slow_push(S, who, way, eye, look_down, lens, fstop):
    face = S.face(who)
    start = S.V(*eye) if eye else face + S.turned(S.front(who), 0) * 8.9 + S.V(.9, 0, .6)
    look = face - S.V(0, 0, look_down)
    line = (look - start).normalized()
    return _follow(S, who, lambda t: (start + line * way * smooth(t / S.seconds), look, lens), pan=bool(eye))


def _fit(S, who, direction, height, lens, margin, look_down):
    """moves back along a direction until all heads are inside the picture, also at the end of a walk"""
    faces = [S.face(w) for w in who]
    first = sum(faces, S.V(0, 0, 0)) / len(faces)
    for w in who:
        trip = _journey(S, w, _still(first + direction * 9, first, lens))
        faces += trip[1][::6] if trip else []
    across = S.V(-direction.y, direction.x, 0).normalized()
    spread = [f.dot(across) for f in faces]
    middle = sum(faces, S.V(0, 0, 0)) / len(faces)
    middle += across * ((min(spread) + max(spread)) / 2 - middle.dot(across))
    aspect = S.size[0] / S.size[1]
    half = 18 / lens * (aspect if aspect < 1 else 1)
    wide = max(abs((f - middle).dot(across)) for f in faces) + .75
    near = max((f - middle).dot(direction) for f in faces)
    back = wide / (half * (1 - 2 * margin)) + near
    look = middle - S.V(0, 0, look_down)
    return middle + direction * back + S.V(0, 0, height), look


@camera("two_shot", "Episode 4 v9 (ep4.py: Leo and Grandpa at Booth Four, eye (.85, -8.9, 4.65), lens 35.5, f/5)",
        "over the table: both faces and the table. Moves back until both heads fit",
        who=(None, "needed", None, "two names"), way=(0, 0, .6, "room units of slow push"), angle=(-3, -50, 50,
        "degrees to the side, 0 = straight from the front of the room"),
        height=(1.0, .2, 2.5, "room units over the faces"), look_down=(.65, 0, 1.4, "how far it looks under the faces"),
        lens=(35, 26, 50, "millimetres"), fstop=(5, 2.8, 11, "smaller = softer background"), margin=(.06, .02, .2, "free part at the sides"))
def two_shot(S, who, way, angle, height, look_down, lens, fstop, margin):
    if not isinstance(who, list) or len(who) < 2:
        raise Mistake("camera two_shot needs \"who\" as a list of two names")
    eye, look = _fit(S, who, S.turned(S.V(0, -1, 0), angle), height, lens, margin, look_down)
    line = (look - eye).normalized()
    return lambda t: (eye + line * way * smooth(t / S.seconds), look, lens)


@camera("wide", "Episode 4 v3 (ep4.py: eye (1.35, -11, 4.15), look at (.42, .3, 3.0), lens 30, f/6)",
        "the whole place; locked, or a very slow push",
        eye=([1.35, -11.0, 4.15], None, None, "[x, y, z] in the room"), look=([.42, .3, 3.0], None, None, "[x, y, z] it looks at"),
        way=(0, 0, .9, "room units of slow push"), lens=(30, 24, 40, "millimetres"), fstop=(6, 2.8, 11, "smaller = softer background"))
def wide(S, eye, look, way, lens, fstop):
    a, b = S.V(*eye), S.V(*look)
    line = (b - a).normalized()
    return lambda t: (a + line * way * smooth(t / S.seconds), b, lens)


@camera("whip_turn", "cam_kit._whip (5 frames, overshoot 1.1 degrees that settles in 5 frames); the soft start is new",
        "looks at one person, whips round to another one at `at` and rests there. While it whips no face is judged",
        who=(None, "needed", None, "two names: from, to"), at=(None, "needed", None, "second at which the turn starts"),
        frames=(6, 5, 10, "length of the turn"), eye=(None, None, None, "[x, y, z] the camera turns on; free = in front of both"),
        look_down=(.42, 0, 1.0, "how far it looks under the faces"), lens=(45, 30, 70, "millimetres"), fstop=(3.6, 1.4, 11,
        "smaller = softer background"))
def whip_turn(S, who, at, frames, eye, look_down, lens, fstop):
    if not isinstance(who, list) or len(who) != 2:
        raise Mistake("camera whip_turn needs \"who\" as a list of two names: from, to")
    if not isinstance(at, (int, float)) or not 0 < at < S.seconds - frames / S.fps:
        raise Mistake(f"camera whip_turn: `at` is {at!r}, it must lie inside the shot of {S.seconds} s")
    a, b = (S.face(w) - S.V(0, 0, look_down) for w in who)
    place = S.V(*eye) if eye else (a + b) / 2 + S.V(.3, -7.0, 1.0)
    va, vb = a - place, b - place
    long = frames / S.fps
    settle = 5 / S.fps
    total = math.degrees(va.angle(vb))
    S.unseen = [(round(at * S.fps) + 1, round((at + long) * S.fps) + 2)]

    def path(t):
        u = (t - at) / long
        if u <= 0:
            k = 0.0
        elif u < 1:
            k = u * u * (3 - 2 * u)
        else:
            v = (t - at - long) / settle
            k = 1 + (1.1 / max(1.1, total) * math.sin(math.pi * v) * (1 - v) if v < 1 else 0)
        turn = va.rotation_difference(vb)
        axis, angle = turn.to_axis_angle()
        from mathutils import Quaternion
        d = Quaternion(axis, angle * k) @ va.normalized()
        return place, place + d * (va.length + (vb.length - va.length) * min(1, k)), lens
    path.focus = lambda t: who[0] if t < at + long * .5 else who[1]
    return path


def listing(markdown=False):
    """the list for the README, made from the code so that it cannot be out of date"""
    out = []
    for title, book in (("Movements", MOVES), ("Cameras", CAMERAS)):
        out.append(f"### {title}\n" if markdown else f"{title.upper()}")
        for name, m in book.items():
            out.append(f"**{name}**: {m['meaning']}. Source: {m['source']}.\n" if markdown else f"  {name}: {m['meaning']}\n      from {m['source']}")
            if m["needs"]:
                out.append(f"- needs: {', '.join(m['needs'])}" if markdown else f"      needs: {', '.join(m['needs'])}")
            for key, (normal, low, high, text) in m["values"].items():
                rng = ""
                if isinstance(low, (int, float)):
                    rng = f"{low} to {high}"
                elif isinstance(low, (list, tuple)):
                    rng = ", ".join(str(x) for x in low if x)
                usual = "must be given" if low == "needed" else "free" if normal is None else f"normal {normal}"
                line = f"{key}: {text} ({usual}{'; safe ' + rng if rng else ''})"
                out.append(f"- `{key}`: {line[len(key) + 2:]}" if markdown else f"        {line}")
            out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(listing("--markdown" in sys.argv))
