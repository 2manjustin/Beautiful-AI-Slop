"""ep2_motion.py CLIP : one clip of Episode 2 in motion -> work/<clip>/pack/<code>.blend.
Room, camera, light and first pose come from S1's own ../ep2.py (run as it is, only its saving is switched off), actions from move_kit (N_mo) and acts_ep2, all times from ../timing.json (owner: the sound helper, ../sound/timing.py).
Lines with a "wav" get their mouth from the sound itself; X(t) carries a moment of the passed test (../cues_passed.json) to the same syllable of the new take."""
import sys, os, math, json, time, types, hashlib, difflib
import numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); L4 = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4"; S5, E2 = L4 + "/S5", os.path.dirname(H); sys.path[:0] = [S5, S5 + "/skill/scripts"]
import bpy, studio_build as SB
KT = SB.kits(); import figure_e, brick_engine, figure_sculpt, room, props_a, props_kit as K, act_kit as A, set_kit as SK, move_kit as M, cam_kit as CK
sys.path.append(E2); import kit_env; [sys.path.remove(p) for p in list(sys.path) if os.path.abspath(p).replace("\\", "/").startswith(E2.replace("\\", "/"))]; sys.path.append(E2)
import props_ep2 as K2, acts_ep2, ep2
from mathutils import Vector, Matrix, Quaternion
V = lambda *a: Vector(a); rad = math.radians; K.OUT = H + "/tex"
CU = json.load(open(os.environ.get("CUES") or E2 + "/timing.json", encoding="utf-8")); FPS = CU["fps"]; OLD = json.load(open(E2 + "/cues_passed.json", encoding="utf-8"))["clips"]; WARP = []; WAS = []; WK = os.environ.get("WK", "work")
CALL = {}; FIG = {}; PROP = {}; MOUTH = {}      # what S1's staging did: pose calls per figure, figures, props


def stage(w):
    """runs S1's staging of clip w and remembers it"""
    P0, G0 = A.pose, K.get
    def pose(f, n, **k): FIG[f.cid] = f; CALL.setdefault(f.cid, []).append((n, k)); return P0(f, n, **k)
    def get(n, *a, **k): o = G0(n, *a, **k); PROP.setdefault(n, []).append(o); return o
    F0 = ep2.FE.Figure
    def Fig(*a, **k): f = F0(*a, **k); FIG[f.cid] = f; return f
    fake = types.SimpleNamespace(file=types.SimpleNamespace(pack_all=lambda: None), wm=types.SimpleNamespace(save_as_mainfile=lambda **k: None))
    class B: ops = fake
    B.data, B.context, B.types = bpy.data, bpy.context, bpy.types; ep2.bpy = B; A.pose = pose; K.get = get; ep2.FE = types.SimpleNamespace(**{k: getattr(figure_e, k) for k in dir(figure_e)}); ep2.FE.Figure = Fig
    try: ep2.run(w)
    finally: A.pose, K.get = P0, G0
    M.FP._B.clear(); A.upd(); return bpy.context.scene      # express() inside the staging leaves doubled brow strokes in the painter's memory: start clean


def again(f, *names):
    """the last pose S1 gave this figure, as a function for M.study"""
    n, k = [c for c in CALL[f.cid] if not names or c[0] in names][-1]; return lambda: A.pose(f, n, **k)
def rest(f, seated=None):
    """back to plain hanging arms, head straight: the start for a figure that has to MOVE into its pose"""
    [A.let_go(f, p) for p in list(getattr(f, "_held", {}).values())]; f.torso.rotation_euler = (0, 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f); [A.hang(f, m, s) for s in "RL"]; A.upd()
def X(t):
    """moment of the passed test -> the same moment of the present voice: on the words exactly, between and after them with the same distance"""
    return float(np.interp(t, *zip(*WARP))) if WARP and WARP[0][0] <= t <= WARP[-1][0] else t + (WARP[-1][1] - WARP[-1][0] if WARP and t > WARP[-1][0] else 0.)
def warp(w, c):
    """word starts and ends of both versions side by side"""
    q = [(0., 0.)]
    for a, b in zip(OLD[w]["lines"], c["lines"]):
        A_, B_ = ([x[0].lower() for x in l["words"]] for l in (a, b)); same = [(i + k, j + k) for i, j, n in difflib.SequenceMatcher(None, A_, B_, False).get_matching_blocks() for k in range(n)]
        if len(same) < len(A_) or len(same) < len(B_): print("WORDS", b.get("id"), "differ from the passed test:", [x for k, x in enumerate(B_) if k not in {j for _, j in same}], "new,", [x for k, x in enumerate(A_) if k not in {i for i, _ in same}], "gone")
        P_ = [(a["words"][i][k], b["words"][j][k]) for i, j in same for k in (1, 2)]; P_ = sorted({(a["words"][0][1], b["words"][0][1]), *P_, (a["words"][-1][2], b["words"][-1][2])})
        for x, y in P_:
            if x > q[-1][0] + 1e-3: q.append((x, max(y, q[-1][1] + 1e-3)))
    WARP[:] = q; WAS[:] = [w]
def say(f, c, open_=1., wide=None):
    """lips on the words of the cue file. open_ < 1 and a small wide = flat, tired delivery: without the raised corners that read as a grin"""
    for l in c["lines"]:
        if l["who"] == f.cid and not l["vo"]:
            if l.get("wav"):
                import re, phonevoice as PV; sys.path.append(H); import mandarin; txt = re.sub(r"\s+", " ", (l.get("say") or l["text"]).replace("?\u2014", "? ").replace("\u2014", ", ").replace("...", " ")).strip(); ph = mandarin.phonemes(txt); p0 = PV.phonemes; PV.phonemes = lambda _: ph
                try: M.talk(f, wav=l["wav"], t0=l["file_starts_at"], text=txt if ph else None)
                finally: PV.phonemes = p0
                if not ph: print("LIPS", l["id"], "text not spelled out: mouth from loudness and hiss alone")
                k = M.actor(f).talks[-1]; off = [min((round(g[1] - q[1], 2) for g in k.seg if g[0] != "_"), key=abs, default=0.) for q in l.get("say_words") or l["words"]]; print("LIPS", l["id"], "from the sound: mouth", round(k.start, 2), "-", round(k.end, 2), "| words", l["words"][0][1], "-", l["words"][-1][2], "| largest distance from a word start to the nearest mouth sound", max(off, key=abs))
            else: M.talk(f, words=[tuple(q) for q in l["words"]], t0=0.); k = M.actor(f).talks[-1]; print("LIPS", l.get("id"), "ESTIMATED")
            k.o = k.o * open_
            if wide is not None: k.w = np.minimum(k.w, wide)
