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
    return _register(MOVES, name, source, meaning, values, needs)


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
@move("lean_in", "move_kit.move \"lean\"; proven in Episode 2 (E2_v3/b7c/shots3.py) with 1 to 9 degrees",
      "leans towards the table and back; a minus value leans back",
      degrees=(6, -5, 10, "how far"), seconds=(.45, .25, 1.5, HOW_LONG), hold=(1.0, 0, 30, "seconds until the body goes back"))
def lean_in(S, p, at, degrees, seconds, hold):
    S.K.M.move(p.fig, "lean", at, degrees, seconds)
    S.K.M.move(p.fig, "lean", at + seconds + hold, 0, max(.5, seconds))


@move("flinch", "move_kit.react \"flinch\"; proven in Episode 2 (E2_v3/b7c/shots7.py) with .8",
      "a small start: hops, leans back, blinks", amount=(.8, .4, 1.0, "strength"), seconds=(.7, .6, 1.2, HOW_LONG))
def flinch(S, p, at, amount, seconds):
    S.K.M.react(p.fig, "flinch", at, amount, seconds)


@move("sigh", "move_kit.react \"sigh\"; proven in Episode 2 (E2_v3/b7c/shots7.py) with 1.3",
      "breathes in, then sinks and drops the head", amount=(1.0, .5, 1.4, "strength"), seconds=(1.6, 1.0, 2.5, HOW_LONG))
def sigh(S, p, at, amount, seconds):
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


@move("table_slam",
      "body: Episode 2 \"three\" (E2_v3/b7c/shots3.py: 9 degrees in .17 s, one hard nod); ease move_kit.slam; the hand itself: new numbers",
      "lifts the hand and brings it down flat. `at` is the moment of the HIT, so sound and picture meet",
      needs=("table",), side=(None, SIDE, None, "which hand"), height=(.55, .25, .8, "room units over the table"),
      lift=(.40, .30, 1.0, "seconds for lifting"), lean=(5, 0, 9, "degrees the body goes with it"))
def table_slam(S, p, at, side, height, lift, lean):
    M, a = S.K.M, p.actor
    down = .17
    if at - down - lift < 0:
        raise Mistake(f"table_slam of {p.name}: the hit at {at} s is too early, the hand needs {lift + down:.2f} s before it")
    for s in _sides(p, side):
        rest = a.last(s, 0)
        sx = 1 if s == "R" else -1
        up = dict(rest, W=rest["W"] + S.V(sx * .06, .10, height), Q=S.tip_up(p, rest["Q"], 28))
        a.to(s, at - down - lift, up, lift, "smooth", (0, 0, 0))
        a.to(s, at - down, dict(rest), down, "hit", (0, 0, 0))
    M.move(p.fig, "lean", at - down - lift, -.35 * lean, lift)
    M.move(p.fig, "lean", at - down, lean, down + .03, "snap")
    M.move(p.fig, "lean", at + .35, 0, .6)
    M.react(p.fig, "nod", at - .05, 1.0, .5)


def _out_and_back(S, p, at, side, pose, seconds, hold, both=False):
    for s in _sides(p, side, both):
        rest = p.actor.last(s, at)
        p.actor.to(s, at, dict(pose), seconds, "settle")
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
    _out_and_back(S, p, at, side, dict(at=aim, up=(0, .15, 1), pole=(.5, 0, -1), kind="point", loose=1.0), seconds, hold)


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
@move("step_to", "move_kit.walk; proven in Episode 1 (ep1_clips.py, clip8, Grandpa steps up)",
      "walks to a place; the standing foot does not slide. Only for people who stand",
      needs=("standing",), to=(None, "needed", None, "a mark of the room, or [x, y]"), face=(None, -360, 360,
      "degrees he is turned to at the end, 0 = towards us"),
      seconds=(None, .5, 20, "free = an easy pace"), style=("walk", ("walk", "stroll", "hurry"), None, "kind of walk"))
