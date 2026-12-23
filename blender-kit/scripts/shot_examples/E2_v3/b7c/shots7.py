"""shots7.py : s7b (Leo claps the laptop shut, grabs the yellow sponge, out of the picture) and s8 (back with the clean sponge, 00:00, ring, sits, smiles) of Episode 2 V3.
Run through run7.py. E2_v2 is used as a library, never edited. Seconds of the shot; beats and length come from ../timing.json, every number that may change is in CFG."""
import math, inspect, os, sys, bpy, ep2_motion as Z
from mathutils import Vector
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import props as P3
V = lambda *a: Vector(a); M, A, K, ep2, fr = Z.M, Z.A, Z.K, Z.ep2, Z.fr; rad = math.radians; TOP = 1.843
CFG = dict(
    s7b=dict(cam0=(1.55, -6.6, 4.75), at0=(.12, 1.9, 3.30), cam1=(1.45, -6.2, 4.70), at1=(.22, 1.9, 3.26), lens=38, time="05:20", out=5.6, grab_dx=1.50, up=.62),
    s8=dict(cam0=(1.55, -6.8, 4.75), at0=(.12, 1.9, 3.38), cam1=(1.35, -5.8, 4.60), at1=(-.22, 1.9, 3.36), lens=38, out=3.9, up=.62))


def pre(shot):
    """laptop of the props helper and my camera go into S1's staging of shot 7 (in memory only)"""
    C = CFG[shot]; s = inspect.getsource(ep2.run)
    if shot == "s8": a = "leo, lp = seat(-14, (-.05, -.1), page=1, lap=-28)"; assert s.count(a) == 1; s = s.replace(a, "leo, lp = seat(0, (-.45, -.1), page=1)")      # seat and laptop of s9a's first frame
    for a, b in (('lp = K.get("essay_laptop", s=.88, pages=(K2.ESSAY + K2.MORE[0], K2.ESSAY + K2.MORE[0] + K2.MORE[1])); K2.page_set(lp, page)', 'lp = K.get("essay_screen", id="essay_laptop0", s=.88, first=650)'),
                 ('shot((-1.5, -6.9, 4.45), (.10, 2.3, 3.85), 40, [leo], key=282)', f'shot({C["cam0"]}, {C["at0"]}, {C["lens"]}, [leo], fst=1.3, key=282)')): assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    exec(compile(s, "ep2_run_v3", "exec"), ep2.__dict__)
def table_things(turn, time, wet):
    x, y, r = P3.PLACE[turn]; t = K.get("red_timer", id="timer0", loc=(x, y, TOP), rot=r, t=time); x, y, r = P3.PLACE["sponge"]; s = K.get("wet_sponge", id="sponge_v3", loc=(x, y, TOP), rot=r, wet=wet); A.upd(); return t, s
def cam(C, focus=(-.05, 1.55, 3.8)):
    def ride(N):
        sc = bpy.context.scene; o = sc.camera; n = bpy.data.objects.new("ride", bpy.data.cameras.new("ride")); sc.collection.objects.link(n); n.data.sensor_width, n.data.sensor_fit = o.data.sensor_width, o.data.sensor_fit; n.data.lens = C["lens"]; n.data.clip_start = .05; n.data.dof.use_dof = True; n.data.dof.aperture_fstop = o.data.dof.aperture_fstop; sc.camera = n; F = V(*focus)
        for f in range(1, N + 1):
            u = (f - 1) / max(1, N - 1); w = .6 * u + .4 * u * u * (3 - 2 * u); e = V(*C["cam0"]).lerp(V(*C["cam1"]), w); a = V(*C["at0"]).lerp(V(*C["at1"]), w); q = (a - e).to_track_quat("-Z", "Y"); n.location = e; n.rotation_euler = q.to_euler("XYZ"); n.data.dof.focus_distance = (F - e).dot(q @ V(0, 0, -1)); [n.keyframe_insert(p, frame=f) for p in ("location", "rotation_euler")]; n.data.dof.keyframe_insert("focus_distance", frame=f)
        return "own camera, slow push"
    return ride
def legs(leo, spans):
    """legs in the picture only while he stands (seated they would show as soles under the table)"""
    for o in {o for l in (*leo.legs.values(), *(getattr(leo, "knees", None) or {}).values()) for o in [l, *l.children_recursive]}:
        for f, on in spans: o.visible_camera = on; o.keyframe_insert("visible_camera", frame=f)


def reachable(leo, side, W, t, dur, leans=(12, 16, 20, 24, 28), dxs=(0, .15, .3, .45), twist=0):
    """bends and shifts the body just as far as the arm needs to really get to the prop; -> what is left over"""
    a = M.actor(leo); best = None; keep = {c: list(a.T[c].k) for c in ("lean", "dx", "twist")}
    for dx in dxs:
        for ln in leans:
            for c_ in keep: a.T[c_].k = list(keep[c_])
            M.move(leo, "lean", t - dur, ln, dur * .8, "smooth"); M.move(leo, "dx", t - dur, dx, dur * .75, "smooth"); M.move(leo, "twist", t - dur, twist, dur * .8, "smooth"); M._ready(a, t); miss = M.solve(leo, side, W, V(M.SX[side] * .35, .3, -1), a.lim[side])[2]
            if best is None or miss < best[0] - .005: best = (miss, ln, dx, {c_: list(a.T[c_].k) for c_ in keep})
            if miss < .008: break
        if best[0] < .008: break
    for c_ in keep: a.T[c_].k = best[3][c_]
    M._ready(a, t); print("SOUNDS reach miss", round(best[0], 3), "lean", best[1], "dx", best[2]); return best[2]


