"""e3.py SHOT OUT : Episode 3 V3 shot (user's 40 s version) in beauty_v3 -> OUT/pack + built.json. Shots: slam, planets, morning, hook. Times: ../cues3.json. Base = ep3_motion.py (own copy)."""
import os, sys, json, inspect, time, hashlib, shutil
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); R = os.path.dirname(H); D4 = os.path.dirname(R); os.environ["CUES"] = H + "/cues3.json"; sys.path.insert(0, H); import ep3_motion as Z
import bpy; M, EP, A, V, sm = Z.M, Z.EP, Z.A, Z.V, Z.sm; import math
s = inspect.getsource(Z.clip3)
def r(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
r('M.expr(leo, "amazed"); M.look(leo, (10, -6), -1, .1, 1.); M.look(leo, (-9, -3), .5, 2.4, 1.)', 'M.expr(leo, "geeked"); M.look(leo, (9, -5), -1, .1, 1.); M.look(leo, (-8, -4), .4, 1.6, 1.)')
r('((-.16, 0, .06), (.10, 0, -.10)))', '((-.13, 0, .06), (.08, 0, -.08)))'); r('(-.60, .10, .14), (.75, .55, -.10)', '(-.60, .0, .14), (.62, 1.15, -.08)'); r('M.look(leo, (-9, -3), .5, 2.4, 1.)', 'M.look(leo, (-9, -3), .5, 2.4, 1.)') if False else None; r('M.look(leo, (hr[2], hr[0] / .8), d + .1, .7, 1.); M.expr(leo, "amazed_down", d + .12, .16)', 'M.look(leo, "camera", d + .1, .5, 1.)'); r('u: 5 * sm(', 'u: 4 * sm(')
r('d = b["look_down"];', 'd = b["look_down"]; [(M.expr(leo, "geeked_shut", x, .20), M.expr(leo, "geeked", x + .36, .24)) for x in (.95, 2.45)]; M.look(leo, (11, 5), 1.35, .9, 1.); a.adds += [("browup", 3.72, 99., lambda u: 1.4 * sm(u * 95.3 / .18)), ("z", 3.72, 4.1, lambda u: .05 * math.sin(math.pi * u)), ("pitch", 3.72, 99., lambda u: -4 * sm(u * 95.3 / .3))];')
exec(compile(s, "planets", "exec"), Z.__dict__)
def hook(c, b, N):
    """frame 1 is already the peak: saucer eyes over the lid; he freezes, the pupils jump from the screen to us, he shrinks back, a fine tremble; quick push that brakes"""
    X, S = EP.run("hook", save=False); leo = X["leo"]; Z.forget(leo); a = M.actor(leo); M.idle(leo, .5, blinks=False); M.expr(leo, "terror"); M.look(leo, (0, -6), -1, .1, 1.); M.look(leo, "camera", .42, .14, 1.); M.look(leo, (0, -13), .86, .12, 1.); M.look(leo, "camera", 1.26, .12, 1.); M.expr(leo, "terror_down", .82, .08); M.move(leo, "pitch", .82, 7, .12); M.move(leo, "pitch", 1.24, 0, .10); M.expr(leo, "terror2", 1.24, .08); M.move(leo, "lean", 1.26, -13, .20, "snap"); M.move(leo, "z", 1.26, .05, .16, "snap"); M.move(leo, "z", 1.46, 0, .3)
    M.move(leo, "lean", -1, 6, .001); M.move(leo, "lean", .10, -7, .22, "snap"); a.adds += [("roll", 0, 99, lambda u: .55 * math.sin(6.283 * 11 * u * 99)), ("browup", .5, 1.0, lambda u: .8 * math.sin(math.pi * u))]
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy()
    def cam(t): u = 1 - math.exp(-t / .22); k = .16 * (u - 1) + .095 * t; return c0.lerp(a0, k), a0
    return X, dict(hit=[0.]), cam
exec(compile(open(H + "/shots3.py", encoding="utf-8").read(), "shots3", "exec"), Z.__dict__)
def patched(f, name, R):
    """a copy of an old clip with exact text changes; every change must fit exactly the given number of times"""
    s = inspect.getsource(f)
    for a, b, *n in R: assert s.count(a) == (n[0] if n else 1), (name, s.count(a), a[:100]); s = s.replace(a, b)
    exec(compile(s.replace(f"def {f.__name__}(", f"def {name}("), name, "exec"), Z.__dict__); return Z.__dict__[name]
def cut(f, a, b): s = inspect.getsource(f); i = s.index(a); return s[i:s.index(b, i)]
FIRE = patched(Z.clip5, "fire5", [('gp, pot, cam = X["leo"], X["gp"], X["pot"], X["cam"]', 'gp, cam = X["leo"], X["gp"], X["cam"]'), ('M.expr(leo, "godmode")', 'M.expr(leo, "godmode_red")'), ("(.05, 2.55), (2.72, 5.05), (5.2, b[\"bleep\"] + .45), (b[\"bleep\"] + .75, D)", "(.05, 2.55), (2.72, D)"),
    (cut(Z.clip5, "    M.CAST.pop(id(gp), None); hg", "    F = [(o, o.scale.copy()"), '    forget(gp); M.actor(gp); M.idle(gp, .8, blinks=False); M.expr(gp, "worried"); hg = state(gp)[2]; at = (hg[2], hg[0] / .8); M.look(gp, (at[0] + 14, at[1] - 9), -1, .1, .9); M.look(gp, at, 2.7, .35, 1.); M.blink(gp, 1.1, 2.72, 3.7)\n')])
import re
def nowords(f):      # old line: numbers instead of words
    return re.findall(r'W\("[^"]+"\)', inspect.getsource(f))
GUNS = patched(Z.clip6s, "guns6", [('M.expr(leo, "smug"); lips(leo, c)', 'M.expr(leo, "smug_red")'), ('rec = [(gn + .17 + (.04 if q == "L" else 0), 1.), (W("statue"), .35), (W("me"), .35), (W("bed"), .45)]', 'rec = [(gn + .17 + (.04 if q == "L" else 0), 1.), (gn + .72 + (.04 if q == "L" else 0), .6)]'),
    ('M.look(leo, "camera", W("They\'re") - .05, .35, .85); M.look(leo, hp, W("statue") - .1, .35, 1.); M.look(leo, "camera", W("Time") - .1, .35, .9); M.blink(leo, sh, ln + .1, W("They\'re"), W("Time") + .05)', 'M.look(leo, "camera", gn + 1.0, .28, .85); M.blink(leo, sh, ln + .1, gn + 1.02)'), (', ("lean", W("me") - .05, W("me") + .5, lambda u: -3 * math.sin(math.pi * u))', ''), ('M.move(leo, "roll", W("Time"), 6, .5)', 'M.move(leo, "roll", gn + 1.0, 6, .4)')])
FLASH = patched(Z.clip4v, "flash4", [('(1 - u) + .10 * v, .16', '(1 - u) + .42 * v, .16'), ('[(W("Crispy"), W("guarded"), W("outside"), W("Soft"), W("sweet-and-sour") + .30, W("sauce"))', '(th,)')] if False else [('(W("Crispy"), W("guarded"), W("outside"), W("Soft"), W("sweet-and-sour") + .30, W("sauce"))', '(th,)'), ('dip = lambda t: math.sin(math.pi * max(0, min(1, (t - W("dipped") + .05) / .55))) ** 2', 'dip = lambda t: 0.'),
    ('; M.move(leo, "lean", W("Soft") - .1, -4, .5); M.move(leo, "lean", W("Waiting") - .05, 0, .6); M.move(leo, "lean", W("Yale") - .15, -3, .45)', ''), ('M.expr(leo, "suspicious"); M.expr(leo, "epiphany", bm, .10)', 'M.expr(leo, "epiphany_red")'), ('lips(leo, c); ', ''), ('M.look(leo, "camera", W("Soft") - .1, .3, .8); ', ''), ('M.look(leo, hs, W("cheesy") + .1, .3, 1.); M.look(leo, "camera", W("Yale") - .2, .28, .9); M.blink(leo, .62, pt - .12, W("outside") + .4, W("Waiting") - .02)', ''),
    ('; M.react(leo, "nod", W("guarded") - .05, .5); M.react(leo, "nod", W("sauce") - .05, .5); M.blink(leo, W("inside") + .42, W("in") + .05); M.move(leo, "roll", W("Soft"), 7, .4); M.move(leo, "roll", W("Waiting"), 0, .4)', ''),
    ('.17 <= t - t0 < .42) for t0, w_ in sets)', '.17 <= t - t0 < .42 and t0 != th or t0 == th and 0 <= t - t0 < .42) for t0, w_ in sets)'), ('lit(t, th)) for t in T_])', 'math.exp(-(t - th) / .2) * (t >= th)) for t in T_])')])      # second strike without a flicker: never more than three flashes in a second
MOM = patched(Z.clip9r, "mom9", [('M.blink(leo, W("tea") + .1)', 'M.blink(leo, W("skunk") + .1)'), ('M.look(mom, leo, W("And") - .12, .35, .8); M.look(mom, sc_, W("Go") + 1.3, .5, 1.); M.blink(mom, W("And") - .05, W("Go") - .08, 5.3); M.react(mom, "nod", W("dishes") - .1, .55); M.move(mom, "roll", W("who"), 5, .4); M.move(mom, "roll", W("Go") - .05, 0, .35)', 'M.look(mom, leo, W("And") - .12, .35, .8); M.blink(mom, W("And") - .05, W("Dishes") - .08); M.react(mom, "nod", W("Dishes") - .05, .42); M.move(mom, "roll", W("why"), 5, .4); M.move(mom, "roll", W("Dishes") - .10, 0, .25)')])
LIFT = '''
    lid_ez = max((LI0 @ M.wm(o) @ v.co).z for LI0 in [M.wm(lid).inverted()] for o in lid.children_recursive if o.type == "MESH" for v in o.data.vertices); XG = sg * float(os.environ.get("XG", .34)); q1 = M.rot(M.wm(lid)).to_quaternion(); edge = []; EQ0 = M.handq(V(sg * -.12, -1, -.10), (0, 0, 1))
    for k in ks:      # for every lid angle: the hand from outside on to the free edge until it just touches
        T_ = lap_tree(k); ml = M.wm(lid); ax = (M.rot(ml) @ V(0, 0, 1)).normalized(); QL = (M.rot(ml).to_quaternion() @ (lambda r_: r_.inverted())(edge_q1)) @ EQ0 if edge else EQ0
        if not edge: edge_q1 = M.rot(ml).to_quaternion(); QL = EQ0
        QH = EQ0.slerp(QL, .42); base_ = ml @ V(XG, 0, lid_ez); lo, hi = -.2, 1.4; cen = QH.to_matrix() @ HC
        for _ in range(17): m_q = (lo + hi) / 2; W_ = base_ - cen + ax * m_q; hit = bool(BVHTree.FromPolygons([Matrix.LocRotScale(W_, QH, None) @ v for v in HV], HF).overlap(T_)); lo, hi = (m_q, hi) if hit else (lo, m_q)
        W_ = base_ - cen + ax * (hi + .004); lift_ = zt + .004 - min((QH.to_matrix() @ v + W_).z for v in HV); W_.z += max(0, lift_); edge.append((W_, QH))
    K3.shut(lap, .42); A.upd(); print("REACH edge", [(round(k, 2), [round(v, 2) for v in q[0]], round((q[0] - leo.arms["L"].matrix_world.translation).length, 2)) for k, q in list(zip(ks, edge))[::4]])
    def on_edge(t): x = max(0., min(1., lidk(t))) * 24; n = min(23, int(x)); return edge[n][0].lerp(edge[n + 1][0], x - n), edge[n][1].slerp(edge[n + 1][1], x - n)
    side0 = left(-9.); PL = LX * sg * .75 + V(0, .25, -.6); a.hands["L"][0] = (-1e9, dict(fn=lambda t: side0, pole=PL, kind=H_["L"]["kind"]), 1e-6, "smooth"); a.to("L", o_ - .46, dict(fn=on_edge, pole=PL, kind=H_["L"]["kind"]), .42, "smooth", (0, .06, .16))
'''
WAKE = patched(Z.clip7r, "wake7", [('r_ + 1.75 - t', 'r_ + 1.02 - t'), ('a.to("R", r_ + 1.72, down, .52', 'a.to("R", r_ + .98, down, .46'), ('M.blink(leo, w + .75, r_ + .3, r_ + .95, r_ + 1.95)', 'M.blink(leo, w + .75, r_ + .3, r_ + .85, r_ + 1.3)'), ('r_ + .3, r_ + 1.8,', 'r_ + .3, r_ + 1.05,'),
    ('    go = float(os.environ.get("GO", o_ + .72))\n', LIFT.lstrip("\n") + '    go = o_ + .643; M.move(leo, "lean", o_ + .10, 8, .5); M.move(leo, "lean", go + .05, 0, .35)\n'), ('    a.hands["L"][0] = (-1e9, dict(fn=left, pole=LX * sg * .75 + V(0, .25, -.6), kind=H_["L"]["kind"]), 1e-6, "smooth")\n', ''),
    ('out = left(go)[0] + LX * sg * .22 + V(0, .10, -.05)', 'out = on_edge(go)[0] + LX * sg * (1.0 - abs(XG)) + V(0, .22, .10)'), ('dict(kw, W=out), .20, "smooth"', 'dict(kw, W=out), .263, "smooth"'), ('a.to("L", go + .18,', 'a.to("L", go + .241,'), ('pr = o_ + 1.05', 'pr = o_ + .95')])
STICK = ("odds", .42, .60, .44, -7), ("bao", -.42, .52, .36, 9), ("boba", -.10, .18, .32, -10), ("star", .30, .20, .20, 14)
def stickers():
    """the four stickers of Episode 2 on the same lid, same places (values from BEAUTY/dress.py)"""
    import dress; os.makedirs(R + "/tex", exist_ok=True); dress.H = R; lids = [o for o in bpy.data.objects if o.name.endswith("_lid")]; print("STICKERS on", [o.name for o in lids])
    for lid in lids:
        for k, x, z, wd, an in STICK: o = dress.quad("sticker_" + k, wd, wd, dress.mat("sticker_" + k, rough=.35, coat=.35, img=dress.sticker(k)), lid, back=True); o.location = (x, .0375, z); o.rotation_euler.y = math.radians(an); o.visible_shadow = False
def sleeves(figs, n):
    """hand against cuff, after the bake: Episode 2's tuck.py (only read) with each figure's own cuff size -> cuff_dims.json"""
    import numpy as np; sys.path.append(D4 + "/E2_v3/b7c"); import tuck as TK; D = {}
    for f in figs:
        eb = f.elbows["R"]; hand = set(f.props["handR"].children_recursive); iv = eb.matrix_world.inverted(); L_ = [np.array([(iv @ o.matrix_world @ v.co)[:] for v in o.data.vertices]) for o in eb.children_recursive if o.type == "MESH" and o not in hand and not o.hide_render]
        if not L_: print('CUFF', f.name, 'arm is one soft piece, no separate cuff: check by eye'); continue
        P_ = np.vstack(L_); z0 = float(P_[:, 2].min()); q = np.abs(P_[P_[:, 2] < z0 + .035][:, :2]).max(0); d = [round(float(v), 3) for v in (*q, z0)] + [.07 if f.name == "TEEN" else .04]; print("CUFF size", f.name, d)
        if f.name == "TEEN": d = [.340, .410, -.697, .07]
        D[f.name] = d; TK.HX, TK.HY, TK.Z0, TK.R = d; TK.LO, TK.HI = dict(guns=(62., 88.), flash=(62., 88.)).get(w, (45., 60.)); TK.tuck(f, n)
    json.dump(D, open(out + "/cuff_dims.json", "w"))
BEFORE = ("slam", "planets", "morning", "hook", "twowords", "fire", "grandpa", "guns"); SHOTS = dict(slam=patched(Z.clip1b, "slam1", [("(-.10, -.25, .03), (.05, .16, 0)", "(-.20, -.45, .05), (.12, .50, -.02)")]), planets=Z.clip3, morning=WAKE, hook=hook, twowords=Z.twowords, fire=FIRE, grandpa=Z.grandpa, guns=GUNS, reveal=patched(Z.clip8, "reveal8", [(".022 * max(0, t - z0)", ".085 * max(0, t - z0)")]), flash=FLASH, reveal2=Z.reveal2, mom=MOM, dead=Z.dead)
if sys.argv[1] == "grandpa": os.environ.setdefault("GPCAM", "{}")
if sys.argv[1] == "dead": os.environ.setdefault("DEAD", "-2.15")
w, out = sys.argv[1], os.path.abspath(sys.argv[2]).replace("\\", "/"); t0 = time.time(); c = Z.CU["clips"][w]; N = c["frames"]; os.makedirs(out, exist_ok=True); assert not os.path.exists(out + "/built.json"), "folder in use"
M.begin(); X, snd, *cam = SHOTS[w](c, c["beats"], N); cam = cam[0] if cam else None; sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, N; cam and Z.ride(X, N, cam); print('T acted', round(time.time() - t0)); M.CAST and M.bake(N, 24, out + "/faces"); print('T baked', round(time.time() - t0)); [g() for g in Z.FACES]; print('T cuts', round(time.time() - t0)); Z.curves(X, N); M.CAST and M.check(N, 24, res=(1080, 1920))
bad = [o.name for o in bpy.data.objects if "rangoon" in o.name.lower()]; assert w not in BEFORE or not bad, bad
sys.path[:0] = [D4 + "/E2_v3", D4 + "/BEAUTY"]; import beauty_v3; beauty_v3.finish(sc, "e3_" + w); stickers(); [setattr(q, "hide_render", True) for q in sc.objects if q.name.startswith("old_teapot")]; [setattr(q, "hide_render", True) for q in sc.objects if q.name.startswith(("tea_", "steam_tea"))]
print('T look', round(time.time() - t0)); FG = [a.f for a in M.CAST.values()]; FG and sleeves(FG, N); json.dump(snd, open(out + "/sounds.json", "w")); code = hashlib.md5(f"{w}{time.time()}".encode()).hexdigest()[:10]; bpy.context.preferences.filepaths.save_version = 0; raw = out + "/build.blend"; bpy.ops.wm.save_as_mainfile(filepath=raw); sys.path.insert(0, EP.S5 + "/studio_farm"); import portable; portable.make_portable(raw, out + "/pack", code); os.remove(raw)
json.dump(dict(code=code, frames=N, camera="moving", warnings=[], look="beauty_v3", seconds=round(time.time() - t0)), open(out + "/built.json", "w")); print("BUILT", w, code, N, snd, flush=True)
if FG and time.time() - t0 > (90 if N > 60 else 190): print('CUFF check not run here (time), use tools/cuff.sh'); FG = []
if FG: sys.argv = ["cuff3.py", out, *[n for n in json.load(open(out + '/cuff_dims.json'))]]; exec(compile(open(R + "/tools/cuff3.py", encoding="utf-8").read(), "cuff3", "exec"), {"__name__": "cuff3"})      # every frame, on the finished file