def step_to(S, p, at, to, face, seconds, style):
    goal = S.mark(to)
    S.K.M.walk(p.fig, goal, at, at + seconds if seconds else None, face=face, style=style)


@move("turn_body", "move_kit.turn_to; in the engine since Episode 1, not found in a finished shot",
      "turns on the spot with two small steps. Only for people who stand",
      needs=("standing",), to=(None, "needed", None, "a person, a prop, \"camera\", a point, or degrees (0 = towards us)"),
      seconds=(None, .25, 3, "free = by the size of the turn"))
def turn_body(S, p, at, to, seconds):
    goal = to if isinstance(to, (int, float)) else S.target(to)
    S.K.M.turn_to(p.fig, S.camera_place(at) if goal == "camera" else goal, at, seconds)


@move("stand_up", "move_kit.stand; exists in the engine, but NO finished shot uses it: look at it very carefully",
      "gets up from a free seat. Not from a booth: the legs would go through the table",
      needs=("seat without table",), seconds=(.8, .6, 1.6, HOW_LONG), forward=(.75, .3, 1.5, "room units he steps off the seat"))
def stand_up(S, p, at, seconds, forward):
    S.K.M.stand(p.fig, at, seconds, forward=forward)


# ------------------------------------------------------------------ cameras
def _ease(kind, u):
    return smooth(u) if kind == "soft" else 1 - (1 - max(0, min(1, u))) ** 1.8


def _still(eye, look, lens):
    return lambda t: (eye, look, lens)


@camera("close_up",
        "Episode 4 v5a (ep4.py: lens 86, 2.62 in front of the face, f/5); normal values here are looser (new numbers), so that the whole head fits",
        "locked: does not move. Face fills most of the width",
        who=(None, "needed", None, "whose face"), distance=(5.0, 2.4, 8, "room units from the face"), side=(-.10, -1.5, 1.5,
        "room units to the side"),
        height=(.17, -.6, 1.2, "room units over the middle of the face"), look_down=(.02, -.3, .5, "how far it looks under the middle of the face"),
        lens=(60, 45, 100, "millimetres"), fstop=(5, 2, 11, "smaller = softer background"))
def close_up(S, who, distance, side, height, look_down, lens, fstop):
    face = S.face(who)
    way = S.front(who)
    across = S.V(-way.y, way.x, 0)
    return _still(face + way * distance + across * side + S.V(0, 0, height), face - S.V(0, 0, look_down), lens)


@camera("slow_push", "motion_template.py and Episode 4 (c3m.py .55, c8m.py .80): eye (1.05, -7.6, 3.95), lens 40, f/3.6",
        "chest-up view that glides slowly towards the face",
        who=(None, "needed", None, "whose face"), way=(.45, 0, .9, "room units it moves during the shot; 0 = locked"),
        eye=(None, None, None, "[x, y, z] in the room; free = in front of the person as in Episode 4"), look_down=(.42, 0, 1.0,
        "how far it looks under the middle of the face"),
        lens=(40, 28, 70, "millimetres"), fstop=(3.6, 1.4, 11, "smaller = softer background"))
def slow_push(S, who, way, eye, look_down, lens, fstop):
    face = S.face(who)
    start = S.V(*eye) if eye else face + S.turned(S.front(who), 0) * 8.9 + S.V(.9, 0, .6)
    look = face - S.V(0, 0, look_down)
    line = (look - start).normalized()
    return lambda t: (start + line * way * smooth(t / S.seconds), look, lens)


def _fit(S, who, direction, height, lens, margin, look_down):
    """moves back along a direction until all heads are inside the picture"""
    faces = [S.face(w) for w in who]
    middle = sum(faces, S.V(0, 0, 0)) / len(faces)
    aspect = S.size[0] / S.size[1]
    half = 18 / lens * (aspect if aspect < 1 else 1)
    across = S.V(-direction.y, direction.x, 0).normalized()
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