FLAT = V(-.85, -.85, -.35).normalized(); QW = M.handq(FLAT, (0, 0, 1))
def top_grip(s):
    """how the sponge hangs under a hand that takes it from above (picture right hand)"""
    return M._H(V(0, 0, 0), QW).inverted() @ (M.Matrix.Translation(FLAT * .30 + V(0, 0, -.40)) @ M.rot(M.wm(s)).to_4x4())


def s7b(c, b, N):
    """right palm claps the lid shut, left hand already has the sponge, up and gone to the right"""
    C = CFG["s7b"]; leo = Z.FIG["TEEN"]; lp = Z.PROP["essay_screen"][-1]; kw = [k for q, k in Z.CALL["TEEN"] if q == "typing"][0]; A.pose(leo, "typing", **{**kw, "keep": True, "lift": (0, 0)}); A.upd()
    t, s = table_things("timer_to_mom", C["time"], True); P3.timer_tick(t, 1, N, C["time"], first=13); a = M.actor(leo); lid = next(o for o in lp.children_recursive if o.name.endswith("_lid")); ck, g = b["click"], b["grab"]; kind = a.hands["L"][0][1]["kind"]
    M.touch(leo, lid, (-.34, .005, .62), (0, 1, 0), -1, side="L", dur=.01, fingers=(0, 0, -1)); d = .42; M.swing(lid, ck - .62 * d, 90, d, "X", "slam")
    a.hands["R"][0] = (-1e9, dict(at=(.10, .12, -.93), up=(1, 0, 0), pole=(.15, -1., 0), kind=kind, arc=None), 1e-6, "smooth"); a.to("L", ck + .01, dict(at=(.12, -.02, -.94), up=(1, 0, 0), pole=(.15, -1., 0), kind=kind), .22, "smooth")
    r = .27; up0 = ck + .02; M.move(leo, "lean", -1, 6, .001); M.move(leo, "z", up0, C["up"], .30, "smooth"); [M.move(leo, "leg" + q, up0, math.degrees(a.leg0[q]), .25) for q in "LR"]; dx = reachable(leo, "R", (M._H(s.location, M.rot(M.wm(s)).to_quaternion()) @ top_grip(s).inverted()).translation, g, .38, leans=(14, 18, 22, 26, 30, 34), dxs=(C["grab_dx"], C["grab_dx"] + .15), twist=-26); gr = top_grip(s); a.to("R", .16, dict(W=V(1.95, .10, 2.95), Q=QW, pole=V(1.2, .1, -.25), kind=kind), .33, "smooth", (.12, 0, .1)); M.take(leo, s, g - r, dict(R=dict(pole=V(1.2, .1, -.25), kind=kind), rel={s.name: ("R", gr)}), r); M.carry(leo, g + .02, s, "R", at=(-.05, .62, -.25), dur=.35); a.hands["R"][-1][1]["kind"] = kind; go = g + .06
    M.move(leo, "lean", g + .02, 4, .3); M.move(leo, "twist", g, 20, .4); M.move(leo, "dx", go, C["out"], 1.54 - go, "hit"); legs(leo, [(1, False), (fr(up0 + .20), True)])
    a.adds += [("roll", go, 1.5, lambda u: 5 * math.sin(math.pi * u))]
    M.idle(leo, .7, blinks=False); M.expr(leo, "focused"); M.look(leo, s, .10, .22, .62); M.move(leo, "pitch", ck, -16, .25); M.move(leo, "pitch", g + .02, 0, .25); M.look(leo, (38, 2), g + .05, .25, 1.); A.upd(); return dict(click=[ck], grab=[g]), cam(C)


