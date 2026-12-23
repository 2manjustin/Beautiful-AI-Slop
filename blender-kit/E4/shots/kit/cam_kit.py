"""cam_kit.py - automatic cameras and face light for ANY subjects, seats and rooms (no story, no segment numbers).

    sh = shot(kind, subjects, side="auto", S=None, move="none", ...)   kind: wide two_shot over_shoulder medium close_up insert
    light(S, subjects, mood, shot=sh)                                  mood: evening day night tense bright
    export_track(sh, "track.json", f0, f1)                             face boxes per frame, for finish_kit (crops, checks)

A subject is a Figure (needs .root .head .torso .hw .hh .hd, .props), or for `insert` any object / empty / point.
The camera stays level and uses lens shift for height, like F1-F3, so walls stay upright; only inserts tilt.
Everything is baked into plain camera keys: no constraints, drivers or handlers."""
import json, math, re
import bpy
from mathutils import Vector, Matrix
rad = math.radians
Z = Vector((0, 0, 1))
IGNORE = ("steam", "confetti", "dust", "spark", "smoke", "focus", "halo")          # see-through things never count as blocking
# lens candidates, margins (left/right, top, bottom as fraction of the frame), how far down the body, background blur (fraction of width)
BODY = (10, 32)      # the camera stands this many degrees off the body's own axis: no passport photos
KINDS = {
    "wide":     dict(lens=(38, 32, 28), mx=.09, top=.13, bot=.05, down="feet", blur=.0020, offs=(0, 14, -14, 28, -28, 42, -42)),
    "two_shot": dict(lens=(46, 42, 38), mx=.055, top=.075, bot=.0, down="waist", blur=.0034, offs=(0, 12, -12, 24, -24, 38, -38, 52, -52)),
    "medium":   dict(lens=(46, 50, 42), mx=.09, top=.09, bot=.0, down="waist", blur=.0044, offs=(22, -22, 32, -32, 12, -12, 45, -45, 0, 58, -58)),
    "close_up": dict(lens=(50, 58, 46), mx=.12, top=.045, bot=.0, down="collar", blur=.0085, offs=(18, -18, 28, -28, 10, -10, 40, -40, 0, 54, -54)),
    "over_shoulder": dict(lens=(50,), mx=.05, top=.08, bot=0, down="chest", blur=.0062, offs=()),
    "insert":   dict(lens=(62, 50, 42), mx=.16, top=.16, bot=.16, down="", blur=.0060, offs=(0, 15, -15, 30, -30, 50, -50))}


# ------------------------------------------------------------------ what is where
ROOT = re.compile(r"_root(\.\d+)?$"); HEAD = re.compile(r"_head(\.\d+)?$")
def _isroot(n): return bool(ROOT.search(n))
# upright pictures (Reels, Shorts): faces and signs stay between the app's title bar and its captions / buttons
SAFE = dict(top=.135, face=.62, low=.80, side=.06, buttons=(.86, .52))          # y of the top bar, lowest chin (subtitles sit at .64-.75), lowest useful thing, side edge, button column (x, from y)
TALL = {"wide": dict(mx=.10, sh=.02, bot=.12), "two_shot": dict(mx=.03, sh=-.10, offs=(0, 18, -18, 32, -32, 46, -46, 58, -58)), "medium": dict(mx=.09, sh=-.07), "close_up": dict(mx=.085, sh=-9, lens=(50, 46, 56)), "over_shoulder": {}, "insert": dict(mx=.085, top=.17, bot=.27)}


def kind_of(kind, aspect):
    k = dict(KINDS[kind], sh=.012)
    if aspect < 1: k.update(TALL[kind])
    return k


def _is_fig(s): return hasattr(s, "root") and hasattr(s, "head")
def _kids(o):
    out, st = [], [o]
    while st: q = st.pop(); out.append(q); st += q.children
    return out
def _top(o):
    while o.parent: o = o.parent
    return o
def _box(objs, tight=False):
    P = []
    for o in objs:
        if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render: M = o.matrix_world; P += [M @ Vector(c) for c in o.bound_box]
    return P
def _dir2(v): v = Vector((v.x, v.y, 0)); return v.normalized() if v.length > 1e-6 else Vector((0, -1, 0))


