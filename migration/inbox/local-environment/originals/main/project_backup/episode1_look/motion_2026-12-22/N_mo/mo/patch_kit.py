p='skill/scripts/move_kit.py'; s=open(p,encoding='utf8').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
R('at=(.68, .34, .14), up=(-.75, 0, .66), pole=(.5, .1, -1)','at=(.48, .43, .09), up=(-.75, 0, .66), pole=(.35, .1, -1)')
R('  bake(n, fps, seqdir)     ','''  study(f, fn, props) -> P                             runs any static pose (act_kit.pose, hold ..) and remembers it;  pose_to(f, P, t)  moves there;  take(f, prop, t, P)  grips a prop as in P
  scribble(f, t0, t1, side)   tap(f, t, side, n)       writing in lines and tapping with whatever the hand holds
  stick(f, prop, M, t_hit, side)                       wind up and slap a sheet onto a wall exactly at t_hit;   sip(f, t, t_lips, t_down, P, side)   slow drink, lips reached exactly at t_lips
  touch(f, obj, local, normal, t, off, side)           palm on a thing, follows it when it moves;   recoil(f, t, side)   back_to_rest(f, t, side)
  swing(obj, t, deg, dur, axis, ease="slam")  glide(obj, t, by)  squash(obj, t, (x, y, z))  shape(obj, key, t, v)      doors, plates, bags, paper ribbons: any object of the set
  attach(prop, f, t, "body"|"L"|"R")                   rides along from t;   drop(prop, t, to=(x, y))   falls out of any hand, bounces, lies
  wind_up(f, t)   lunge(f, t)   freeze(f, t0, t1)      small move the other way before a quick one / quick lean in / nearly still, for the laugh
  bake(n, fps, seqdir)     ''')
R('EASE = {"smooth": smooth, "settle": settle,','''def slam(u): u = max(0., min(1., u)); return (u / .62) ** 2.4 if u < .62 else 1 - .05 * math.sin(math.pi * (u - .62) / .38) * (1.62 - u)      # speeds up, hits, small rebound
def fall(u): u = max(0., min(1., u)); return (u / .55) ** 2 if u < .55 else 1 - .09 * math.sin(math.pi * (u - .55) / .45) * (1.55 - u)
EASE = {"slam": slam, "fall": fall, "hit": lambda u: max(0., min(1., u)) ** 2.2, "snap": lambda u: smooth(max(0., min(1., u)) ** .72), "smooth": smooth, "settle": settle,''')
R('s.life = life; s.cid','s.life = life; s.calm = Track(1.); s.cid')
R('f = s.f; L = s.life; T =','f = s.f; L = s.life * s.calm.at(t); T =')
R('        if p.get("aim"): d =','''        if "TW" in p:      # fixed in the space of the torso (or of the head), with an optional small motion on top
            M = wm(f.head) if p.get("head") else T; q = rot(M).to_quaternion(); o, a = p["off"](t) if p.get("off") else (Vector(), 0.); return M @ p["TW"] + rot(T) @ o * s.k, (q @ Quaternion((1, 0, 0), rad(a)) if a else q) @ p["Q"], p["pole"]
        if p.get("aim"): d =''')
R('CAST, PROPS, SWAY = {}, {}, {}\ndef begin(): CAST.clear(); PROPS.clear(); SWAY.clear()','''CAST, PROPS, SWAY, MOVE = {}, {}, {}, {}
def begin(): CAST.clear(); PROPS.clear(); SWAY.clear(); MOVE.clear()
def _things(t):
    """set objects with their own motion (doors, plates, paper) at time t"""
    for m in MOVE.values():
        o = m["obj"]
        if m["loc"].k: o.location = m["loc"].at(t)
        if m["rot"].k: o.rotation_euler = [rad(v) for v in m["rot"].at(t)]
        if m["scl"].k: o.scale = m["scl"].at(t)
        for k, tr in m["key"].items(): o.data.shape_keys.key_blocks[k].value = tr.at(t)''')