def s8(c, b, N):
    """rushes in, lets the clean sponge fall beside the timer, 00:00, it rings and hops, he freezes; then he drops onto the bench and smiles"""
    C = CFG["s8"]; leo = Z.FIG["TEEN"]; lp = Z.PROP["essay_screen"][-1]; P3.lid(lp, 1); A.upd(); HT = [k for q, k in Z.CALL["TEEN"] if q == "typing"][0]["table"]
    A.pose(leo, "arms_on_table", table=HT, reach=-.30, wide=1.50, angle=.10, hands="L"); A.upd()
    t, s = table_things("timer_to_mom", "00:02", False); D, R0, R1, S_ = b["drop"], b["ring"], b["ring_end"], b["sit"]; P3.timer_tick(t, 1, fr(R1), "00:02", first=fr(R0) - 24); P3.timer_ring(t, fr(R0), fr(R1)); x, y, r = P3.PLACE["sponge"]
    a = M.actor(leo); rest = {q: dict(a.hands[q][0][1]) for q in "LR"}; Mp = M.wm(s).copy(); grip = next(o for o in s.children_recursive if o.get("use") == "scrub"); Gw = M.wm(grip); relp = M._H(Gw.translation, M.rot(Gw).to_quaternion()).inverted() @ Mp      # palm on top of the sponge
    M.move(leo, "dx", -1, C["out"], .001); M.move(leo, "z", -1, C["up"], .001); [M.move(leo, "leg" + q, -1, math.degrees(a.leg0[q]), .001) for q in "LR"]; M._ready(a, -.5); Qw = QW; Q0 = M.rot(M.wm(leo.torso)).to_quaternion().inverted() @ Qw; kind = a.pick("R", M.OPEN); hold = dict(at=(-.05, .60, -.20), q=Q0, up=(0, 0, 1), pole=(.35, -.1, -1), kind=kind)
    side_rel = top_grip(s); P = dict(L=rest["L"], R=hold, rel={s.name: ("R", side_rel)}); a.hands["R"][0] = (-1e9, dict(hold, arc=None), 1e-6, "smooth"); a.hands["L"][0] = (-1e9, dict(at=(0, .20, -.90), up=(0, 0, 1), pole=(.2, -.6, -.6), kind=kind, arc=None), 1e-6, "smooth"); M.take(leo, s, -1, P)
    M.move(leo, "dx", 0, 1.60, .56, "settle"); M.move(leo, "dx", S_ - .10, 0, .50); M.move(leo, "twist", D, 0, .4); a.adds += [("z", 0, .6, lambda u: .07 * abs(math.sin(math.pi * 2 * u)) * (1 - u) ** .3), ("roll", 0, .6, lambda u: -4 * math.sin(math.pi * u))]
    z0 = TOP + .52; fall = math.sqrt(2 * (z0 - TOP) / 30.); rel = D - fall; w = (M.Matrix.Translation(V(x, y, z0)) @ M.rot(Mp).to_4x4() @ side_rel.inverted()).translation; reachable(leo, "R", w, rel, .42, dxs=(1.60, 1.75), leans=(16, 20, 24, 28, 32), twist=-26)
    a.to("R", .16, dict(W=w, Q=Qw, pole=V(.35, .1, -1), kind=kind), rel - .18, "smooth"); land = M.drop(s, rel, to=(x, y), floor=TOP, rest=(0, 0, r), rest_z=TOP, bounce=.10); print("SOUNDS sponge lands", round(land, 3), "wanted", D); P3.sponge_squash(s, fr(land), .62)
    a.to("R", rel + .02, dict(at=(-.05, .55, -.50), up=(0, 0, 1), pole=(.4, -.1, -1), kind=kind), .30, "smooth", (.30, 0, .15))
    M.move(leo, "lean", D + .02, 3, .25); M.react(leo, "flinch", R0 + .02, .8); M.expr(leo, "focused"); M.expr(leo, "manic_closed", R0 + .04, .08); M.look(leo, V(x, y, TOP + .2), -1, .1, .45); M.move(leo, "pitch", .20, -16, .25); M.move(leo, "pitch", D + .02, 0, .25); M.look(leo, t, D + .02, .18, .70)
    M.move(leo, "z", S_, 0, .42, "settle"); [M.move(leo, "leg" + q_, S_, 0, .3) for q_ in "LR"]; legs(leo, [(1, True), (fr(S_ + .10), False)]); a.adds += [("lean", S_ - .1, S_ + .6, lambda u: 9 * math.sin(math.pi * u) ** 2)]
    a.to("L", S_ + .15, rest["L"], .55, "smooth"); a.to("R", S_ - .15, dict(at=(.30, -.05, -.55), up=(0, 0, 1), pole=(.6, -.6, -.4), kind=kind), .21, "smooth"); a.to("R", S_ + .22, rest["R"], .33, "smooth")      # timer and sponge stand in front of this arm: it stays down beside him
    M.expr(leo, "smile", S_ + .10, .30); M.look(leo, "camera", S_ + .15, .45, .9); M.react(leo, "sigh", S_ + .75, 1.3); M.expr(leo, "grin", b["chime"] + 1.1, .4); M.expr(leo, "smile", N / 24 - .55, .35); M.blink(leo, .3, S_ + .12, S_ + 1.55); M.move(leo, "roll", S_ + .9, 4, .7); M.idle(leo, 1., blinks=False); A.upd()
    print("PLACES SOUNDS laptop", [round(v, 3) for v in lp.matrix_world.translation], "timer", [round(v, 3) for v in t.matrix_world.translation], "Leo", [round(v, 3) for v in leo.root.matrix_world.translation]); return dict(drop=[land], ring=[R0, R1], chime=[b["chime"]]), cam(C)


def s7b_c(c, b, N): r = s7b(c, b, N); return r
def s8_c(c, b, N): r = s8(c, b, N); return r
S = {"s7b_c": ("7", s7b_c, lambda: pre("s7b")), "s8_c": ("7", s8_c, lambda: pre("s8"))}