def measure(s):
    """world points of one subject now: head box, face samples, body heights, facing"""
    if not _is_fig(s):
        if isinstance(s, (tuple, list, Vector)) and len(s) == 3 and not hasattr(s[0], "matrix_world"): c = Vector(s); P = [c + Vector((a, b, d)) * .4 for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; return dict(kind="point", box=P, c=c, obj=None)
        P = _box(_kids(s)) or [s.matrix_world.translation + Vector((a, b, d)) * .4 for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        return dict(kind="object", box=P, c=sum(P, Vector()) / len(P), obj=s)
    M = s.head.matrix_world; R = M.to_3x3(); hw, hh, hd, ch = s.hw / 2, s.hh, s.hd / 2, getattr(s, "CH", .02)
    HB = [M @ Vector((a * hw, b * hd, ch + z * hh)) for a in (-1, 1) for b in (-1, 1) for z in (0, 1)]; kids = _kids(s.head); own = {o.name for o in kids}
    hair = _box(kids) or HB; zt = max(p.z for p in hair + HB); chin = min(p.z for p in HB); c = sum(HB, Vector()) / 8
    face = [M @ Vector((x * hw, -hd - .05, ch + z * hh)) for x, z in ((-.45, .52), (.45, .52), (0, .28), (0, .62), (-.6, .30), (.6, .30), (0, .12))]
    k = s.root.matrix_world.to_scale().x; tz = s.torso.matrix_world.translation; body = _box([o for o in _kids(s.torso) if o.name not in own]); th = getattr(s, "th", 1.6) * k; tw = max(.8, .72 * th) * .62; rt = s.torso.matrix_world.to_3x3() @ Vector((1, 0, 0)); rt = _dir2(rt) if Vector((rt.x, rt.y, 0)).length > .1 else Vector((1, 0, 0))
    sh = [s.torso.matrix_world @ Vector((a * tw / k, 0, th / k * z)) for a in (-1, 1) for z in (.96, .15)]
    hands = [o.matrix_world.translation + (o.matrix_world.to_3x3() @ Vector((0, 0, -.7))) for q, o in getattr(s, "props", {}).items() if q in ("handL", "handR")]
    return dict(kind="fig", front=M @ Vector((0, -hd, ch + hh * .5)), head=hair + HB, headbox=HB, c=c, chin=chin, top=zt, hh=zt - chin, face=face, n=_dir2(R @ Vector((0, -1, 0))), body=body, sh=sh, waist=tz.z + .18 * th, chest=tz.z + .52 * th, floor=s.root.matrix_world.translation.z, hands=hands, root=s.root.name, own=own, sub=s)


def samples(subjects, frames=None, n=5):
    """measure all subjects at n moments of the shot, so nobody leaves the frame while acting"""
    sc = bpy.context.scene; vl = bpy.context.view_layer
    if not frames: vl.update(); return [[measure(s) for s in subjects]]
    keep = sc.frame_current; out = []; a, b = frames
    for f in sorted({round(a + (b - a) * i / (n - 1)) for i in range(n)}): sc.frame_set(f); out.append([measure(s) for s in subjects])
    sc.frame_set(keep); key = lambda M: [tuple(round(x, 2) for p in ((m.get("head") or m["box"]) if m["kind"] == "fig" else m["box"]) for x in p) for m in M]; k0 = key(out[0])
    return out[:1] if all(key(M) == k0 for M in out[1:]) else out


def others(subjects):
    """head corner points of every other figure in the scene: [(root name, points)]"""
    mine = {s.root.name for s in subjects if _is_fig(s)}; out = []
    for o in bpy.data.objects:
        if o.type == "EMPTY" and _isroot(o.name) and o.name not in mine and not o.hide_render:
            h = next((q for q in _kids(o) if q.type == "EMPTY" and HEAD.search(q.name)), None)
            if h: out.append((o.name, _box(_kids(h))))
    return [q for q in out if q[1]]


class Blockers:
    """ray tests in the evaluated scene, with a memory of who owns what"""
    def __init__(s, clear_ok=True): s.sc = bpy.context.scene; bpy.context.view_layer.update(); s.dg = bpy.context.evaluated_depsgraph_get(); s.own = {}; s.off = set()
    def top(s, o):
        if o.name not in s.own: s.own[o.name] = _top(o).name
        return s.own[o.name]
    def ray(s, a, b, n=14):
        """objects crossed between a and b: [(object, distance)]"""
        d = b - a; L = d.length; out = []
        if L < 1e-4: return out
        d /= L; t = 0.0
        for _ in range(n):
            ok, loc, _, _, o, _ = s.sc.ray_cast(s.dg, a + d * t, d, distance=L - t)
            if not ok: break
            t = (loc - a).length + .0015; nm = o.name.lower()
            if not (o.hide_render or o.name in s.off or any(q in nm for q in IGNORE) or not o.visible_camera): out.append((o.original if hasattr(o, "original") else o, t))
            if t >= L: break
        return out


# ------------------------------------------------------------------ solving
class View:
    """camera pose. yaw 0 looks along +Y; pitch down is negative; sx, sy = lens shift; tangent space, y up"""
    def __init__(v, loc, yaw, lens, pitch=0.0, sx=0.0, sy=0.0, aspect=16 / 9):
        v.loc, v.yaw, v.lens, v.pitch, v.sx, v.sy, v.aspect = Vector(loc), yaw, lens, pitch, sx, sy, aspect; v.axes()
    def axes(v):
        cy, sy, cp, sp = math.cos(v.yaw), math.sin(v.yaw), math.cos(v.pitch), math.sin(v.pitch); v.r = Vector((cy, sy, 0)); v.f = Vector((-sy * cp, cy * cp, sp)); v.u = v.r.cross(v.f); T = 18 / v.lens; v.tx, v.ty = (T, T / v.aspect) if v.aspect >= 1 else (T * v.aspect, T)
        return v
    def proj(v, p):
        """0..1 picture coordinates (y down) and depth"""
        d = Vector(p) - v.loc; z = max(1e-3, d.dot(v.f)); big = 2 * max(v.tx, v.ty); return .5 + (d.dot(v.r) / z - v.sx * big) / (2 * v.tx), .5 - (d.dot(v.u) / z - v.sy * big) / (2 * v.ty), d.dot(v.f)
    def rect(v, P): q = [v.proj(p) for p in P]; return min(a[0] for a in q), min(a[1] for a in q), max(a[0] for a in q), max(a[1] for a in q)
    def ray(v, x, y, L=1.0): big = 2 * max(v.tx, v.ty); return (v.f + v.r * ((x - .5) * 2 * v.tx + v.sx * big) + v.u * ((.5 - y) * 2 * v.ty + v.sy * big)).normalized() * L
    def copy(v, **k): d = dict(loc=v.loc.copy(), yaw=v.yaw, lens=v.lens, pitch=v.pitch, sx=v.sx, sy=v.sy, aspect=v.aspect); d.update(k); return View(**d)


def solve(P, yaw, lens, aspect, cz=None, pitch=0.0, lead=0.0, far=0.0, eye=None):
    """closest camera of this direction that keeps every point inside its margins. P = [(point, left, right, top, bottom)] margins as fractions.
    cz = level camera at that height with lens shift; None = tilted camera, no shift"""
    v = View((0, 0, 0), yaw, lens, pitch, aspect=aspect); big = 2 * max(v.tx, v.ty)
    U = [(p.dot(v.r), p.dot(v.f), p.dot(v.u), v.tx * (1 - 2 * l), v.tx * (1 - 2 * r), v.ty * (1 - 2 * t), v.ty * (1 - 2 * b)) for p, l, r, t, b in P]; near = min(q[1] for q in U)
    def fit(c):
        lo = max(u - tr * (d - c) for u, d, w, tl, tr, tt, tb in U); hi = min(u + tl * (d - c) for u, d, w, tl, tr, tt, tb in U)
        if cz is not None: a = max((w - cz) / (d - c) - tt for u, d, w, tl, tr, tt, tb in U); b = min((w - cz) / (d - c) + tb for u, d, w, tl, tr, tt, tb in U); a, b = max(a, -.30 * big), min(b, .30 * big)
        else: a = max(w - tt * (d - c) for u, d, w, tl, tr, tt, tb in U); b = min(w + tb * (d - c) for u, d, w, tl, tr, tt, tb in U)
        return lo, hi, a, b
    a, b = near - 60, near - 1.2
    for _ in range(40):
        m = (a + b) / 2; q = fit(m)
        if q[0] <= q[1] and q[2] <= q[3]: a = m
        else: b = m
    c = a - far; lo, hi, s0, s1 = fit(c); cu = (lo + hi) / 2 + lead * (hi - lo) / 2; m = (s0 + s1) / 2
    if cz is not None and eye:       # eye = (points, wanted y): free room goes where the faces sit best
        q = eye[1] + (min(.09, max(0, .20 - eye[2] / (min(p.dot(v.f) for p in eye[0]) - c) / (2 * v.ty)) * 1.1) if v.aspect < 1 else 0)      # small figures in an upright picture sit lower, nearer the middle
        e = sum((p.dot(v.u) - cz) / (p.dot(v.f) - c) for p in eye[0]) / len(eye[0]) - (.5 - q) * 2 * v.ty; m = max(s0, min(s1, e))
    if cz is not None: v.sy = m / big; v.loc = v.r * cu + v.f * c; v.loc.z = cz
    else: v.loc = v.r * cu + v.f * c + v.u * m
    return v


def margins(kind, m, aspect, hud, subs):
    """points of one subject with the margins they must keep: (point, left, right, top, bottom)"""
    K = kind_of(kind, aspect); tall = aspect < 1; mx = K["mx"]; hl, hr, ht = ((.34, 0, 0), (0, .34, 0), (0, 0, .12 if tall else .20), (0, 0, 0))[{"left": 0, "right": 1, "top": 2}.get(hud, 3)]; low = (1 - SAFE["face"] if subs else .24) if tall else .20 if subs else .08
    mt = (SAFE["top"] if tall else K["top"]) + ht
    if m["kind"] != "fig": return [(p, mx * .8 + hl, mx * .8 + hr, mt, 1 - SAFE["low"] if tall else .06) for p in m["box"]]          # a thing that must be seen whole
    P = [(p, mx + hl, mx + hr, mt, low) for p in m["head"]]; z = {"feet": m["floor"], "waist": m["waist"], "collar": m["chin"] - .30 * m["hh"], "chest": m["chest"]}[K["down"]]; c = m["c"]
    P.append((Vector((c.x, c.y, z)), 0, 0, 0, K["bot"]))
    if kind != "close_up": P += [(p, K["sh"] + hl * .8, K["sh"] + hr * .8, 0, -9) for p in m["sh"]]
    if kind in ("wide", "medium") and not tall or kind == "wide": P += [(p, .03 + hl * .8, .03 + hr * .8, .03, -9) for p in m["hands"]]        # raised hands count for the top edge too
    return P


def _iou(a, b): w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1]); return max(0, w) * max(0, h) / max(1e-6, min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])))


def _pts(m):
    """16 points spread over a thing, seen across its two longest sides"""
    A, B = (Vector([f(p[i] for p in m["box"]) for i in range(3)]) for f in (min, max)); d = B - A; k = sorted(range(3), key=lambda i: -d[i])[:2]; out = []
    for a in (.05, .35, .65, .95):
        for b in (.08, .36, .64, .92): p = (A + B) / 2; p[k[0]] = A[k[0]] + d[k[0]] * a; p[k[1]] = A[k[1]] + d[k[1]] * b; out.append(p)
    return out