R('def _H(W, Q): return','''def _hand_of(a, side):
    """what a held thing hangs on: a hand, or the body"""
    o = a.f.torso if side == "body" else a.f.props["hand" + side]; M = wm(o); return Matrix.LocRotScale(M.translation, rot(M).to_quaternion(), None)
def _at(prop, t):
    """planned world matrix of a prop at time t (plan in the order of the story)"""
    P = _plan(prop); w = [e for e in P["own"] if e[0] <= t + 1e-6][-1]
    if w[1] is None: return P["M"].copy()
    if w[1] == "path": return w[2](t)
    _ready(w[1], t); w[2] == "body" or w[1].sethand(w[2], t); return _hand_of(w[1], w[2]) @ P["rel"]
def _H(W, Q): return''')
R('    a.body(t)\ndef reach','    _things(t); a.body(t)\ndef reach')
R('own=[(-1e9, None, None)], rel=None)','own=[(-1e9, None, None)], rel=None, Q=Quaternion())')
R('d = c - S; d.z = 0; d.normalize(); thin','d = c - S; deep = math.atan2(-d.z, d.xy.length) > rad(50); d.z = 0; d.normalize(); thin')
R('    return c - d * (half + dep','''    if deep: d3 = (c - S).normalized().lerp(Vector((0, 0, -1)), .25).normalized(); return c - d3 * (.95 * hw), handq(d3, d + Vector((0, 0, .2)) + side_ * .25)
    return c - d * (half + dep''')