def pucker(f, t0, t1, wide=-.95, open_=.34):
    """a round "oo" that the sound squeezed too short to be seen"""
    import speech; k = M.actor(f).talks[-1]; x = (np.arange(len(k.o)) - k.off) / speech.Q + k.t0; e = np.clip((x - t0 + .04) / .08, 0, 1) * np.clip((t1 + .04 - x) / .08, 0, 1); e = e * e * (3 - 2 * e); k.w = k.w * (1 - e) + wide * e; k.o = k.o * (1 - e) + open_ * e; k.s = np.maximum(k.s, e)
def wider(f, t0, t1, k):
    """the same mouth sounds, only more open, on one word"""
    import speech; q = M.actor(f).talks[-1]; x = (np.arange(len(q.o)) - q.off) / speech.Q + q.t0; e = np.clip((x - t0 + .03) / .08, 0, 1) * np.clip((t1 + .05 - x) / .1, 0, 1); q.o = np.minimum(q.o * (1 + (k - 1) * e), np.maximum(q.o, .62))
def down_mouth(f, k=-3.4, t0=-1., t1=99.):
    """while he speaks the corners of the mouth hang down"""
    a = M.actor(f); face = a.face
    def fn(t):
        q = list(face(t)); m = q[2]
        if not t0 <= t <= t1: return tuple(q)
        q[2] = (min(m[0], .42), min(0., m[1]), k * min(1., m[0] / .16), 0.); return tuple(q)
    a.face = fn
def word(c, w, who=None):
    """second at which a word begins, wherever the recording puts it"""
    f = lambda c: next((q[1] for l in c["lines"] if who in (None, l["who"]) for q in l["words"] if q[0].lower() == w.lower()), None); t = f(c)
    return X(f(OLD[WAS[0]])) if t is None else t      # a word the new line does not have (said in Mandarin): the moment where it stood
def body_hands(f, head=False):
    """hands that stood at a place in the room ride with the body (or with the head) from now on"""
    a = M.actor(f); T = M.wm(f.head if head else f.torso); out = {}
    for q in "LR":
        p = dict(a.hands[q][0][1]); W, Q = p.pop("W"), p.pop("Q"); p["TW"] = T.inverted() @ W; p["Q"] = M.rot(T).to_quaternion().inverted() @ Q
        if head: p["head"] = True
        a.hands[q][0] = (-1e9, p, 1e-6, "smooth"); out[q] = p
    return out
def carry(f, prop, P):
    """the prop S1 put into her hand stays exactly there"""
    s = next(q for q in "LR" if f._held.get(q) is prop); P["rel"] = {prop.name: (s, M.wm(f.props["hand" + s]).inverted() @ M.wm(prop))}; loose(prop); M.take(f, prop, -1, P)
def into(f, start):
    """S1's still is where the figure ENDS: remembers it, puts the figure into `start` and returns (hand poses, turn of the body, (yaw, pitch) of the head) of the still"""
    P = M.study(f, lambda: None); r1, h1 = f.torso.rotation_euler.copy(), f.head.rotation_euler.copy(); start(); A.upd(); r0 = f.torso.rotation_euler; d = [math.degrees(x - y) for x, y in zip(r1, r0)]; M.CAST.pop(f.name, None); [M.CAST.pop(k) for k, a in list(M.CAST.items()) if a.f is f]; return P, dict(lean=d[0], tilt=d[1], twist=d[2]), (math.degrees(h1.z), math.degrees(h1.x) / .8)
def keys(f, spans, hz=5.5, lift=.10, base=None):
    """types: the hands take turns on the keys inside the spans [(from, to)], else they rest there. The place on the keyboard is fixed in the room"""
    a = M.actor(f); out = {}
    for i, q in enumerate("RL"):
        p = dict((base or {}).get(q) or a.hands[q][0][1]); W, Q = p.pop("W"), p.pop("Q")
        def fn(t, W=W, Q=Q, i=i):
            e = max([M.smooth((t - x) / .12) * M.smooth((y - t) / .10) for x, y in spans] or [0.]); u = 6.283 * hz / 2 * t + math.pi * i; k = max(0., math.sin(u)) ** .8; return W + V(.05 * math.sin(2.3 * t + 2 * i) * e, .03 * math.sin(3.1 * t + i) * e, lift * k * e), Q
        out[q] = dict(fn=fn, pole=p["pole"], kind=p["kind"])
        if base is None: a.hands[q][0] = (-1e9, out[q], 1e-6, "smooth")
    return out
def rise(f, t, depth, back, dur=.35, delay=.12):
    """comes up behind a divider: first up, then forward over its edge, so nothing cuts through the wood"""
    M.move(f, "z", -1, -depth, .001); M.move(f, "dy", -1, back, .001); M.move(f, "z", t, 0, dur, "settle"); M.move(f, "dy", t + delay, 0, dur, "settle")
def shut(f, t0, t1): M.blink(f, *[t0 + i * 3 / 24 for i in range(max(1, int((t1 - t0) * 8)))])      # eyes stay closed
def relook(f, h, t, d): M.look(f, h, t, d, 1.)
def loose(o): m = o.matrix_world.copy(); o.parent = None; o.matrix_world = m; A.upd()
def push(N, amount=.06, who=None, move="push", anchor="end", whole=()): return dict(N=N, move=move, amount=amount, anchor=anchor, who=who)
def key_vis(objs, spans, N):
    """objs shown only inside spans [(from frame, to frame)]"""
    for o in objs:
        for f in {1, *[a for a, b in spans], *[b + 1 for a, b in spans if b < N]}:
            on = any(a <= f <= b for a, b in spans); o.hide_render = o.hide_viewport = not on; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