def gate(v, MS, B, main=None, whole=(), seen=.60, part=False):
    """HARD rules, at every sampled moment: each main face complete in the picture and at least 60 % free; each thing that was asked for complete and readable;
    whole things (a pennant, a poster) complete or clearly out of the picture. -> list of what is wrong, [] = good. part = over-the-shoulder: the near person may be cut"""
    out = []; lo = .012; roots = {m.get("root") for m in MS[0]}
    for M in (MS if len(MS) < 3 else (MS[0], MS[len(MS) // 2], MS[-1])):
        for i, m in enumerate(M):
            nm = m["root"][:-5] if m["kind"] == "fig" else getattr(m["obj"], "name", "point")
            if m["kind"] == "fig":
                if main is not None and i not in main: continue
                q = v.rect(m["head"]); d = (m["c"] - v.loc).dot(v.f)
                if d < .5 or min(q[0], q[1], 1 - q[2], 1 - q[3]) < lo: out.append(f"head cut off: {nm}")
                if m["n"].dot(_dir2(v.loc - m["c"])) < .30: out.append(f"face turned away: {nm}")
                free = sum(not any(t < (p - v.loc).length - .03 and o.name not in m["own"] for o, t in B.ray(v.loc, p)) for p in m["face"]) / len(m["face"])
                if free < seen: out.append(f"face covered: {nm} ({free:.0%} free)")
            elif m["obj"] is not None:
                q = v.rect(m["box"]); L_ = _pts(m); own = {o.name for o in _kids(m["obj"])}; hid = sum(any(t < (p - v.loc).length - .10 and o.name not in own for o, t in B.ray(v.loc, p)) for p in L_) / len(L_)
                if min(q[0], q[1], 1 - q[2], 1 - q[3]) < .005: out.append(f"thing cut off: {nm}")
                if hid > (.10 if "text" in m["obj"] else .45): out.append(f"thing covered: {nm} ({hid:.0%})")
    for o in whole:
        m = measure(o); q = v.rect(m["box"]); d = (m["c"] - v.loc).dot(v.f)
        if d < .5: continue
        a = max(0, min(1, q[2]) - max(0, q[0])) * max(0, min(1, q[3]) - max(0, q[1])) / max(1e-9, (q[2] - q[0]) * (q[3] - q[1]))
        if .04 < a < .985: out.append(f"half in the picture: {o.name}")
    return sorted(set(out))


def from_scene(name):
    """a figure in a scene that was only loaded from a file: everything cam_kit needs, measured from its meshes. name = "TEEN" for TEEN_root, TEEN_head .."""
    from types import SimpleNamespace as N; ob = bpy.data.objects; h, m = ob[f"{name}_head"], ob[f"{name}_headm"]; Mi = h.matrix_world.inverted(); q = [Mi @ (m.matrix_world @ Vector(c)) for c in m.bound_box]; e = [(min(p[i] for p in q), max(p[i] for p in q)) for i in range(3)]
    t = ob.get(f"{name}_torso") or h.parent; hs = {f"hand{s}": ob[f"{name}_hand{s}"] for s in "LR" if f"{name}_hand{s}" in ob}; return N(name=name, root=ob[f"{name}_root"], head=h, torso=t, hw=e[0][1] - e[0][0], hh=e[2][1] - e[2][0], hd=e[1][1] - e[1][0], CH=e[2][0], th=h.location.z if h.parent is t else 1.6, props=hs)


def judge(v, MS, B, main=None, wall=None, oth=(), cheat=0):
    """cost of a view + facts. MS = samples; main = indices whose face must read"""
    cost = 0; facts = dict(blocked={}, turn={}, clear=set(), cut=[]); idx = range(len(MS[0])) if main is None else main; roots = {m.get("root") for m in MS[0]}; pick = MS if len(MS) < 3 else (MS[0], MS[len(MS) // 2], MS[-1])
    for M in pick:
        R = {i: v.rect(M[i]["head"]) for i in range(len(M)) if M[i]["kind"] == "fig"}; D = {i: (M[i]["c"] - v.loc).dot(v.f) for i in R}
        for i in idx:
            m = M[i]
            if m["kind"] != "fig":
                L_ = _pts(m); own = {o.name for o in _kids(m["obj"])} if m["obj"] is not None and not _is_fig(m["obj"]) else set(); hid = sum(any(t < (p - v.loc).length - .12 and o.name not in own for o, t in B.ray(v.loc, p)) for p in L_) / len(L_); facts["blocked"][i] = max(facts["blocked"].get(i, 0), hid); tx = m["obj"] is not None and "text" in m["obj"]; cost += (9.0 if tx else 5.0) * max(0, hid - (0 if tx else .12))
                for p in L_:      # a lantern or a post in front of the thing that must be seen: out of the way
                    for o, t in B.ray(v.loc, p):
                        if o.name not in own and not _isroot(B.top(o)) and t < (p - v.loc).length - 1.3: facts["clear"].add(o.name)
                if m["obj"] is not None:
                    n_ = _face_of(m["obj"], m["box"])
                    if n_ is not None and abs(n_.z) < .6: cost += 7.0 * max(0, .78 - _dir2(v.loc - m["c"]).dot(_dir2(n_)))
                continue
            to = _dir2(v.loc - m["c"]); a = math.degrees(math.acos(max(-1, min(1, m["n"].dot(to))))); facts["turn"][i] = max(a, facts["turn"].get(i, 0)); a = max(min(a, 38), a - cheat); cost += (max(0, a - 38) / 26) ** 2 + (max(0, a - 80) / 12)
            if m.get("root") and len(R) == 1:
                q = bpy.data.objects[m["root"]].matrix_world.to_3x3() @ Vector((0, -1, 0)); q = math.degrees(math.acos(max(-1, min(1, _dir2(q).dot(to))))); facts["body"] = q; cost += 1.4 * max(0, BODY[0] - q) / BODY[0] + .5 * max(0, q - BODY[1]) / 20
            bad = fig = 0
            for p in m["face"]:
                L = (p - v.loc).length; hit = 0
                for o, t in B.ray(v.loc, p):
                    if t > L - .03 or o.name in m["own"]: continue
                    tp = B.top(o)
                    if tp == m["root"]: hit = max(hit, 1)             # own hand or a held prop
                    elif tp in roots or _isroot(tp): hit = 2
                    elif L - t > 1.3 and t < L * .92: facts["clear"].add(o.name); hit = max(hit, .25)
                    else: hit = max(hit, 1.6)
                bad += hit > .3; fig += hit
            facts["blocked"][i] = max(facts["blocked"].get(i, 0), bad / len(m["face"])); cost += 1.7 * fig / len(m["face"]) * (2 if i == 0 else 1)
            x0, y0, x1, y1 = R[i]; cut = max(0, -x0, -y0, x1 - 1, y1 - 1); cost += cut * 30
            if cut > .004 and i not in facts["cut"]: facts["cut"].append(i)
        for i in R:
            for j in R:
                if i < j: cost += 3.0 * max(0, _iou(R[i], R[j]) - .06)
        # things looming between the lens and the subjects
        near = (M[idx[0]]["c"] - v.loc).dot(v.f) if not D or M[idx[0]]["kind"] != "fig" and len(idx) == 1 else min(D.values()); seen = {}
        for gx in range(9):
            for gy in range(5):
                for o, t in B.ray(v.loc, v.loc + v.ray((gx + .5) / 9, (gy + .5) / 5, near * .62), 5):
                    tp = B.top(o)
                    if tp in roots: continue
                    if _isroot(tp): cost += .12; break
                    q = seen.setdefault(o.name, [0, 99]); q[0] += 1 / 45; q[1] = min(q[1], t)
        chin = min([m["chin"] for m in M if m["kind"] == "fig"] or [99]); high = {}
        for gx in range(9):
            for gy in range(9):
                for o, t in B.ray(v.loc, v.loc + v.ray((gx + .5) / 9, (gy + .5) / 9, near * .93), 6):
                    if B.top(o) not in roots and not _isroot(B.top(o)): high[o.name] = high.get(o.name, 0) + 1 / 81
        for n, k in high.items():
            if k > .10 and max(p.z for p in _box([bpy.data.objects[n]]) or [Vector((0, 0, -9))]) > chin + .4 and n not in seen: seen[n] = [k, 9]
        for n, (k, t0) in seen.items():
            if k > .07 or t0 < 1: facts["clear"].add(n)
            cost += min(.5, k * .8)
    # other people: whole, or out of the picture; never half a face at the edge, never bigger than the subject
    if v.aspect < 1:
        for i in idx:
            if MS[0][i]["kind"] == "fig": q = v.rect(MS[0][i]["head"]); cost += len(pick) * 1.8 * max(0, .32 - (q[2] - q[0])) / .32
    if any(m["kind"] != "fig" for m in MS[0]):
        for i in idx:
            if MS[0][i]["kind"] == "fig": q = v.rect(MS[0][i]["head"]); cost += len(pick) * 2.2 * max(0, .42 - (q[3] - q[1]) * (1.9 if v.aspect < 1 else 1))
    ref = max([v.rect(M[i]["head"])[3] - v.rect(M[i]["head"])[1] for M in MS[:1] for i in idx if M[i]["kind"] == "fig"] or [.35])
    for nm, H in oth:
        dz = min((p - v.loc).dot(v.f) for p in H)
        if dz < .5: continue
        q = v.rect(H); vis = max(0, min(1, q[2]) - max(0, q[0])) * max(0, min(1, q[3]) - max(0, q[1])) / max(1e-6, (q[2] - q[0]) * (q[3] - q[1]))
        if vis > .02: cost += len(pick) * (1.1 * min(1, 4 * vis * (1 - vis)) * min(1.5, (q[3] - q[1]) / .3) + 1.2 * max(0, (q[3] - q[1]) / ref - 1.15))
    if wall is not None: c = sum((m["c"] for m in MS[0]), Vector()) / len(MS[0]); cost += 1.6 * (1 - _dir2(Vector(wall) - c).dot(_dir2(v.f)))
    facts["cost"] = cost; return cost, facts


def _outside(g, cam, inside):
    """is the camera on the other side of this wall than the subject? (walls run along their own x axis)"""
    M = g.matrix_world.inverted(); return (M @ cam).y * (M @ inside).y < 0


def _under(MS):
    """what the wanted things lie or stand on (table, counter) must stay in the picture"""
    out = set(); T = [m for m in MS[0] if m["kind"] != "fig"]; L = [(min(p.z for p in m["box"]), m["c"]) for m in T]
    for o in bpy.data.objects:
        if L and o.type == "MESH" and not o.hide_render:
            q = _box([o])
            if q and any(-.25 < z - max(p.z for p in q) < .25 and min(p.x for p in q) < c.x < max(p.x for p in q) and min(p.y for p in q) < c.y < max(p.y for p in q) for z, c in L): out |= {k.name for k in _kids(_top(o))}
    return out


def _whole(names, MS):
    """a lantern or chair goes completely, not just the piece that was hit; ceiling and floor stay"""
    out = set(); hi = max(m.get("top", -9) for m in MS[0])
    for n in names:
        o = bpy.data.objects[n]; q = _box([o])
        if q and (min(p.z for p in q) > hi or max(p.z for p in q) < .3) and max(p.x for p in q) - min(p.x for p in q) > 9: continue
        g = [k for k in _kids(_top(o)) if k.type in ("MESH", "CURVE", "FONT")]; W = _box([k for k in g if "wire" not in k.name]); big = max((max(p[i] for p in W) - min(p[i] for p in W)) for i in range(3)) if W else 9
        out |= {k.name for k in g} if big < 3 else {n}
    return out


class Shot:
    def __init__(s, cam, view, end, frames, subjects, facts, kind, focus, main): s.cam, s.view, s.end, s.frames, s.subjects, s.facts, s.kind, s.focus, s.main = cam, view, end, frames, subjects, facts, kind, focus, main
    @property
    def dir(s): return _dir2(s.view.f)
    def __repr__(s): f = s.facts; return f"<{s.kind} lens {s.view.lens:.0f} cost {f['cost']:.2f} turn {[round(a) for a in f['turn'].values()]} blocked {[round(b, 2) for b in f['blocked'].values()]} cut {f['cut']} hidden {sorted(f['clear'])}>"


def fstop(lens, D, blur, near=None, far=None, keep=.0011):
    """aperture for a background blur of `blur` (fraction of picture width, 8 units behind); near/far = depth range of the faces that must stay sharp"""
    q = (lens / 1000) ** 2 / .036; n = q * 8 / (D + 8) / D / blur
    for d in (near, far):
        if d: n = max(n, q * abs(d - D) / d / D / keep)
    return max(.12, n)


def _apply(cam, v):
    cam.rotation_mode = "XYZ"; cam.location = v.loc; cam.rotation_euler = (math.pi / 2 + v.pitch, 0, v.yaw); d = cam.data; d.lens = v.lens; d.shift_x, d.shift_y = v.sx, v.sy; d.sensor_width = 36; d.sensor_fit = "AUTO"; d.clip_start = .05; d.clip_end = 300


def shot(kind, subjects, side="auto", S=None, move="none", frames=None, amount=None, aspect=None, hud=None, subs=True, lens=None, height=0.0, background=None, main=None, blur=None, clear=True, name=None, avoid=None, cheat=28, whip=1, view=None, whole=None, strict=False, verbose=True):
    """automatic camera.
    subjects   figures (over_shoulder: [who we see, whose shoulder]; insert: [thing, optional person looking at it])
    side       "auto" | "left" | "right" (which side of the subjects' facing / of the talking line the camera stands) | number = exact degrees off centre
    move       none | push | pull | zoom (lens only, camera still) | pan (first subject -> last; a single subject gets a slow drift) | drift
               whip_in | whip_out | whip_through (fast swing at the start / end / both; the blur is added in finishing from the track file). Two shots with
               whip_out -> whip_in read as one whip-pan. Join with a plus: "whip_in+push".   amount = strength (push .12 = 12 % closer)
    frames     (first, last): framing is checked over the whole action and the move is keyed over it
    hud        "left" | "right" | "top": keep that area free for a panel;  subs = keep faces off the subtitle strip
    background mark name of S, or a point, that should appear behind the subjects
    main       indices of subjects whose faces must read (default all);  aspect = width / height (default: render size);  height = raise/lower the camera
    cheat      heads seen from the side turn towards the lens by up to this many degrees (stage cheat, as in F1-F3); kept apart from the acting keys. 0 = off
    whip       swing direction of whip moves: 1 = the camera swings to the right, -1 = to the left
    view       (position, look-at point, lens[, fstop]): a frame somebody already chose; nothing is searched, moves, whips and the track work as usual
    whole      things that must be complete or clearly out of the picture (default: the room's pennant)
    HARD CHECK every frame offered here passes gate(): faces complete and 60 % free, things complete and readable. The search goes wider until that is true;
               facts["fails"] says what no camera could solve (then the staging must change); strict=True stops with an error instead
    avoid      a previous Shot: stay on the same side of the talking line (no jump over the axis)"""
    subjects = list(subjects) if isinstance(subjects, (list, tuple)) and not (len(subjects) == 3 and isinstance(subjects[0], (int, float))) else [subjects]
    sc = bpy.context.scene; r = sc.render
    for s_ in subjects:
        if _is_fig(s_): s_.head.delta_rotation_euler = (0, 0, 0)
    aspect = aspect or r.resolution_x / r.resolution_y; MS = samples(subjects, frames); B = Blockers(); oth = others(subjects); wall = S["marks"][background]["pos"] if isinstance(background, str) else background
    if kind == "over_shoulder" and len(subjects) < 2: kind = "medium"
    K = kind_of(kind, aspect); figs = [i for i, m in enumerate(MS[0]) if m["kind"] == "fig"]; best = None
    def consider(v, extra=0, mn=main):
        nonlocal best
        q, f = judge(v, MS, B, mn, wall, oth, cheat); q += extra
        if best is not None and q > best[0] + 1e-6: return
        f["fails"] = gate(v, MS, B, gm, whole); q += 60 * len(f["fails"])
        if best is None or q < best[0] - 1e-6: best = (q, v, f)
    if whole is None: whole = [S["pennant"]] if isinstance(S, dict) and S.get("pennant") is not None and not any(x is S["pennant"] for x in subjects) and kind != "insert" else []
    gm = ([i for i in (main if main is not None else figs) if i in figs] if kind not in ("insert", "over_shoulder") else [0] if MS[0][0]["kind"] == "fig" else [])
    consider.found = lambda: best is not None
    if view:
        a, b = Vector(view[0]), Vector(view[1]); d = b - a; v = View(a, math.atan2(-d.x, d.y), view[2], math.atan2(d.z, math.hypot(d.x, d.y)), aspect=aspect); consider(v, 0, main or figs or [0]); cheat = 0; main = main or figs
    elif kind == "insert" or not figs: _insert(MS, subjects, K, lens, aspect, consider, side, hud); main = [0]
    elif kind == "over_shoulder": main = [0]; _over(MS, K, lens, aspect, consider, side, subs, avoid, hud)
    else:
        M0 = MS[0]; F = [M0[i] for i in figs]; c = sum((m["c"] for m in F), Vector()) / len(F); n = sum((m["n"] for m in F), Vector()); ax = None
        if len(F) == 2:
            ax = _dir2(F[1]["c"] - F[0]["c"]); per = Vector((-ax.y, ax.x, 0)); g = per.dot(n); g_ = abs(g); per = per if g >= 0 else -per
            if avoid and len(avoid.subjects) > 1: q = avoid.view.loc - c; per = per if per.dot(q) > 0 else -per
            base = _dir2(per * 1.0 + _dir2(n) * (.55 if n.length > .5 else 0)) if n.length > .3 else per
            both = [base] if avoid or side != "auto" or g_ > .35 else [base, _dir2(-per)]
        else: base = _dir2(n) if n.length > .3 * len(F) ** .5 else _dir2(F[0]["n"])
        if len(F) != 2: both = [base]
        if side in ("left", "right") and ax is not None: q = Matrix.Rotation(rad(90 if side == "right" else -90), 3, "Z") @ ax; both = [_dir2(q)] if g_ < .35 else both          # which side of the line, seen from the first subject
        cz = sum((m["c"].z for m in F)) / len(F) + height + (.55 if kind == "wide" else -.05); things = len(MS[0]) > len(figs); ups = (0,) if height else (0, .8, 1.6, 2.4) if len(F) > 3 else (0, .5, 1.0, -.6) if things else (0,)
        if isinstance(side, (int, float)): offs = [side]
        else: offs = [o for o in K["offs"] if side == "auto" or len(F) == 2 or (o > 0) == (side == "right")]
        for L in ((lens,) if lens else K["lens"]):
            for bs, o, up in [(bs, o, up) for bs in both for o in offs for up in ups]:
                d = Matrix.Rotation(rad(o), 3, "Z") @ bs; yaw = math.atan2(d.x, -d.y); look = 0.0                # camera stands at c + d
                if len(F) == 1: rr = Vector((math.cos(yaw), math.sin(yaw), 0)); look = max(-1, min(1, F[0]["n"].dot(rr) * 1.6)) * (0 if things else 1)
                P = [q for M in MS for i in range(len(M)) for q in margins(kind, M[i], aspect, hud, subs)]; eye = ([M[i]["c"] for M in MS for i in figs], (.44 if hud == "top" else .37) if aspect < 1 else .42, max(M0[i]["hh"] for i in figs)) if kind != "wide" or aspect < 1 else None; near = K["offs"][0] if len(F) == 1 and o * K["offs"][0] > 0 else 0
                if things: near, eye = 0, None
                pre = .010 * abs(o - near) + .35 * (K["lens"].index(L) if L in K["lens"] and not things else 0) + (.10 if len(F) == 1 and look * o > 0 else 0) + .12 * abs(up)
                for ld in ((0,) if things else (.62 * look, -.35, .35, -.65, .65)): consider(solve(P, yaw, L, aspect, cz + up, lead=ld, eye=eye), pre + .16 * abs(ld - .62 * look))
            if best[0] < 1.0 and not things: break
    if best[0] >= 60 and not view and kind not in ("insert", "over_shoulder") and figs:      # nothing passed: look much further round, higher, lower and wider
        for L in ((lens,) if lens else (K["lens"][-1], 36, 32)):
            for o in (0, 20, -20, 40, -40, 60, -60, 80, -80, 100, -100):
                for up in (0, .8, 1.7, -.7):
                    d = Matrix.Rotation(rad(o), 3, "Z") @ both[0]; yaw = math.atan2(d.x, -d.y); P = [q for M in MS for i in range(len(M)) for q in margins(kind, M[i], aspect, hud, subs)]
                    for ld in (0, -.4, .4): consider(solve(P, yaw, L, aspect, cz + up, lead=ld, eye=None), .012 * abs(o) + .1 * abs(up) + .15 * abs(ld) + .02 * (46 - L))
            if best[0] < 60: break
    q, v, facts = best; facts["cost"] = q
    if facts["fails"]: print("   CAMERA CANNOT PASS:", kind, facts["fails"], flush=True)
    if facts["fails"] and strict: raise ValueError("no camera passes: " + "; ".join(facts["fails"]))
    # ---- hide what still stands in the way ("fly the wall out"); lights and reflections keep it
    if view:      # a chosen frame keeps its foreground; only what stands in front of a head goes
        facts["clear"] = {o.name for M in MS for m in M if m["kind"] == "fig" for p in [*m["head"], *m["face"], m["c"]] for q in (p, p - Z * m["hh"] * .45) for o, t in B.ray(v.loc, q) if t < (q - v.loc).length - .5 and not _isroot(B.top(o))}
    facts["clear"] = facts["clear"] if clear else set()
    if cheat and kind != "insert":
        for i in ([q for q in (0,) if q in figs] if kind == "over_shoulder" else figs):
            k = [(m["n"], _dir2(v.loc - m["c"])) for m in (M[i] for M in MS)]; g = [math.degrees(math.atan2(n.cross(t).z, n.dot(t))) for n, t in k]; a = min(g, key=abs)          # the least turned moment decides, so nobody overshoots
            if min(map(abs, g)) > 38 and (max(g) < 0 or min(g) > 0): subjects[i].head.delta_rotation_euler = (0, 0, rad(math.copysign(min(cheat, abs(a) - 36), a)))
        bpy.context.view_layer.update()
    facts["clear"] = _whole(facts["clear"], MS) - _under(MS)
    for w in (S or {}).get("walls", {}).values() if S else ():      # a wall goes as one piece, with what hangs on it
        g = getattr(w, "g", None); k = {o.name for o in _kids(g) if o.type in ("MESH", "CURVE", "FONT")} if g is not None else set()
        if g is not None and _outside(g, v.loc, MS[0][0]["c"]) and k & facts["clear"]: facts["clear"] |= k
    for nm in facts["clear"]: bpy.data.objects[nm].visible_camera = False
    cam = bpy.data.objects.new(name or f"cam_{kind}", bpy.data.cameras.new(name or f"cam_{kind}")); sc.collection.objects.link(cam); sc.camera = cam
    mi = [0] if kind in ("over_shoulder", "insert") else (main or figs); dep = [(M[i]["c"] - v.loc).dot(v.f) - (M[i]["sub"].hd / 2 * .8 if M[i]["kind"] == "fig" else 0) for M in MS for i in mi]; n0, n1 = min(dep), max(dep); foc = 2 * n0 * n1 / (n0 + n1)
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = foc; cam.data.dof.aperture_fstop = fstop(v.lens, foc, blur or K["blur"] * (.22 if kind == "over_shoulder" and len(MS[0]) > 1 and MS[0][1]["kind"] != "fig" else 1), n0, n1) if not view or len(view) < 4 else view[3]; _apply(cam, v); end = v
    parts = [q for q in (move or "none").replace(" ", "").split("+") if q != "none"]; wh = [q for q in parts if q.startswith("whip")]; slow = [q for q in parts if q not in wh]
    if slow: end = _move(cam, v, slow[0], amount, frames or (sc.frame_start, sc.frame_end), MS, mi, foc, kind, aspect, hud, subs)
    if wh: _whip(cam, v, end, wh[0], frames or (sc.frame_start, sc.frame_end), whip)
    s = Shot(cam, v, end, frames, subjects, facts, kind, foc, mi)
    if verbose: print("  ", s, flush=True)
    return s


def _over_thing(MS, lens, aspect, consider, side, subs, hud):
    t, o = MS[0][0], MS[0][1]; ax = _dir2(t["c"] - o["c"]); per = Vector((-ax.y, ax.x, 0)); tall = aspect < 1; ys = (.50, .42) if tall and subs else (.56, .48)
    for sg in {"left": (1,), "right": (-1,)}.get(side, (1, -1)):
        for az in (18, 40, 62, 84, 104, 122):      # from right behind the shoulder round to beside it
            for back in (1.7, 2.4, 3.2, 4.2):
                for up in (.3, .9, 1.6, 2.4, 3.2):
                    loc = o["c"] + Matrix.Rotation(rad(180 + sg * az), 3, "Z") @ ax * back + Z * up; off = 0; d = t["c"] - loc; h = Vector((d.x, d.y, 0)).length; base = View(loc, math.atan2(-d.x, d.y), 45, math.atan2(d.z, h), aspect=aspect)
                    q = [((p - loc).dot(base.r), (p - loc).dot(base.f)) for p in t["box"]]; wd = max(a / max(.2, b) for a, b in q) - min(a / max(.2, b) for a, b in q); L = lens or max(24, min(75, 36 * (.62 if tall else .40) / wd * (aspect if tall else 1)))
                    for y in ys:
                        for x in (.5, .5 + .12 * sg):
                            v = base.copy(lens=L); v.yaw += math.atan((x - .5) * 2 * v.tx); v.pitch += math.atan((y - .5) * 2 * v.ty); v.axes(); a, b = v.rect(o["head"]), v.rect(t["box"]); vis = max(0, min(1, a[2]) - max(0, a[0])) * max(0, min(1, a[3]) - max(0, a[1])); lim = SAFE["face"] if tall and subs else .80 if subs else .92
                            ex = .006 * az + 14 * max(0, .055 - vis) + 4 * max(0, vis - .30) + 4 * _iou(a, b) + 6 * max(0, b[3] - lim) + 6 * max(0, .04 - b[0]) + 6 * max(0, b[2] - .96) + 1.2 * max(0, .5 - (b[2] - b[0])) + 2.0 * max(0, -v.pitch - rad(46)) + 3.0 * max(0, rad(18) - max(0, -v.pitch)) + (.4 if L <= 25 else 0) + (1.0 if any((p - loc).dot(v.f) < .45 for p in o["head"]) else 0)
                            if hud == "top": ex += 3 * max(0, .27 - a[1]) * (a[3] > 0)
                            if ex < 4: consider(v, ex, [0])
    if not consider.found(): consider(base, 9, [0])


def _past_thing(MS, lens, aspect, consider, side, subs, hud):
    """a thing big in the foreground, the person it matters to further back (across the room or the table)"""
    o, t = MS[0][0], MS[0][1]; ax = _dir2(t["c"] - o["c"]); per = Vector((-ax.y, ax.x, 0)); tall = aspect < 1; big = max((p - t["c"]).length for p in t["box"])
    for sg in {"left": (1,), "right": (-1,)}.get(side, (1, -1)):
        for back in (1.8, 2.6, 3.6, 5.0):
            for off in (0, .5, 1.1, 1.8):
                for up in (.7, 1.1, 1.6, 2.2, 2.9):
                    loc = t["c"] + ax * (back + big) + per * sg * off + Z * up; d = o["c"] - loc; yaw = math.atan2(-d.x, d.y)
                    for L in ((lens,) if lens else (32, 38, 46, 56)):
                        v = View(loc, yaw, L, 0, aspect=aspect); q = v.proj(o["c"]); y = .36 if hud == "top" else .30
                        k = 2 * max(v.tx, v.ty); v.sy += (y - q[1]) * 2 * v.ty / k; v.axes(); a, b = v.rect(o["head"]), v.rect(t["box"]); 
                        if b[1] < a[3]: continue
                        mid = (min(a[0], b[0]) + max(a[2], b[2])) / 2; v.sx += (mid - .5) * 2 * v.tx / k; v.axes(); a, b = v.rect(o["head"]), v.rect(t["box"]); lim = SAFE["low"] if tall else .95
                        ex = 6 * max(0, .03 - b[0]) + 6 * max(0, b[2] - .97) + 6 * max(0, b[3] - lim) + 3 * max(0, (.42 if tall else .24) - (b[2] - b[0])) + 1.5 * max(0, .12 - (a[3] - a[1])) + 8 * (max(0, .06 - a[0]) + max(0, a[2] - .94)) + 1.5 * max(0, .10 - (b[3] - b[1])) + .05 * off
                        if ex < 2.5: consider(v, ex, [0, 1])
    if not consider.found(): consider(View(t["c"] + ax * 5 + Z * 1.2, math.atan2(ax.x, -ax.y), 38, 0, aspect=aspect), 9, [0])


def _over(MS, K, lens, aspect, consider, side, subs, avoid, hud=None):
    if MS[0][0]["kind"] != "fig": return _over_thing(MS, lens, aspect, consider, side, subs, hud)
    if MS[0][1]["kind"] != "fig": return _past_thing(MS, lens, aspect, consider, side, subs, hud)
    t, o = MS[0][0], MS[0][1]; ax = _dir2(t["c"] - o["c"]); per = Vector((-ax.y, ax.x, 0)); gap = Vector((t["c"].x - o["c"].x, t["c"].y - o["c"].y, 0)).length; sides = {"left": (1,), "right": (-1,)}.get(side, (1, -1)); tall = aspect < 1
    if avoid and len(avoid.subjects) > 1: sides = (1 if (avoid.view.loc - o["c"]).dot(per) > 0 else -1,)
    for sg in sides:
        for back in (2.6, 3.4, 4.4, 5.6):
            for off in (.7, 1.0, 1.35, 1.75, 2.2, 2.8, 3.5, 4.3):
                loc = o["c"] - ax * back + per * sg * off; loc.z = max(o["c"].z, t["c"].z) + .22; d = _dir2(t["c"] - loc); D = (t["c"] - loc).dot(d); T = (.27 if tall else .40)
                want = t["hh"] / D / T; half = want / 2; L = lens or max(30, min(95, 18 / half / (aspect if aspect >= 1 else 1))); yaw = math.atan2(-d.x, d.y); v = View(loc, yaw, L, aspect=aspect)
                T0 = View(loc, yaw, L, aspect=aspect); left = sum(T0.rect(o["head"])[::2]) < 1; big = 2 * max(v.tx, v.ty)
                for x in ((.54, .60, .66, .72) if left else (.46, .40, .34, .28)):
                    if hud == "right" and x > .62 or hud == "left" and x < .38: continue
                    v = T0.copy(yaw=yaw + math.atan((x - .5) * 2 * T0.tx)); y = v.proj(t["c"])[1]; v.sy = max(-.28, min(.28, ((.37 if tall else .40) - y) * 2 * v.ty / big))
                    a = v.rect(o["head"]); b = v.rect(t["head"]); w = max(1e-6, a[2] - a[0]); vis = max(0, min(1, a[2]) - max(0, a[0]))
                    # a slice of the near head and shoulder (18-26 % of the width), not the whole head, clear of the far face
                    ex = 1.6 * max(0, vis - (.34 if tall else .26)) / .1 + 2.0 * max(0, (.22 if tall else .14) - vis) / .14 + .7 * max(0, vis / w - .75) + 8 * _iou(a, b) + .8 * max(0, abs(b[3] - b[1] - T) - .06) / .1 + 5 * max(0, b[3] - (SAFE["face"] if tall else .80 if subs else .92)) + 8 * max(0, (SAFE["top"] + (.12 if hud == "top" else 0) if tall else .03) - b[1]) + .5 * abs(x - .5)
                    consider(v, ex, [0])


def _face_of(ob, P):
    """direction a flat thing (sign, screen, clock) faces, or None"""
    Mi = ob.matrix_world.inverted(); q = [Mi @ p for p in P]; ext = [(max(a[i] for a in q) - min(a[i] for a in q)) * ob.matrix_world.to_scale()[i] for i in range(3)]; i = ext.index(min(ext))
    if ext[i] >= .30 * sorted(ext)[1]: return None
    e = Vector((0, 0, 0)); e[i] = 1 if i == 2 else -1; return (ob.matrix_world.to_3x3() @ e).normalized()


def _insert(MS, subjects, K, lens, aspect, consider, side, hud):
    m = MS[0][0]; P = [p for M in MS for p in M[0]["box"]]; c = sum(P, Vector()) / len(P); nrm = Vector((0, 0, 1)); who = MS[0][1] if len(MS[0]) > 1 and MS[0][1]["kind"] == "fig" else None; ob = m["obj"]
    if ob is not None: nrm = _face_of(ob, P) or nrm
    flat = abs(nrm.z) > .6; base = _dir2(who["c"] - c) if who is not None and flat else (_dir2(nrm) if not flat else Vector((0, -1, 0)))
    if who is not None and flat: base = _dir2(base)
    hl, hr, ht = ((.34, 0, 0), (0, .34, 0), (0, 0, .2), (0, 0, 0))[{"left": 0, "right": 1, "top": 2}.get(hud, 3)]; pts = [(p, K["mx"] + hl, K["mx"] + hr, K["top"] + ht * (.6 if aspect < 1 else 1), K["bot"]) for p in P]
    for L in ((lens,) if lens else K["lens"][:2]):
        for o in ([side] if isinstance(side, (int, float)) else K["offs"] + ((75, -75, 105, -105, 140, -140, 180) if flat else ())):
            for pt in ((-74, -58, -44, -32) if flat else (-14 - 60 * max(0, nrm.z), -6)):
                d = Matrix.Rotation(rad(o), 3, "Z") @ base; v = solve(pts, math.atan2(d.x, -d.y), L, aspect, None, rad(pt)); hid = 0
                consider(v, .006 * abs(o) + _covered(v, P, c, ob) + {-32: .2, -74: .25}.get(pt, 0) + (0 if L == K["lens"][0] else .3), [])


def _covered(v, P, c, ob):
    B = Blockers(); own = {o.name for o in _kids(ob)} if ob is not None else set(); n = 0; T = [c] + [c.lerp(p, .7) for p in P[:8]]
    for p in T: L = (p - v.loc).length; n += any(t < L - .12 and o.name not in own for o, t in B.ray(v.loc, p))
    return 4.0 * n / len(T)


def _whip(cam, v0, v1, mode, fr, sg, n=5, deg=75):
    """swing in (settles with a tiny overshoot) and/or out (accelerates away). Keys on every frame, so nothing depends on curve types"""
    a, b = fr; big = {}
    if mode in ("whip_in", "whip_through"):
        for i in range(n + 5): x = i / n; big[a + i] = -sg * rad(deg) * (1 - x) ** 2.4 if i < n else sg * rad(1.1) * math.sin((i - n + 1) / 5 * math.pi) * (1 - (i - n) / 5)
    if mode in ("whip_out", "whip_through"):
        for i in range(n + 1): big[b - i] = sg * rad(deg) * ((n - i) / n) ** 2.4
    if v0 is v1: cam.keyframe_insert("rotation_euler", frame=a); cam.keyframe_insert("rotation_euler", frame=b)
    sc = bpy.context.scene; keep = sc.frame_current; base = {}
    for f in range(a, b + 1): sc.frame_set(f); base[f] = cam.rotation_euler.z
    for f in range(a, b + 1): cam.rotation_euler.z = base[f] + big.get(f, 0); cam.keyframe_insert("rotation_euler", index=2, frame=f)
    sc.frame_set(keep)


def ride(frames, move="push", amount=.10, anchor="end", subjects=(), whole=(), cam=None, view=None, name="ride", whip=1, main=None, S=None, seen=.60, deg=75):
    """movement INTO (anchor="end") or OUT OF (anchor="start") a frame that is already approved. cam = that camera (default: the scene's), or view = (position, look-at, lens[, fstop]).
    move: none | push | pull | zoom | drift, joined with whip_in / whip_out / whip_through: "whip_in+push". amount .10 = 10 % of the way to the first subject, .02-.05 = just alive.
    The camera rides on the line to the face without turning, so the face keeps its place in the picture while the room slides. Speed eases in and out.
    Before anything is keyed the whole way is checked: nothing nearer than .6 to the lens, nothing crossed, and gate() at start, middle and end; the way gets shorter until all of it passes.
    -> facts dict(amount, fails, path)"""
    sc = bpy.context.scene; r = sc.render; asp = r.resolution_x / r.resolution_y; bpy.context.view_layer.update(); a, b = frames; subjects = list(subjects); main = list(range(len(subjects))) if main is None else main; old = cam or sc.camera; od = old.data.dof
    if view: e, t = Vector(view[0]), Vector(view[1]); d = t - e; v = View(e, math.atan2(-d.x, d.y), view[2], math.atan2(d.z, math.hypot(d.x, d.y)), aspect=asp)
    else: v = view_now(old, asp)
    M = samples(subjects, frames)[0] if subjects else []; c = sum((M[i]["c"] for i in main), Vector()) / len(main) if main and M else v.loc + v.f * 8; D = (c - v.loc).length; B = Blockers(); MS = samples(subjects, frames) if subjects else []
    foc = (v.f.dot(od.focus_object.matrix_world.translation - v.loc) if od.focus_object else od.focus_distance) if not view else v.f.dot(c - v.loc); fst = view[3] if view and len(view) > 3 else od.aperture_fstop
    parts = [q for q in move.replace(" ", "").split("+") if q and q != "none"]; wh = "whip_through" if {"whip_in", "whip_out"} <= set(parts) else next((q for q in parts if q.startswith("whip")), None); slow = next((q for q in parts if not q.startswith("whip")), None); k = amount
    def at(k, q):      # q 0..1 = place on the way
        u = (q - 1 if anchor == "end" else q) * k * (-1 if slow == "pull" else 1)
        if slow == "zoom": return v.copy(lens=v.lens * (1 + u))
        if slow == "drift": return v.copy(loc=v.loc + v.r * D * u * .5)
        return v.copy(loc=v.loc + (c - v.loc) * u)
    def near(w, R=.6):      # anything around the lens, or a hanging thing just in front of it
        n = [Vector((x, y, z)).normalized() * R for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z] + [w.ray(x, y, 1.1) for x in (.05, .5, .95) for y in (.05, .5, .95)]; return sorted({o.name for d in n for o, t in B.ray(w.loc, w.loc + d, 3)})
    def bad(k):
        W = [at(k, q / 8) for q in range(9)]; f = [f"too near the lens: {n}" for w in W[::2] for n in near(w)] + [f"crosses: {o.name}" for p, q in zip(W, W[1:]) if (q.loc - p.loc).length > 1e-3 for o, t in B.ray(p.loc, q.loc, 3)]
        for q in (0, .5, 1): f += gate(at(k, q), MS, B, main, whole, seen) if subjects else []
        w0 = wallshare(at(0, 0))
        for q in (0, .5): f += ["a wall or post covers more of the picture than in the approved frame"] if wallshare(at(k, q)) > w0 + .05 else []
        return sorted(set(f))
    def wallshare(w):      # share of the picture filled by something that stands well in front of the first face
        g = [(x / 8 + .06, y / 8 + .06) for x in range(8) for y in range(8)]; m = [o for o in (B.ray(w.loc, w.ray(x, y, .72 * D)) for x, y in g)]; return sum(any(t > .05 for _, t in q) for q in m) / len(m)
    own = set(bad(0)); f = bad(k) if slow else sorted(own)      # what the approved frame itself does is reported, not changed
    while slow and set(f) - own and k > .012: k *= .8; f = bad(k)
    if set(f) - own: slow = None; k = 0; f = sorted(own)
    n = bpy.data.objects.new(name, bpy.data.cameras.new(name)); sc.collection.objects.link(n); n.data.sensor_width = 36; sc.camera = n; n.data.clip_start = .05; d = n.data.dof; d.use_dof = True; d.aperture_fstop = fst
    for i in range(a, b + 1):
        q = (i - a) / max(1, b - a); q = .35 * q + .65 * q * q * (3 - 2 * q); w = at(k, q) if slow else v; _apply(n, w); n.keyframe_insert("location", frame=i); n.keyframe_insert("rotation_euler", frame=i); n.data.lens = w.lens; n.data.keyframe_insert("lens", frame=i)
        d.focus_distance = foc - (w.loc - v.loc).dot(v.f); d.keyframe_insert("focus_distance", frame=i)
    if wh: _whip(n, v, None, wh, (a, b), whip, deg=deg)
    return dict(cam=n, amount=round(k, 3), fails=f, path=round(D * k, 2) if slow else 0, subjects=subjects, main=main, frames=(a, b))


def ride_track(x, path=None, texts=(), step=1):
    """export_track for a ride(): faces, things, covered share and swing of every frame, for finish_kit"""
    from types import SimpleNamespace as N; return export_track(N(cam=x["cam"], subjects=x["subjects"], main=x["main"], kind="ride", facts=dict(clear=[]), frames=x["frames"]), path, *x["frames"], step=step, texts=texts)


def _move(cam, v, move, amount, fr, MS, mi, foc, kind, aspect, hud, subs):
    a, b = fr; v0, v1 = v, v; f0 = f1 = foc
    heads = [p for M in MS for i in mi for p in (M[i]["head"] if M[i]["kind"] == "fig" else M[i]["box"])]; rest = [p for M in MS for m in M if m["kind"] != "fig" for p in m["box"]] if kind != "over_shoulder" else []
    low = ((SAFE["face"] + .05 if kind != "insert" else SAFE["low"]) if aspect < 1 else .86 if subs else .97); top = (SAFE["top"] - .04 + (.10 if hud == "top" else 0) if aspect < 1 else .012); v.axes(); r0 = v.rect(heads)
    def ok(w):          # faces and things that were whole stay whole; nothing gets worse than it was
        q = w.rect(heads); g = q[0] > min(.015, r0[0] - .001) and q[1] > min(top, r0[1] - .001) and q[2] < max(.985, r0[2] + .001) and q[3] < max(low, r0[3] + .001)
        if rest: z = w.rect(rest); g = g and z[0] > .004 and z[2] < .996 and z[1] > (.09 if aspect < 1 else .005) and z[3] < .985
        return g
    if move in ("push", "pull"):
        k = amount if amount is not None else .12; tight = v.rect(heads)
        if move == "push":       # aim at the faces: slide sideways too, so they end centred, not cut
            c = sum((M[i]["c"] for M in MS for i in mi), Vector()) / (len(MS) * len(mi))
            while True:
                lat = (c - v.loc).dot(v.r) - v.sx; w = v.copy(loc=v.loc + v.f * foc * k + v.r * lat * k * .8); w.sy = v.sy * (1 - k) if v.pitch == 0 else v.sy; w.axes()
                if ok(w) or k < .02: break
                k *= .8
            v1 = w; f1 = foc * (1 - k)
        else: v0 = v; v1 = v.copy(loc=v.loc - v.f * foc * k); f1 = foc * (1 + k)
    elif move == "zoom":
        k = amount if amount is not None else .14; tight = 0
        while True:
            w = v.copy(lens=v.lens * (1 + k)); y = v.proj(sum((M[i]["c"] for M in MS for i in mi), Vector()) / (len(MS) * len(mi)))
            w.sx = v.sx * (1 + k); w.sy = v.sy * (1 + k); hx, hy = (y[0] - .5) * k, (y[1] - .5) * k; big = 2 * max(w.tx, w.ty); w.sx += hx * .6 * 2 * w.tx / big; w.sy -= hy * .6 * 2 * w.ty / big; w.axes()
            if ok(w) or k < .02: break
            k *= .8
        v1 = w
    elif move in ("pan", "drift"):
        figs = [i for i in mi]
        if len(figs) > 1 and move == "pan":
            c0, c1 = MS[0][figs[0]]["c"], MS[-1][figs[-1]]["c"]; q = v.copy(lens=v.lens * (amount or 1.35)); out = []
            for c in (c0, c1): d = c - q.loc; w = q.copy(yaw=math.atan2(-d.x, d.y)); w.sy = max(-.28, min(.28, w.sy + (.42 - w.proj(c)[1]) * 2 * w.ty / (2 * max(w.tx, w.ty)))); out.append((w, (c - w.loc).dot(w.f)))
            (v0, f0), (v1, f1) = out
            v1.yaw = v0.yaw + (v1.yaw - v0.yaw + math.pi) % (2 * math.pi) - math.pi; v1.axes()
        else:
            k = rad(amount if amount is not None else 5); c = MS[0][mi[0]]["c"]; R = lambda t: Matrix.Rotation(t, 3, "Z"); g = lambda t: v.copy(loc=c + R(t) @ (v.loc - c), yaw=v.yaw + t); v0, v1 = g(-k / 2), g(k / 2)
    for fr_, w, fo in ((a, v0, f0), (b, v1, f1)):
        _apply(cam, w); cam.data.dof.focus_distance = fo
        for p in ("location", "rotation_euler"): cam.keyframe_insert(p, frame=fr_)
        for p in ("lens", "shift_x", "shift_y", "dof.focus_distance"): cam.data.keyframe_insert(p, frame=fr_)
    _apply(cam, v0); cam.data.dof.focus_distance = f0; return v1


# ------------------------------------------------------------------ light
# The approved light of F1-F3 (room.light_rig: key 470-640, fill 640-740, rim 280). A mood only shifts colour and level a little: faces stay as readable as in the floor frames.
MOODS = {   # key, fill, rim energy; colours; key height / side; ambient colour + strength; room spots; other room lamps
    "evening": dict(key=500, fill=640, rim=280, kc=(1, .94, .86), fc=(1, .92, .86), rc=(1, .84, .70), up=7.5, off=3.5, amb=(.62, .36, .20), a=.36, spot=.5, room=.30),
    "day":     dict(key=520, fill=680, rim=270, kc=(1, .96, .90), fc=(1, .95, .91), rc=(1, .90, .80), up=7.5, off=3.5, amb=(.66, .46, .32), a=.40, spot=.5, room=.30),
    "rush":    dict(key=520, fill=660, rim=300, kc=(1, .94, .85), fc=(1, .92, .85), rc=(1, .82, .66), up=7.5, off=4.0, amb=(.64, .38, .22), a=.38, spot=.55, room=.32),
    "closed":  dict(key=480, fill=560, rim=300, kc=(1, .90, .77), fc=(1, .87, .76), rc=(1, .78, .58), up=7.0, off=5.0, amb=(.48, .29, .18), a=.30, spot=.5, room=.30),
    "night":   dict(key=470, fill=540, rim=360, kc=(1, .90, .78), fc=(.90, .89, .96), rc=(.72, .80, 1), up=7.0, off=5.5, amb=(.38, .28, .26), a=.30, spot=.5, room=.30),
    "tense":   dict(key=560, fill=470, rim=420, kc=(1, .92, .83), fc=(1, .89, .84), rc=(1, .74, .58), up=6.5, off=6.5, amb=(.52, .31, .21), a=.30, spot=.45, room=.30)}
MOODS["bright"] = MOODS["day"]


def _room_light(SK, S, subjects, shot, gain, side):
    """set_kit.light() of the room (one approved light), turned down only when somebody of a group stands nearer to a lamp than the middle of the group"""
    ms = [measure(s) for s in (subjects if isinstance(subjects, (list, tuple)) else [subjects])]; ms = [m for m in ms if m["kind"] == "fig"] or ms; bpy.context.view_layer.update(); cam = shot.view.loc if shot else bpy.context.scene.camera.matrix_world.translation.copy()
    face = [m.get("front", m["c"]) for m in ms]; mid = sum(face, Vector()) / len(face); key, fill, rim, _ = SK.MOOD[S["mood"]]["rig"]
    for o in [o for o in bpy.data.objects if o.get("face_light")]: d = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.lights.remove(d)
    L = SK.light(S, cam, mid, key=key, fill=fill, rim=rim, side=side); bpy.context.view_layer.update()
    for o, nm in zip(L, ("key", "fill", "rim")):
        o["face_light"] = True; g = 1.0
        if len(face) > 1 and nm != "rim": p = o.matrix_world.translation; g = max(.55, min(1, min((q - p).length_squared for q in face) / (mid - p).length_squared) * (.88 if len(face) > 3 else 1))
        o.data.energy *= g * gain
    return dict(zip(("key", "fill", "rim"), L))


def scale_light(gain):
    """the factor of finish_kit.light_gain() on the lamps for faces that are already in the scene (key and fill; the rim stays). Works on set_kit.light() and light() scenes"""
    n = 0
    for o in bpy.data.objects:
        if o.type == "LIGHT" and any(q in o.name.lower() for q in ("key", "fill")) and "kitchen" not in o.name: o.data.energy *= gain; n += 1
    return n


def light(S=None, subjects=(), mood="evening", shot=None, gain=1.0, side="auto", ambient=True, spread=None, **over):
    """key, fill and rim that travel with the camera, so faces get the F1-F3 look from any angle. Adds three lamps (and removes the ones it made before).
    Room lamps stay as the set built them, except that lanterns and ceiling spots touching a head are turned down.
    Walls, posts or booths between a lamp and a face are taken out of that lamp's shadow only (light linking)."""
    import sys; SK = sys.modules.get("set_kit")
    if isinstance(S, dict) and S.get("mood") and hasattr(SK, "light") and not over: return _room_light(SK, S, subjects, shot, gain, -1 if side == "auto" else side)
    k = dict(MOODS.get(mood, MOODS["evening"])); k.update(over); bpy.context.view_layer.update(); subjects = list(subjects) if isinstance(subjects, (list, tuple)) else [subjects]; ms = [measure(s) for s in subjects]; figs_ = [m for m in ms if m["kind"] == "fig"] or ms; c = sum((m["c"] for m in figs_), Vector()) / len(figs_); f = shot.dir if shot else _dir2(bpy.context.scene.camera.matrix_world.to_3x3() @ Vector((0, 0, -1))); r = Vector((f.y, -f.x, 0))
    for o in [o for o in bpy.data.objects if o.get("face_light")]: d = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.lights.remove(d)
    if side == "auto":      # from the side the faces look to
        g = sum(m["n"].dot(r) for m in ms if m["kind"] == "fig"); side = 1 if g > .12 else -1
    far = spread or (2.0 if shot and shot.kind == "over_shoulder" and sum(m["kind"] == "fig" for m in ms) > 1 else 1.0)      # lamps this much farther (and bigger, stronger): the same light at the subject, but near figures do not burn
    if shot and shot.kind == "over_shoulder": c = ms[0]["c"]
    aim = c - Vector((0, 0, .6)); B = Blockers(); out = {}
    ref = Vector((0, 0, .6)); near = {}      # somebody standing nearer to a lamp than the subject's middle: that lamp goes down until this face gets no more light than the approved one
    for nm, off in (("key", -f * 10 + r * side * k["off"] + Z * k["up"]), ("fill", -f * 9 - r * side * 7 + Z * 2.2)):
        g = lambda p, n: max(.05, (off * far - p).normalized().dot(n)) / (off * far - p).length_squared
        near[nm] = min([1.0] + [1.04 * g(ref, -f) / max(1e-9, g(m["c"] - aim, m["n"])) for m in figs_ if m["kind"] == "fig"]) if len(figs_) > 1 else 1.0
        near[nm] = max(.55, near[nm] * (.90 if len(figs_) > 3 else 1))
    if shot and shot.kind == "over_shoulder" and any(m["kind"] != "fig" for m in ms): gain *= .82      # pages and table tops face the lamps
    k["key"] *= near["key"]; k["fill"] *= near["fill"]
    for nm, loc, e, size, col in (("key", aim - f * 10 + r * side * k["off"] + Z * k["up"], k["key"] * 2.2, 5.0, k["kc"]), ("fill", aim - f * 9 - r * side * 7 + Z * 2.2, k["fill"], 7.0, k["fc"]), ("rim", aim + f * 5.5 - r * side * 4 + Z * 5.2, k["rim"], 3.0, k["rc"])):
        l = bpy.data.lights.new(f"face_{nm}", "AREA"); loc = aim + (loc - aim) * far; l.energy = e * gain * far * far; l.size = size * far; l.color = col; o = bpy.data.objects.new(f"face_{nm}", l); o["face_light"] = True; o.location = loc; o.rotation_euler = (aim - loc).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; bpy.context.scene.collection.objects.link(o); out[nm] = o; no = {}
        s0 = size * far * .42; X = o.rotation_euler.to_matrix(); spots = [loc] + [loc + X @ Vector((a * s0, b * s0, 0)) for a in (-1, 1) for b in (-1, 1)]
        for m in ms:
            for p in [m["c"]] + m.get("sh", []):
                for a in spots:
                    for q, t in B.ray(a, p, 20):
                        if not _isroot(B.top(q)) and (p - a).length - t > 1.1 and q.type == "MESH": no[q.name] = q
        if no:
            cl = bpy.data.collections.new(f"noshadow_{nm}")
            for q in no.values(): cl.objects.link(q)
            o.light_linking.blocker_collection = cl
            for q in cl.collection_objects: q.light_linking.link_state = "EXCLUDE"
    for o in bpy.data.objects:      # nothing else in the room may be strong: spots wide, soft and low, windows and extra pools almost off near people, lanterns never burn a head
        if o.type != "LIGHT" or o.get("face_light"): continue
        if "base_e" not in o: o["base_e"] = o.data.energy
        p = o.matrix_world.translation; h = min(Vector((m["c"].x - p.x, m["c"].y - p.y, 0)).length for m in ms); D = min((m["c"] - p).length for m in ms); t = o.data.type; o.visible_camera = False
        if t == "SPOT": g = k["spot"] * (.56 if h < 6.5 else 1); g *= min(1, 900 / max(1, o["base_e"])); o.data.spot_size = max(o.data.spot_size, rad(150)); o.data.spot_blend = 1
        elif t == "POINT": g = min(1, max(.12, (D / 2.4) ** 2))
        elif t == "SUN": g = 0
        else: g = k["room"] if D < 9 else .6
        o.data.energy = o["base_e"] * g
    if ambient: w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (*k["amb"], 1); w.inputs[1].default_value = k["a"]
    return out


# ------------------------------------------------------------------ hand-over to finishing
def view_now(cam, aspect):
    M = cam.matrix_world; e = M.to_euler("XYZ"); d = cam.data; return View(M.translation, e.z, d.lens, e.x - math.pi / 2, d.shift_x, d.shift_y, aspect)


def export_track(sh, path=None, f0=None, f1=None, subjects=None, names=None, step=1, texts=()):
    """face boxes [x0, y0, x1, y1] in 0..1 picture coordinates for every frame: {"aspect", "faces": {name: {frame: box}}}. finish_kit follows and checks them.
    texts = writing the plot depends on: [dict(obj, text, letter)] letter = height of the smallest important letter as a fraction of the thing's height.
    Objects that carry custom properties "text" and "letter" work without arguments: texts=[obj]"""
    sc = bpy.context.scene; r = sc.render; asp = r.resolution_x / r.resolution_y; subjects = subjects or sh.subjects; T = dict(aspect=asp, kind=sh.kind, main=[], faces={}, things={}, covered={}, swing={}, hidden=sorted(sh.facts["clear"])); keep = sc.frame_current
    if f0 is None: f0, f1 = sh.frames or (sc.frame_current, sc.frame_current)
    nm = names or [getattr(s, "name", f"s{i}") for i, s in enumerate(subjects)]; T["main"] = [nm[i] for i in sh.main if _is_fig(subjects[i])] if subjects is sh.subjects else [n for n, q in zip(nm, subjects) if _is_fig(q)]
    texts = [q if isinstance(q, dict) else dict(obj=q, text=q.get("text", q.name), letter=q.get("letter", .2)) for q in texts]; T["texts"] = {q.get("name", q["obj"].name): dict(text=q["text"], boxes={}) for q in texts}
    fs = sorted(set(range(f0, f1 + 1, step)) | {f1})
    for f in fs:
        if f0 != f1: sc.frame_set(f)
        else: bpy.context.view_layer.update()
        v = view_now(sh.cam, asp); BL = Blockers()
        if f0 != f1:      # share of the picture width the view travels in this frame (sign = direction)
            g = []
            for h in (f - .5, f + .5): sc.frame_set(math.floor(h), subframe=h - math.floor(h)); g.append(view_now(sh.cam, asp).yaw)
            sc.frame_set(f); w = math.tan(max(-1.2, min(1.2, (g[1] - g[0] + math.pi) % (2 * math.pi) - math.pi))) / (2 * v.tx)
            if abs(w) > .06: T["swing"][str(f)] = round(w, 4)
        for n, s in zip(nm, subjects):
            m = measure(s)
            if m["kind"] == "fig" and n in T["main"]:      # share of the face hidden by a hand, prop or person
                b = BL.ray; T["covered"].setdefault(n, {})[str(f)] = round(sum(any(t < (p - v.loc).length - .03 and o.name not in m["own"] for o, t in b(v.loc, p)) for p in m["face"]) / len(m["face"]), 2)
            T["faces" if m["kind"] == "fig" else "things"].setdefault(n, {})[str(f)] = [round(q, 5) for q in v.rect(m["head"] if m["kind"] == "fig" else m["box"])]
        B = BL
        for q in texts:       # box, letter height as a fraction of the picture height, share that is hidden, how frontal (1 = straight on)
            o = q["obj"]; P = _box(_kids(o)); bx = v.rect(P); c = sum(P, Vector()) / len(P); own = {k.name for k in _kids(o)}; L_ = [c.lerp(p, .8) for p in P[:8]]; hid = sum(any(t < (p - v.loc).length - .12 and k.name not in own for k, t in B.ray(v.loc, p)) for p in L_) / len(L_); n = _face_of(o, P); fr = 1.0 if n is None else max(0.0, n.dot((v.loc - c).normalized()))
            T["texts"][q.get("name", o.name)]["boxes"][str(f)] = [round(k, 5) for k in (*bx, (bx[3] - bx[1]) * q["letter"], hid, fr)]
    if f0 != f1: sc.frame_set(keep)
    if path: json.dump(T, open(path, "w"))
    return T