R('face=None, step=None, swing=True):','face=None, step=None, swing=True, style="walk"):')
R('st = step or 2 * Lg * math.sin(rad(25))','deg, rate, bend = {"walk": (25, 2.1, 0.), "hurry": (30, 3.4, 9.), "stroll": (20, 1.7, 0.)}[style]; st = step or 2 * Lg * math.sin(rad(deg))')
R('max(.6, n / 2.1 + .3)','max(.6, n / rate + .3)'); R('if cad > 2.8 or cad < .8','if cad > rate * 1.35 or cad < rate * .4'); R("easy pace {n / 2.1 + .3:.1f} s\")","easy pace {n / rate + .3:.1f} s\")\n    if bend: a.adds.append((\"lean\", t0, t1, lambda u, d=t1 - t0: bend * smooth(u * d / .35) * smooth((1 - u) * d / .30)))")
R('for o, d, k, l0, r0 in SWAY.values()','_things(t)\n        for m in MOVE.values():\n            o = m["obj"]; [o.keyframe_insert(c, frame=fr) for c, q in (("location", "loc"), ("rotation_euler", "rot"), ("scale", "scl")) if m[q].k]; [o.data.shape_keys.key_blocks[k].keyframe_insert("value", frame=fr) for k in m["key"]]\n        for o, d, k, l0, r0 in SWAY.values()')
i=s.index('            who = [e for e in P["own"]'); j=s.index('            M = o.parent.matrix_world.inverted() @ P["now"]')
s=s[:i]+'''            w = [e for e in P["own"] if e[0] <= t + 1e-6][-1]; who = w[1:]; o = P["obj"]
            if who != P["who"]:      # a new owner takes the prop exactly where it is now: no jump
                old = P["who"]; now = P["now"] if not old or not old[0] else old[1](t) if old[0] == "path" else _hand_of(*old) @ P["r"]; P["now"] = now; P["who"] = who; P["r"] = P["e"] = None
                if who[0] == "path": P["e"] = (t, now.translation - who[1](t).translation, rot(now).to_quaternion())
                elif who[0]: P["r"] = _hand_of(*who).inverted() @ now
            if who[0] == "path":
                M = who[1](t); t_, e, q = P["e"]; k = 1 - smooth((t - t_) / .12); P["now"] = Matrix.LocRotScale(M.translation + e * k, turn(rot(M).to_quaternion(), q, k), M.to_scale())
            elif who[0]: P["now"] = _hand_of(*who) @ P["r"]
'''+s[j:]
new='''# ---------------------------------------------------------------- any static pose as a stage of a movement
def study(f, fn, props=(), t=0.):
    """runs fn() (any function that poses the figure at once: act_kit.pose, act_kit.hold, set_hand ..), remembers wrists, hand shapes and how the props sit in the hands,
    and puts everything back.  Returns dict(L=pose, R=pose, rel={prop: (side, matrix)}, head=(yaw, pitch))"""
    a = actor(f); _ready(a, t); O = [f.root, f.hips, f.torso, f.head, *f.arms.values(), *f.elbows.values(), *f.legs.values(), f.props["handL"], f.props["handR"], *props]; keep = [(o, o.matrix_basis.copy(), o.parent, o.matrix_parent_inverse.copy(), o.rotation_mode) for o in O]; vis = [(o, o.hide_render) for q in "LR" for o in f.hands[q].values()]; fc = [(o, o.hide_render) for v in f.faces.values() for o in v]
    bpy.context.view_layer.update(); fn(); bpy.context.view_layer.update(); T = wm(f.torso); out = dict(rel={}, head=(math.degrees(f.head.rotation_euler.z), math.degrees(f.head.rotation_euler.x)))
    for q in "LR": H = _hand_of(a, q); out[q] = dict(TW=T.inverted() @ H.translation, Q=rot(T).to_quaternion().inverted() @ H.to_quaternion(), pole=f.arms[q].matrix_basis.to_3x3() @ Vector((0, 0, -1)), kind=next(k for k, o in f.hands[q].items() if not o.hide_render))
    for p in props: M = wm(p); q = min("LR", key=lambda q: (wm(f.props["hand" + q]).translation - M.translation).length); q = next((s for s in "LR" if p.parent == f.props["hand" + s]), q); out["rel"][p.name] = (q, _hand_of(a, q).inverted() @ M)
    for o, m, pa, pi, rm in keep: o.parent = pa; o.matrix_parent_inverse = pi; o.rotation_mode = rm; o.matrix_basis = m
    for o, h in vis + fc: o.hide_render = o.hide_viewport = h
    bpy.context.view_layer.update(); return out
def pose_to(f, P, t, dur=.5, sides="LR", ease="smooth", arc=None):
    """arms and hands go to a studied pose (t <= 0: the shot starts in it)"""
    a = actor(f)
    for q in sides:
        if t + dur <= 0 or t < 0: a.hands[q][0] = (-1e9, dict(P[q], arc=None), 1e-6, "smooth")
        else: a.to(q, t, P[q], dur, ease, arc)
    return t + dur
def _own(a, prop, t, side, rel):
    p = _plan(prop); p["rel"] = rel; p["own"].append((t, a, side)); a.hold.setdefault(side, []).append((t, prop.name)) if side in "LR" else None
def take(f, prop, t, P=None, dur=.6, lift=.0):
    """grips a prop where it stands, the way the hand holds it in the studied pose P;  t < 0: it is in the hand from the start of the shot (call after pose_to(f, P, -1))"""
    a = actor(f); side, rel = P["rel"][prop.name]; p = _plan(prop)
    if t < 0:
        _ready(a, 0.); a.sethand(side, 0.); M = _hand_of(a, side) @ rel; p["M"] = M; prop.matrix_world = M; p["Q"] = _hand_of(a, side).to_quaternion(); _own(a, prop, -1e6, side, rel); return 0.
    M = _at(prop, t + dur); H = M @ rel.inverted(); W, Q = H.translation.copy(), rot(H).to_quaternion(); F = Q @ Vector((0, 0, -1)); pole = P[side]["pole"]; a.to(side, t, dict(W=W - F * .26 + Vector((0, 0, .05)), Q=Q, pole=pole, kind=P[side]["kind"]), dur * .72, "smooth"); a.to(side, t + dur * .42, dict(W=W, Q=Q, pole=pole, kind=P[side]["kind"]), dur * .58, "smooth", (0, 0, 0)); p["Q"] = Q; _own(a, prop, t + dur + .02, side, rel); return t + dur + .02
def scribble(f, t0, t1, side="L", width=.55, line=1.7, lead=.09, size=1., speed=1., lines=4):
    """handwriting with the hand as it is posed at t0: small letter strokes, lifts between words, line after line towards the body.  (Figures face the camera: "L" is the right hand of the person)"""
    a = actor(f); b = a.last(side, t0); assert "TW" in b, "pose the writing hand first (study + pose_to)"; r = random.Random(a.seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    def off(t):
        x = (t - t0) * speed; e = smooth((t - t0) / .15) * smooth((t1 - t) / .15); n = math.floor(x / line); u = x / line - n; go = min(1., u / .86); back = smooth((u - .86) / .14); X = width * (go * (1 - back)); wd = (go * 4.2) % 1; lift = math.sin(math.pi * max(0., (wd - .80) / .20)) * .045 * (u < .86) + .06 * math.sin(math.pi * back); ink = e * (1 - min(1., lift / .03))
        return Vector((-X - .014 * size * ink * math.sin(6.283 * 3.1 * x + ph[0]), ((n % lines) + back) * lead - (width * 0) + size * ink * (.026 * math.sin(6.283 * 3.7 * x + ph[1]) + .012 * math.sin(6.283 * 2.3 * x + ph[2])), lift + .012 * ink)), size * ink * 2.2 * math.sin(6.283 * 3.7 * x + ph[3])
    p = dict(b, off=lambda t: off(min(max(t, t0), t1))); a.to(side, t0, p, .12, "smooth", (0, 0, 0)); end = off(t1)[0]; T = dict(b, TW=b["TW"] + Vector((end.x, end.y, 0))); a.to(side, t1, T, .15, "smooth", (0, 0, 0)); return t1
def tap(f, t, side="L", n=3, every=.21, height=.13):
    """pencil (or finger) taps on the spot; returns the moments of contact, for the sound"""
    a = actor(f); b = a.last(side, t + .2); hits = [t + every * (i + 1) for i in range(n)]; end = hits[-1]
    def off(x): u = (x - t) / every; k = u - math.floor(u); h = 4 * k * (1 - k) if t < x < end else 0.; return Vector((0, 0, height * h * (1 if u > 1 else 1.25))), -9 * h
    a.to(side, t - .04, dict(b, off=off), .08, "smooth", (0, 0, 0)); a.to(side, end + .02, b, .1, "smooth", (0, 0, 0)); return hits
def stick(f, prop, M, t_hit, side, wind=.50, press=.30, back=.30):
    """the held sheet is raised to M (its place on the wall, 4x4 world matrix), drawn back a little and slapped on exactly at t_hit; the hand presses, then lets go"""
    a = actor(f); p = _plan(prop); H = M @ p["rel"].inverted(); W, Q = H.translation.copy(), rot(H).to_quaternion(); n = rot(M) @ Vector((0, -1, 0)); _ready(a, t_hit); pole = Vector((SX[side] * .7, .2, -.8)); up = dict(W=W + n * back + Vector((0, 0, .04)), Q=Q, pole=pole, kind=a.last(side, t_hit - wind)["kind"]); a.to(side, t_hit - wind - .35, up, .55, "smooth"); a.to(side, t_hit - .16, dict(up, W=W), .16, "hit", (0, 0, 0))
    e = t_hit + press; p["own"].append((t_hit + .01, "path", lambda t: M)); p["M"] = M.copy(); a.hold[side].append((e, None)); a.to(side, e, dict(up, W=W + n * .22), .28, "smooth", (0, 0, 0)); a.to(side, e + .16, a.rest(side), .7, "smooth"); return e + .3
def sip(f, t, t_lips, t_down, P, side, low=None, tilt=8., dur=.7):
    """raises the held cup so that it is at the lips exactly at t_lips, tips it a little more while drinking, lowers it from t_down on"""
    a = actor(f); b = low or a.last(side, t); T0 = max(t, t_lips - 1.1); c = P[side]; up = dict(c, off=lambda x: (Vector((0, 0, .02 * smooth((x - t_lips) / .5))), -tilt * smooth((x - t_lips) / .6) * smooth((t_down - x) / .4 + 1))); a.to(side, T0, up, t_lips - T0, "smooth", (0, 0, 0)); a.adds.append(("pitch", t_lips - .5, t_down + .5, lambda u, d=t_down - t_lips + 1.: -6 * smooth(u * d / .6) * smooth((1 - u) * d / .6))); a.to(side, t_down, b, dur, "smooth", (0, 0, 0)); return t_down + dur
# ---------------------------------------------------------------- things, quick moves, falls
def _mv(o): return MOVE.setdefault(o.name, dict(obj=o, loc=Track(o.location.copy()), rot=Track(Vector([math.degrees(v) for v in o.rotation_euler])), scl=Track(o.scale.copy()), key={}))
def _last(r): return (r.k[-1][1] if r.k else r.v0).copy()
def swing(obj, t, deg, dur=.32, axis="Z", ease="slam"):
    """turn a hinged thing about its own origin to `deg` (absolute): "slam" bangs shut, "smooth" is a calm push, "settle" swings a little too far"""
    r = _mv(obj)["rot"]; v = _last(r); v["XYZ".index(axis)] = deg; r.to(t, v, dur, ease); return t + dur * (.62 if ease == "slam" else 1)
def glide(obj, t, by, dur=.6, ease="smooth"): r = _mv(obj)["loc"]; r.to(t, _last(r) + Vector(by), dur, ease); return t + dur
def squash(obj, t, to=(1.1, 1.1, .4), dur=.35, ease="fall"): _mv(obj)["scl"].to(t, Vector(to), dur, ease); return t + dur * .55
def shape(obj, key, t, v, dur=.3, ease="smooth"): _mv(obj)["key"].setdefault(key, Track(obj.data.shape_keys.key_blocks[key].value)).to(t, v, dur, ease); return t + dur
def wind_up(f, t, amount=1., dur=.30): a = actor(f); b = lambda u: math.sin(math.pi * smooth(u)) ** 2; a.adds += [("lean", t, t + dur, lambda u: -7 * amount * b(u)), ("z", t, t + dur, lambda u: -.05 * amount * b(u))]; return t + dur * .6
def freeze(f, t0, t1, life=.12): a = actor(f); a.calm.to(t0 - .1, life, .2); a.calm.to(t1, 1., .4); return t1
def lunge(f, t, lean=10., dur=.3, back=None): move(f, "lean", t, lean, dur, "snap"); back and move(f, "lean", back, 0., .5); return t + dur
def recoil(f, t, side="R", dur=.26, at=(.02, .46, -.22)): actor(f).to(side, t, dict(at=at, up=(.5, 0, .9), pole=(.5, -.2, -1), kind=OPEN, loose=1.), dur, "snap"); return t + dur
def back_to_rest(f, t, side="R", dur=.6): a = actor(f); a.to(side, t, a.rest(side), dur, "smooth"); return t + dur
def touch(f, obj, local, normal, t, off=None, side="R", dur=.35, fingers=(0, 0, 1), kind=FLAT, ease="snap", pole=None):
    """flat palm on a point of an object (local = point, normal = outside direction, both in the object's own space); the hand rides along until `off`"""
    a = actor(f); hw = getattr(f, "aw", .65) * .93 * a.k; n = Vector(normal).normalized(); F = Vector(fingers); F = (F - n * F.dot(n)).normalized(); W = Vector(local) + n * .22 * hw - F * .75 * hw; a.to(side, t, dict(on=obj, W=W, Q=handq(F, n), pole=Vector(pole or (SX[side] * .6, .1, -.8)), kind=kind), dur, ease); off is not None and back_to_rest(f, off, side); return t + dur
def attach(prop, f, t=0., where="body"):
    """from t on the prop rides on the body (or on hand "L"/"R") exactly as it lies then"""
    a = actor(f); M = _at(prop, t); _ready(a, t); where == "body" or a.sethand(where, t); H = _hand_of(a, where); _plan(prop)["Q"] = H.to_quaternion(); _own(a, prop, t if t > 0 else -1e6, where, H.inverted() @ M); return t
def drop(prop, t, to=None, vel=(0, 0, 0), floor=0., rest=None, rest_z=None, bounce=.28, turns=0., axis=(1, 0, 0), g=30.):
    """from t the prop falls freely (real scale: 1 unit = .32 m).  to = where it lands (x, y), vel = push in units/s, floor = height it lands on, rest = final rotation in degrees,
    rest_z = height of its origin when lying, turns = tumbles on the way.  Returns the landing time"""
    P = _plan(prop); M0 = _at(prop, t); p0 = M0.translation.copy(); q0 = rot(M0).to_quaternion(); q1 = Euler([rad(v) for v in rest]).to_quaternion() if rest is not None else Euler((0, 0, q0.to_euler().z)).to_quaternion(); sc = M0.to_scale(); lo, hi = bounds(prop)
    if rest_z is None: rest_z = floor + .004 - min((q1.to_matrix() @ Vector((x * sc.x, y * sc.y, z * sc.z))).z for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z))
    v = Vector(vel); T = (v.z + math.sqrt(v.z ** 2 + 2 * g * max(.01, p0.z - rest_z))) / g
    if to is not None: v.x, v.y = (to[0] - p0.x) / T, (to[1] - p0.y) / T
    vb = bounce * (g * T - v.z); Tb = 2 * vb / g; end = Vector((p0.x + v.x * T, p0.y + v.y * T, rest_z)); skid = Vector((v.x, v.y, 0)) * .10; A = Vector(axis)
    def path(x):
        d = max(0., x - t); u = min(1., d / T); q = turn(q0, q1, smooth(u)) @ Quaternion(A, 6.283 * turns * smooth(u))
        if d < T: p = Vector((p0.x + v.x * d, p0.y + v.y * d, p0.z + v.z * d - g * d * d / 2))
        else: e = d - T; p = end + skid * (1 - math.exp(-e * 9)); p.z += max(0., vb * e - g * e * e / 2) if e < Tb else 0.
        return Matrix.LocRotScale(p, q, sc)
    P["own"].append((t, "path", path)); P["M"] = path(t + T + 2.)
    for a in CAST.values():
        for h in a.hold.values(): e = [x for x in h if x[0] <= t]; e and e[-1][1] == prop.name and h.append((t, None))
    return t + T
'''
R('# ---------------------------------------------------------------- walking, turning, sitting',new+'# ---------------------------------------------------------------- walking, turning, sitting')
open(p,'w',encoding='utf8',newline='\n').write(s)
s=open('clip_f1.py',encoding='utf8').read().replace('\r\n','\n')
R('def stage():','def stage(size=(1920, 1080)):'); R('reset_scene((1920, 1080)','reset_scene(size')
R('w, w * 9 // 16, 100','w, round(w * sc.render.resolution_y / sc.render.resolution_x), 100')
open('clip_f1.py','w',encoding='utf8',newline='\n').write(s)