fr = lambda t: int(round(t * FPS)) + 1


# ------------------------------------------------------------------ the clips
def clip6(c, b, N):
    """scrubbing at double speed in three jump cuts: the clean tower grows, the dirty one shrinks"""
    leo = FIG["TEEN"]; pl, sp = PROP["plate"][-1], PROP["sponge"][-1]; S = [q for q in PROP["plate_stack"]]; CUT = [1, fr(b["cut1"]), fr(b["cut2"]), N + 1]
    n = 12; P = []; kw = [k for q, k in CALL["TEEN"] if q == "scrub"][-1]; a = M.actor(leo); side = "R"; o = "L"; ps = []; keep = (leo.head.rotation_euler.copy(), leo.torso.rotation_euler.copy())
    for i in range(n): A.pose(leo, "scrub", **{**kw, "phase": i / n}); A.upd(); T = M.wm(leo.torso); ps.append({q: (T.inverted() @ M.wm(leo.props["hand" + q]), leo.arms[q].matrix_basis.to_3x3() @ V(0, 0, -1)) for q in "LR"}); ps[-1]["rel"] = {q: M.wm(leo.props["hand" + q]).inverted() @ M.wm(p) for q, p in ((side, sp), (o, pl))}
    A.pose(leo, "scrub", **{**kw, "phase": 0.}); leo.head.rotation_euler, leo.torso.rotation_euler = keep; A.upd(); M.CAST.clear(); a = M.actor(leo); print("SOUNDS phase spread", max((ps[i][side][0].translation - ps[0][side][0].translation).length for i in range(n)), "grip drift", max((ps[i]["rel"][side].translation - ps[0]["rel"][side].translation).length for i in range(n)))
    hz = 2.6
    def at(q):
        def fn(t):
            x = (t * hz) % 1 * n; i = int(x) % n; j = (i + 1) % n; u = x - int(x); A_, B_ = ps[i][q][0], ps[j][q][0]; T = M.wm(leo.torso); m = Matrix.LocRotScale(A_.translation.lerp(B_.translation, u), A_.to_quaternion().slerp(B_.to_quaternion(), u), None); W = T @ m; return W.translation, M.rot(W).to_quaternion()
        return fn
    P = {q: dict(fn=at(q), pole=ps[0][q][1], kind=a.hands[q][0][1]["kind"]) for q in "LR"}
    for q in "LR": a.hands[q][0] = (-1e9, P[q], 1e-6, "smooth")
    P["rel"] = {sp.name: (side, ps[0]["rel"][side]), pl.name: (o, ps[0]["rel"][o])}; loose(sp); loose(pl); M.take(leo, sp, -1, P); M.take(leo, pl, -1, P)
    M.idle(leo, 1.2, blinks=False); M.expr(leo, "manic"); M.blink(leo, X(1.7), b["cut1"] + 1.2, b["cut2"] + 1.6)
    for ch, amp, h in (("tilt", 1.6, hz / 2), ("z", .016, hz), ("lean", 1.2, hz)): a.adds.append((ch, 0, N / FPS, lambda u, amp=amp, h=h: amp * math.sin(6.283 * h * u * N / FPS)))
    for t, yaw, lean, tw in ((b["cut1"], -7, 3, 4), (b["cut2"], 5, 0, -3)): M.move(leo, "yaw", t - 1e-4, yaw, 1e-4); M.move(leo, "lean", t - 1e-4, lean, 1e-4); M.move(leo, "twist", t - 1e-4, tw, 1e-4)
    M.look(leo, (0, 6), -1, .1, 1.); M.look(leo, V(*[ (S[0].matrix_world.translation)[i] for i in range(3)]) + V(0, 0, 1.6), b["cut1"] + .9, .25, .8); M.look(leo, (0, 7), b["cut1"] + 1.7, .25, 1.); M.look(leo, "camera", b["cut2"] + .8, .3, .9)
    pls = lambda g: sorted([q for q in g.children_recursive if "_p" in q.name], key=lambda q: q.matrix_world.translation.z); A0, D0 = pls(S[0]), pls(S[1]); seg = lambda i: (CUT[i], CUT[i + 1] - 1)
    for g, count in ((A0, (12, 28, 99)), (D0, (99, 12, 0))):
        for i, q in enumerate(g): key_vis([q], [seg(k) for k in range(3) if i < count[k]], N)
    [K2.bubbles_key(g, 1, N, FPS, rise=1.25, sway=.16, every=2) for g in PROP["bubbles"]]
    def cam(N):      # jump cuts: approved frame, closer, approved frame with a push
        sc = bpy.context.scene; o_ = sc.camera; A.upd(); m = o_.matrix_world.copy(); d = o_.data.dof; foc = (d.focus_object.matrix_world.translation if d.focus_object else m.translation - m.to_3x3().col[2] * d.focus_distance); n_ = bpy.data.objects.new("ride", bpy.data.cameras.new("ride")); sc.collection.objects.link(n_); n_.data.sensor_width = o_.data.sensor_width; n_.data.clip_start = .05; n_.data.dof.use_dof = True; n_.data.dof.aperture_fstop = d.aperture_fstop; sc.camera = n_; e0 = m.translation; h = ep2.hd(leo) if hasattr(ep2, "hd") else leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .5); q0 = m.to_quaternion()
        for f in range(1, N + 1):
            k = 0 if f < CUT[1] else 1 if f < CUT[2] else 2; u = (f - CUT[k]) / max(1, CUT[k + 1] - 1 - CUT[k]); s = (.04 * u, .13 + .05 * u, .02 + .10 * u)[k]; e = e0.lerp(h, s); e = e + V(*((0, 0, 0), (-.55, 0, -.12), (0, 0, 0))[k]); n_.location = e; n_.rotation_mode = "XYZ"
            q = q0 if k != 1 else ((h + V(-.10, 0, -.55)) - e).to_track_quat("-Z", "Y"); n_.rotation_euler = q.to_euler("XYZ"); n_.data.lens = o_.data.lens; n_.data.dof.focus_distance = (foc - e).dot(q @ V(0, 0, -1)); [n_.keyframe_insert(p, frame=f) for p in ("location", "rotation_euler")]; n_.data.dof.keyframe_insert("focus_distance", frame=f)
        from bpy_extras.object_utils import world_to_camera_view as WV; bub = [o for g in PROP["bubbles"] for o in g.children if "p" in o]; bad = {}
        for f in range(1, N + 1, 2):      # no bubble in front of his face, none huge at the lens
            sc.frame_set(f); a_ = WV(sc, n_, leo.head.matrix_world @ V(0, -leo.hd / 2, leo.CH + leo.hh * .5)); hw = .14 if f < CUT[1] else .17
            for o in bub:
                w_ = o.matrix_world.translation; v = WV(sc, n_, w_); rr = o.matrix_world.to_scale().x / max(.1, v.z) * n_.data.lens / 36 * (1920 / 1080 if n_.data.sensor_fit != "HORIZONTAL" else 1)
                if (v.z < a_.z and abs(v.x - a_.x) < hw + rr and abs(v.y - a_.y) < hw * .62 + rr * .56) or rr > .125: bad[o.name] = o
        for o in bad.values(): o.hide_render = o.hide_viewport = True
        return f"own camera, cuts at {CUT[1:3]}, bubbles hidden {len(bad)} of {len(bub)}"
    return dict(scrub=[0.]), cam


def clip3a(c, b, N):
    """tick, the hand races 45 seconds ahead, lands with a small bounce, tick"""
    g = ep2.S_["clock"] if hasattr(ep2, "S_") else None; C = {q: next(o for o in bpy.data.objects if o.name.startswith("clock_" + q) and o.type == "EMPTY") for q in ("second", "minute", "hour")}
    end = 7 * 3600 + 42 * 60 + 2; s0 = end - 47
    def tm(t):
        k = lambda t0: 1 - math.exp(-9 * x) * math.cos(28 * x) if (x := t - t0) > 0 else 0.      # one tick with a tiny rebound
        r = max(0., min(1., (t - b["rush"]) / (b["land"] - b["rush"]))); r = r * r * (3 - 2 * r); return s0 + k(b["tick"]) + 45 * r + k(b["land"] + .12)
    for f in range(1, N + 1):
        s = tm((f - 1) / FPS); C["second"].rotation_euler.y = rad(6 * s); C["minute"].rotation_euler.y = rad(.1 * (s % 3600)); C["hour"].rotation_euler.y = rad(30 * ((s / 3600) % 12)); [o.keyframe_insert("rotation_euler", frame=f) for o in C.values()]
    return dict(tick=[b["tick"], b["land"] + .12]), push(N, .05, who=[])


def raise_cup(gp, t0, lips, down, P, side, low, tilt=9., dur=.9):
    """M.sip with a raise as slow as we like"""
    a = M.actor(gp); s_ = M.smooth; up = dict(P[side], off=lambda x: (V(0, 0, .02 * s_((x - lips) / .5)), -tilt * s_((x - lips) / .9) * s_((down - x) / .4 + 1))); a.to(side, t0, up, lips - t0, "smooth", (0, 0, 0)); a.adds.append(("pitch", lips - .5, down + .5, lambda u, d=down - lips + 1.: -6 * s_(u * d / .9) * s_((1 - u) * d / .6))); a.to(side, down, low, dur, "smooth", (0, 0, 0))


def clip5(c, b, N):
    """Grandpa stares ahead, the cup in full view; he lifts it slowly, drinks for a long time and never looks at Leo; Leo waits for a look and gives up"""
    gp, leo = FIG["GRANDPA"], FIG["TEEN"]; old = [k for q, k in CALL["GRANDPA"] if q == "sip"][-1]["prop"]; E_ = lambda k, d: float(os.environ.get(k, d)); rest(gp); [setattr(o, q, True) for o in [old, *old.children_recursive] for q in ("hide_render", "hide_viewport")]
    gp.root.rotation_euler.z = rad(E_("ROT", 9.)); A.upd(); cup = K.get("cup", s=1.16)      # cup, grip, tilt and the angle to the camera are those of the approved sip in Episode 1, clip 8
    P = M.study(gp, lambda: A.pose(gp, "drink", prop=cup, side="R", tip=14), [cup]); yaw, pit = P["head"]; side, rel = P["rel"][cup.name]
    H = Matrix.LocRotScale(M.wm(gp.torso) @ P[side]["TW"], M.rot(M.wm(gp.torso)).to_quaternion() @ P[side]["Q"], None); C = H @ rel; dn = C.to_3x3() @ V(0, 0, -1); dn.normalize(); H2 = Matrix.Translation(dn * E_("GD", .14)) @ H      # the hand sits lower on the cup, the cup stays at his lips
    P["rel"][cup.name] = (side, H2.inverted() @ C); P[side] = dict(P[side], TW=M.wm(gp.torso).inverted() @ H2.translation)
    low = M.level(P, cup, (E_("LX", .42), E_("LY", -1.18), E_("LZ", .50)), gp); T_ = low[side]; tw = M.wm(gp.torso); c_ = V(E_("LX", .42), E_("LY", -1.18), 0); best = None      # hand and cup turn together round the cup's own axis (nobody sees a round cup turn) until the wrist is straight
    for lz in (0., .1, .2):
        for d_ in range(-100, 101, 5):
            q_ = Quaternion((0, 0, 1), rad(d_)); TW = c_ + q_ @ (T_["TW"] - c_) + V(0, 0, -lz); Q_ = q_ @ T_["Q"]; po = M.best_pole(gp, side, TW, Q_); be = M._bend(gp, side, tw @ TW, Q_, po); k_ = be + .10 * abs(d_)
            if best is None or k_ < best[0]: best = (k_, be, d_, lz, dict(T_, TW=TW, Q=Q_, pole=po))
    print("SOUNDS wrist bend low", round(M._bend(gp, side, tw @ T_["TW"], T_["Q"], T_["pole"])), "->", [round(x, 2) for x in best[:4]]); low[side] = best[4]; M.pose_to(gp, low, -1, sides=side); M.take(gp, cup, -1, P); M.idle(gp, .7, blinks=False); M.blink(gp, min(.45, b["lips"] - .8), b["down"] + .5); M.expr(gp, "flat"); L_, D_ = b["lips"], b["down"]; t0 = b.get("raise", L_ - 1.4); raise_cup(gp, t0, L_, D_, P, side, low[side], 6.); M.expr(gp, "sipping_shut", L_ - .25, .25); M.expr(gp, "flat", L_ + .62, .18); bpy.data.objects["GRANDPA_cf" + side].scale = (E_("CF", .44), E_("CF", .44), 1.)
    for g_ in (L_ + .75, *(L_ + 1.55 + .78 * i for i in range(12))):      # three slow swallows: head goes back a little and settles
        if g_ + .6 < D_: M.actor(gp).adds += [("pitch", g_, g_ + .6, lambda u: -3.2 * math.sin(math.pi * u) ** 2), ("z", g_, g_ + .6, lambda u: .018 * math.sin(math.pi * u) ** 2)]
    for ch, v in (("yaw", yaw), ("pitch", pit)): M.move(gp, ch, t0 + .3, v * (.88 if ch == "pitch" else 1), L_ - t0 - .3); M.move(gp, ch, D_, 0, .9)
    M.idle(leo, 1., blinks=False); M.blink(leo, X(1.3), X(3.2)); M.expr(leo, "worried"); M.look(leo, gp, -1, .1, .86); M.move(leo, "lean", X(.5), 3, .8); M.move(leo, "lean", X(1.9), 0, .7); g = b["give_up"]; M.expr(leo, "sad", g - .1, .35); M.look(leo, (-6, 24), g, .55, .95); M.react(leo, "sigh", g + .1, 1.); return dict(slurp=[L_]), push(N, .12, [gp])


def hits(a_, b_, frames):
    """frames on which two things cut into each other (faces that cross)"""
    from mathutils.bvhtree import BVHTree; out = {}
    def tr(root):
        V_, F_ = [], []
        for o in [root, *root.children_recursive]:
            if o.type == "MESH": e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); n = len(V_); V_ += [o.matrix_world @ v.co for v in me.vertices]; F_ += [tuple(i + n for i in p.vertices) for p in me.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(V_, F_)
    for f in frames:
        bpy.context.scene.frame_set(f); k = len(tr(a_).overlap(tr(b_)))
        if k: out[f] = k
    return out


def cut_check(N):
    bag = PROP["trash_bag"][-1]; near = set()
    mine = {o.name for o in [bag, *bag.children_recursive, FIG["MOM"].root, *FIG["MOM"].root.children_recursive]}
    box = lambda o: [f([(o.matrix_world @ Vector(c))[i] for c in o.bound_box]) for f in (min, max) for i in range(3)]
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in mine and not o.hide_render:
            q = box(o)
            if q[0] < -12.5 and q[3] > -17 and q[1] < 13 and q[4] > 7.5 and q[2] < 3 and q[5] > .6: near.add(o.name)
    for n in sorted(near):
        h = hits(bag, bpy.data.objects[n], [*range(1, 16), *range(16, N + 1, 8)])
        if h: print("SOUNDS bag cuts into", n, h)
    print("SOUNDS bag checked against", len(near), "things")


def clip8(c, b, N):
    """she shoots out from behind the door post, talks without any hesitation, and stares"""
    mom = FIG["MOM"]; bag = PROP["trash_bag"][-1]; s = next(q for q in "LR" if mom._held.get(q) is bag); a = M.actor(mom); P = {q: dict(a.hands[q][0][1]) for q in "LR"}; T = M.wm(mom.torso)
    for q in "LR": W, Q = P[q].pop("W"), P[q].pop("Q"); P[q]["TW"] = T.inverted() @ W; P[q]["Q"] = M.rot(T).to_quaternion().inverted() @ Q; a.hands[q][0] = (-1e9, P[q], 1e-6, "smooth")
    P["rel"] = {bag.name: (s, M.wm(mom.props["hand" + s]).inverted() @ M.wm(bag))}; P[s]["TW"] = P[s]["TW"] + M.rot(T).inverted() @ V(0, .24, 0); loose(bag); M.take(mom, bag, -1, P)      # a hand to the right of the still: there the bag cut into the door leaf
    r = M.rot(M.wm(mom.root)); i = V(0, -1, 0); d = r.inverted() @ i; t = b["peek"]      # world direction out of the hiding place
    e = r.inverted() @ V(-1, 0, 0)      # deeper into the kitchen: bag and hand pass behind the post, then come forward
    for ch in ("dx", "dy"):
        k = lambda x, y, ch=ch: -2.35 * x * getattr(d, ch[1]) + 1.45 * y * getattr(e, ch[1]); a.adds.append((ch, -1., 99., lambda u, k=k: k(.83 * (1 - M.smooth(max(0., min(1., (u * 100 - 1 - t) / .22)))) + .17 * (1 - M.smooth(max(0., min(1., (u * 100 - 1 - t - .13) / .26)))), 1 - M.smooth(max(0., min(1., (u * 100 - 1 - t - .13) / .26))))))
    M.idle(mom, .8, blinks=False); M.blink(mom, X(1.55), b["stare"] + 1.1); M.expr(mom, "flat"); say(mom, c, .9, .5); M.look(mom, "camera", -1, .1, 1.); l = c["lines"][0]["words"]; now = l[2][1]; M.react(mom, "nod", l[0][1], .55); M.move(mom, "roll", now - .1, 5, .35); M.move(mom, "roll", b["stare"], 0, .5); M.expr(mom, "flat", b["stare"] - .1, .3); M.freeze(mom, b["stare"] + .3, 9.); return dict(whoosh=[t]), push(N, .06, [mom])


def clip9(c, b, N):
    """dead eyes into the lens; one slow blink, one flat line, silence"""
    leo = FIG["TEEN"]; M.idle(leo, .45, blinks=False); M.blink(leo, b["blink"], b["hold"] + .75); M.expr(leo, "deadpan"); M.look(leo, "camera", -1, .1, 1.); say(leo, c, .40, 0.); down_mouth(leo); M.move(leo, "z", .1, -.035, 1.); M.move(leo, "pitch", c["lines"][0]["t1"], 2.5, .6); M.freeze(leo, b["hold"], 9., .10); return {}, push(N, .14, [leo], anchor="start")


def clip1(c, b, N):
    """he types for his life; she comes up behind the divider; he stops dead and does not dare to turn round"""
    leo, mom = FIG["TEEN"], FIG["MOM"]; t = b["mom_in"]; h_ = (math.degrees(leo.head.rotation_euler.z), math.degrees(leo.head.rotation_euler.x) / .8); kw = [k for q, k in CALL["TEEN"] if q == "typing"][0]; A.pose(leo, "typing", **{**kw, "keep": True, "lift": (0, 0)}); A.upd()
    keys(leo, [(-1, X(1.35)), (X(1.35) + .20, t + .10)], hz=7); M.idle(leo, 1., blinks=False); M.blink(leo, X(1.35) + .07, t + 1.5); M.expr(leo, "focused"); M.look(leo, (h_[0], h_[1] - 6), -1, .1, 1.); M.move(leo, "lean", t + .1, -1, .22, "snap"); M.expr(leo, "manic_closed", t + .1, .10); M.expr(leo, "worried", t + .55, .25); M.freeze(leo, t + .35, 9., .25); M.look(leo, (-26, 4), t + .95, .45, .55); pass
    body_hands(mom); rise(mom, t - .24, 4.2, .72, .36, .18); M.idle(mom, .8, blinks=False); M.blink(mom, t + 1.05); M.expr(mom, "flat"); say(mom, c, .9, .4); [pucker(mom, q[1] + .02, q[1] + .115, .3, .42) for l in c["lines"] for q in l.get("say_words", []) if q[0] == "wǎn"];      # the last Mandarin vowel is quiet: keep it open until it has faded
    M.react(mom, "nod", word(c, "Leo", "MOM"), .5); w = word(c, "dishes"); M.move(mom, "roll", w - .15, 5, .3); return dict(scratch=[t]), push(N, .05, [leo, mom], anchor="start")


def clip2(c, b, N):
    """looks up from the laptop, one open hand comes up: please, ten minutes"""
    leo = FIG["TEEN"]; kw = [k for q, k in CALL["TEEN"] if q == "typing"][0]; side = "R" if [k for q, k in CALL["TEEN"] if q == "polite"][-1]["side"] == "R" else "L"; o = "R" if side == "L" else "L"
    Pz, d, h = into(leo, lambda: A.pose(leo, "typing", **{**kw, "keep": True})); K_ = keys(leo, [(-1, b["look_up"])]); M.idle(leo, 1., blinks=False); M.expr(leo, "worried"); M.look(leo, (h[0] * .3, 12), -1, .1, 1.); relook(leo, h, b["look_up"], .4); [M.move(leo, ch, b["look_up"], v, .45) for ch, v in d.items()]
    ten, sw = word(c, "ten"), word(c, "swear"); beat = [(word(c, "Ivy"), .9), (ten, 1.3), (sw, 1.)]; ex = lambda x: sum(k * math.sin(math.pi * max(0., min(1., (x - t + .14) / .42))) ** 2 for t, k in beat); up = dict(Pz[side], off=lambda x: (V(0, -.09 * ex(x), .13 * ex(x)), -7 * ex(x))); a = M.actor(leo); a.to(side, max(b["hand_up"], word(c, "I'm") - .13), up, .56, "smooth"); M.blink(leo, b["look_up"] + .1, word(c, "right") + .2, ten - .3)
    say(leo, c); M.move(leo, "lean", ten - .15, d["lean"] + 5, .35); M.move(leo, "roll", ten - .1, 5, .4); M.move(leo, "roll", sw - .1, -3, .4); M.react(leo, "nod", sw, .6); M.expr(leo, "smile", sw + .1, .3); return {}, push(N, .06, [leo])


def clip2b(c, b, N):
    """a slow nod with a smile that promises nothing good, then she walks back to the kitchen"""
    mom = FIG["MOM"]; M.idle(mom, 1., blinks=False); M.blink(mom, .15, X(1.15)); M.expr(mom, "smile"); M.look(mom, "camera", -1, .1, .7); say(mom, c); y = word(c, "you"); M.actor(mom).talks and pucker(mom, y + .11, y + .28); M.react(mom, "nod", b["nod"], 1.7, 1.5); w = b["walk"]; M.look(mom, "front", w - .05, .3, 1.); M.expr(mom, "flat", w, .3); p = mom.root.location; M.walk(mom, (-8.6, 4.2), w, N / FPS + .5, via=((p.x + .3 * (-8.6 - p.x), p.y + .3 * (4.2 - p.y) - .3),)); return dict(steps=[w + .3]), push(N, .0, [], move="none")


def clip3(c, b, N):
    """two words typed, then her head is beside his ear; both hands fly off the keys"""
    leo, mom = FIG["TEEN"], FIG["MOM"]; t = b["pop"]; kw = [k for q, k in CALL["TEEN"] if q == "typing"][0]; Pz, d, h = into(leo, lambda: A.pose(leo, "typing", **{**kw, "keep": True})); keys(leo, [(.05, .5), (.68, b["type_end"])], hz=7); M.idle(leo, 1., blinks=False); M.blink(leo, .56, t + 1.5); M.expr(leo, "focused"); M.move(leo, "lean", -1, 3, .001)
    [M.move(leo, ch, t + .08, v, .24, "settle") for ch, v in d.items()]; mo, mi = word(c, "Mom", "TEEN"), word(c, "minute"); pk = lambda x, t0, k, d=.5: k * math.sin(math.pi * max(0., min(1., (x - t0 + .10) / d)) ** .7) ** 2; amp = lambda x: pk(x, mo, 1.25) + pk(x, word(c, "hasn't"), .7) + pk(x, word(c, "been"), .7) + pk(x, mi, 1.3)
    for q in "LR":      # his hands talk with him from the first word; before it they tremble a little
        g = 1 if q == "R" else -1; tr = lambda x: .018 * math.sin(6.283 * 5 * x) * M.smooth((x - t - .3) / .2) * M.smooth((mo - .1 - x) / .2); Pz[q] = dict(Pz[q], off=lambda x, g=g, tr=tr: (V(g * .12 * amp(x), -.16 * amp(x), .32 * amp(x) + tr(x)), -16 * amp(x)))
    M.actor(leo).adds += [("z", 0, N / FPS, lambda u: .085 * amp(u * N / FPS)), ("lean", 0, N / FPS, lambda u: 5.5 * amp(u * N / FPS))]; M.pose_to(leo, Pz, t + .08, .24, ease="settle"); relook(leo, h, t + .08, .26); M.expr(leo, "manic_closed", t + .06, .1); say(leo, c); m = word(c, "minute"); M.actor(leo).talks and wider(leo, m, m + .3, 3.); L_ = c["lines"][1]; M.expr(leo, "worried", L_["t0"] - .25, .2); m = word(c, "minute"); M.react(leo, "nod", word(c, "even"), .7); M.move(leo, "lean", m - .1, d["lean"] + 5, .25)
    body_hands(mom); rise(mom, t - .06, 2.3, .55, .20, .06); M.idle(mom, .8, blinks=False); M.blink(mom, t + .9, L_["t0"] + .5); M.expr(mom, "flat"); say(mom, c, 1., .5); M.expr(mom, "angry", word(c, "not"), .25); M.move(mom, "roll", word(c, "not") - .1, 5, .3); return dict(pop=[t]), push(N, .04, [leo, mom], anchor="start")


def clip4(c, b, N):
    """her speech: chin forward on every question, a look to heaven for the twelve hours, back at him for the villain; he sinks further and further"""
    leo, mom = FIG["TEEN"], FIG["MOM"]; sp = PROP["sponge"][-1]; W = lambda w: word(c, w, "MOM"); P = body_hands(mom); carry(mom, sp, P); M.idle(mom, 1., blinks=False); M.expr(mom, "angry"); say(mom, c, 1., .18); down_mouth(mom, -4.6, W("work") - .1, W("ask") - .05); M.blink(mom, X(1.15), W("twelve") + .1, W("dishes") + .3, X(7.9)); a = M.actor(mom); h0 = (math.degrees(mom.head.rotation_euler.z), math.degrees(mom.head.rotation_euler.x) / .8)
    for w, k in (("annoying", .7), ("honest", 1.1), ("mom", .9), ("one", .6), ("dishes", 1.2), ("villain", 1.)): M.react(mom, "nod", W(w) - .08, k, .55); a.adds.append(("lean", W(w) - .15, W(w) + .55, lambda u, k=k: 4.5 * k * math.sin(math.pi * u) ** 2))
    M.expr(mom, "sad", W("work") - .1, .35); M.look(mom, (h0[0] + 34, -14), W("work") - .1, .45, 1.); M.expr(mom, "angry", W("ask"), .3); M.look(mom, h0, W("ask") + .1, .35, 1.); M.move(mom, "roll", W("suddenly"), 6, .4)
    body_hands(leo, True); M.idle(leo, 1., blinks=False); M.expr(leo, "worried"); shut(leo, X(2.1), X(2.1) + .8); M.blink(leo, X(.8), X(4.3), X(6.9)); al = M.actor(leo); al.adds.append(("roll", 0, N / FPS, lambda u, D=N / FPS: 2.2 * math.sin(2.0 * u * D))); M.move(leo, "pitch", W("honest"), 3, .8); M.move(leo, "lean", W("honest"), 3, 1.); M.move(leo, "lean", W("dishes") - .1, 6, .35); M.move(leo, "z", W("dishes") - .1, -.04, .35); M.expr(leo, "sad", W("dishes"), .3); return dict(boom=[b["honest"]]), push(N, .05, [leo, mom], anchor="end")


def clip7(c, b, N):
    """comes back from the kitchen wiping his hands on the jacket, drops onto the bench, hands on the keys, one long happy breath"""
    leo = FIG["TEEN"]; kw = [k for q, k in CALL["TEEN"] if q == "typing"][0]; T_, S_, G_ = b["touch"], b["sit"], b["type"]; base = {q: dict(M.actor(leo).hands[q][0][1]) for q in "LR"}; n = 10; ps = []
    Pz, d, h = into(leo, lambda: A.pose(leo, "wipe_hands", phase=0., low=.56, amp=.13)); a = M.actor(leo); tr = leo.torso.rotation_euler.copy(); hr = leo.head.rotation_euler.copy(); M.CAST.clear()
    for i in range(n): A.pose(leo, "wipe_hands", phase=i / n, low=.56, amp=.13); A.upd(); T = M.wm(leo.torso); ps.append({q: (T.inverted() @ M.wm(leo.props["hand" + q]), leo.arms[q].matrix_basis.to_3x3() @ V(0, 0, -1)) for q in "LR"})
    A.pose(leo, "wipe_hands", phase=0., low=.56, amp=.13); A.upd(); a = M.actor(leo); end = b["wipe_end"]
    def at(q):
        def fn(t):
            x = (min(t, end + .2) * 1.5 + (.5 if q == "L" else 0)) % 1 * n; i = int(x) % n; u = x - int(x); m0, m1 = ps[i][q][0], ps[(i + 1) % n][q][0]; m = Matrix.LocRotScale(m0.translation.lerp(m1.translation, u), m0.to_quaternion().slerp(m1.to_quaternion(), u), None); m.translation.x += (1 if q == "R" else -1) * .10 * (1 + math.sin(6.283 * x / n)); w = M.wm(leo.torso) @ m; return w.translation, M.rot(w).to_quaternion()
        return fn
    for q in "LR": a.hands[q][0] = (-1e9, dict(fn=at(q), pole=ps[0][q][1], kind=a.hands[q][0][1]["kind"]), 1e-6, "smooth")
    K_ = keys(leo, [(G_, 99)], hz=6, base=base); hov = {q: dict(K_[q], fn=lambda t, g=K_[q]["fn"]: (g(t)[0] + V(0, -.02, .30 + .02 * math.sin(3 * t)), g(t)[1])) for q in "LR"}; [(a.to(q, end, hov[q], S_ + .30 - end, "smooth", (0, 0, .25)), a.to(q, T_ - .30, K_[q], .30, "smooth")) for q in "LR"]; up = .62; go = b["arrive"]
    legs = [o for l in leo.legs.values() for o in [l, *l.children_recursive]] + [o for l in (getattr(leo, "knees", None) or {}).values() for o in [l, *l.children_recursive]]; fs = fr(S_ + .10)
    for q in "LR": M.move(leo, "leg" + q, -1, math.degrees(a.leg0[q]), .001); M.move(leo, "leg" + q, S_, 0, .3)
    for o in set(legs):
        for f, on in ((1, True), (fs, False)): o.visible_camera = on; o.keyframe_insert("visible_camera", frame=f)
    M.move(leo, "dx", -1, 2.7, .001); M.move(leo, "z", -1, up, .001); M.move(leo, "dx", 0, 0, go, "smooth"); M.move(leo, "z", S_, 0, .42, "settle"); a.adds += [("z", 0, go, lambda u: .06 * abs(math.sin(math.pi * 3 * u)) * (1 - u) ** .3), ("roll", 0, go, lambda u: 2.5 * math.sin(math.pi * 3 * u) * (1 - u)), ("lean", S_ - .1, S_ + .6, lambda u: 8 * math.sin(math.pi * u) ** 2)]
    M.move(leo, "twist", -1, -14, .001); M.move(leo, "twist", go - .3, 0, .5); M.idle(leo, 1., blinks=False); M.expr(leo, "flat"); M.look(leo, (-18, 8), -1, .1, 1.); M.look(leo, "camera", word(c, "Done") - .1, .4, .8); relook(leo, h, S_ + .3, .5); say(leo, c); M.expr(leo, "smile", word(c, "Finally") - .2, .4); M.blink(leo, .5, S_ + .1); [M.move(leo, ch, T_ - .5, v, .6) for ch, v in d.items()]; M.react(leo, "sigh", b["sigh"], 1.4); shut(leo, T_ - .05, G_ - .25); M.look(leo, (h[0] * .3, 12), G_ - .3, .4, 1.); M.expr(leo, "grin", G_ + .1, .4); return dict(chime=[S_ + .2]), push(N, .07, [leo], anchor="end")


ACT = {"1": clip1, "2": clip2, "2b": clip2b, "3": clip3, "4": clip4, "7": clip7, "6": clip6, "3a": clip3a, "5": clip5, "8": clip8, "9": clip9}


def mouths(c, N):
    """who opens the mouth when: nobody but the speaker, and nobody during a voice-over. -> warnings; the opening of every frame goes to MOUTH"""
    bad = []
    for a in list(M.CAST.values()):
        cid = a.f.cid; own = [q for l in c["lines"] if l["who"] == cid and not l["vo"] for q in l.get("talking") or [[l["t0"], l["t1"]]]]; oth = [q for l in c["lines"] if l["who"] != cid or l["vo"] for q in l.get("talking") or [[l["t0"], l["t1"]]]]; op = []
        for i in range(N): a.body(i / FPS); op.append(a.face(i / FPS)[2][0])
        MOUTH[cid] = [round(float(x), 3) for x in op]; T = [i / FPS for i in range(N)]; ins = lambda t, R, m=0.: any(x - m <= t <= y + m for x, y in R)
        st = [i + 1 for i, t in enumerate(T) if ins(t, oth) and not ins(t, own, .15) and op[i] > .10]; talk = [op[i] for i, t in enumerate(T) if ins(t, own)]
        print("MOUTH", cid, "open while speaking: median", round(float(np.median(talk)), 2) if talk else "-", "max", round(max(talk), 2) if talk else "-", "| open while someone else speaks, frames:", st or "none")
        if st: bad.append(f"mouth of {cid} open during another voice f{st[0]}-{st[-1]}")
    return bad


def main(w):
    t0 = time.time(); c = CU["clips"][w]; N = round(c["length"] * FPS); out = f"{H}/{WK}/{w}"; os.makedirs(out, exist_ok=True); sc = stage(w); import look; lk = look.apply(sc, w, FIG, PROP); print("SOUNDS look:", lk); sc.render.fps = FPS; M.begin(); warp(w, c); warn = []; own = f"{H}/shot_{w}.py"
    if os.path.exists(own): exec(compile(open(own, encoding="utf-8").read(), own, "exec"), globals()); print("SOUNDS own version of the shot from", own)      # may define a new clip<w>(c, b, N) and anything else for this shot only
    ACT[w] = globals()["clip" + w]
    snd, cam = ACT[w](c, c["beats"], N); print("SOUNDS", snd)
    if M.CAST: warn += mouths(c, N); M.bake(N, FPS, out + "/faces")
    sc.frame_start, sc.frame_end = 1, N; still = N // 2; sc.frame_set(still); A.upd()
    if w == "8": cut_check(N)
    if callable(cam): print("RIDE", cam(N))
    else:
        x = CK.ride((1, N), cam["move"], cam["amount"], cam["anchor"], cam["who"] if cam["who"] is not None else list(FIG.values()), [], name="ride"); print("RIDE", x["amount"], "of", cam["amount"], x["fails"]); warn += x["fails"][:4]
    if M.CAST:
        try: M.check(N, FPS, res=(1080, 1920))
        except Exception as e: warn.append(f"check: {e}")
    look.finish(sc, w); A.upd()      # part of the look that needs the finished shot (arms, camera, last frame)
    sys.path.append(H); import contacts; contacts.run(N, FIG, PROP, M, out + "/contacts.json")
    json.dump(snd, open(out + "/sounds.json", "w")); code = hashlib.md5(f"{w}{time.time()}".encode()).hexdigest()[:10]; d = f"{H}/{WK}/{w}"; import shutil; shutil.rmtree(d + "/pack", ignore_errors=True)
    bpy.context.preferences.filepaths.save_version = 0; raw = d + "/build.blend"; bpy.ops.wm.save_as_mainfile(filepath=raw); sys.path.insert(0, S5 + "/studio_farm"); import portable; portable.make_portable(raw, d + "/pack", code); os.remove(raw)
    json.dump(dict(code=code, frames=N, camera="moving", warnings=warn, look=lk, mouth=MOUTH, timing=c, seconds=round(time.time() - t0)), open(d + "/built.json", "w")); print("BUILT", w, code, N, round(time.time() - t0), "s", warn, flush=True)
if __name__ == "__main__": main(sys.argv[1])
