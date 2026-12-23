"""shots3.py : the shots of the 40 s version that need changed or new acting; run inside ep3_motion's own names by e3.py. No lips anywhere: Leo is voice-over (Mom's come later, in s9)."""
def twowords(c, b, N):
    """s2a: two words on the page, the cursor waits; slow push"""
    X, S = EP.run("1a", save=False); pages(X["lap"], [(1, 1)], N, .42); c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); D = N / FPS
    return X, {}, lambda t: (c0.lerp(a0 + V(0, 0, .06), .05 + .15 * (t / D)), a0 + V(0, 0, .04 * t / D))
def _fire(X, N, b):
    F = [(o, o.scale.copy(), o.rotation_euler.copy(), i) for i, o in enumerate(o for o in X["fire"].children_recursive if o.type == "MESH")]; Li = [o for o in X["fire"].children_recursive if o.type == "LIGHT"]
    for f in range(1, N + 1):
        t = (f - 1) / FPS; on = .35 + .65 * sm((t - b["fire"]) / .5)
        for o, sc_, r, i in F: k = i // 2; o.scale = (sc_.x * (1 + .10 * math.sin(11 * t + k)), sc_.y, sc_.z * on * (1 + .20 * math.sin(9.3 * t + 2.1 * k) + .12 * math.sin(17.1 * t + 3.7 * k))); o.rotation_euler = (r.x + .10 * math.sin(7.1 * t + k), r.y + .13 * math.sin(8.3 * t + 1.9 * k), r.z); o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for i, l in enumerate(Li): l.data.energy = 40 * on * (1 + .16 * math.sin(13 * t + i) + .10 * math.sin(23 * t + 2 * i)); l.data.keyframe_insert("energy", frame=f)
def _type(leo, N, stop=()):
    a = M.actor(leo); B = keys(leo, [(.05, N / FPS)], hz=11, lift=.13)
    for q in "LR": a.hands[q][0] = (-1e9, B[q], 1e-6, "smooth")
    M.idle(leo, 1.1, blinks=False); M.expr(leo, "godmode_red"); T = 99.; a.adds += [("roll", 0, T, lambda u: 2.6 * math.sin(6.283 * 1.15 * u * T)), ("z", 0, T, lambda u: .018 * abs(math.sin(6.283 * 1.15 * u * T))), ("yaw", 0, T, lambda u: 5 * math.sin(6.283 * .42 * u * T))]; return a
def grandpa(c, b, N):
    """s5b: over the blue fire to the next booth: Grandpa looks up from his table, stares at Leo, leans in, squints, understands nothing"""
    X, S = EP.run("5", save=False); leo, gp = X["leo"], X["gp"]; forget(leo); _type(leo, N); forget(gp); _fire(X, N, b); M.CAST.pop(id(gp), None); ag = M.actor(gp); M.idle(gp, .8, blinks=False); M.expr(gp, "worried"); hg = state(gp)[2]; at = (hg[2], hg[0] / .8)
    M.look(gp, (at[0] + 12, at[1] - 10), -1, .1, .9); M.look(gp, at, .30, .30, 1.); M.blink(gp, .32, 1.25, 1.55); M.move(gp, "lean", .75, 8, .7); M.move(gp, "roll", 1.7, -8, .45); M.move(gp, "pitch", 1.7, 3, .45); M.move(gp, "roll", b["bleep"], 5, .22, "hit"); M.move(gp, "lean", b["bleep"], 3, .30); M.move(gp, "pitch", b["bleep"], -4, .24); M.blink(gp, b["bleep"] + .1)
    def after(): print("HEAD gp", [int(v) for v in EP.pbox([gp.head])], "leo", [int(v) for v in EP.pbox([leo.head])]); ELB(gp, N)
    FACES.append(after); return X, dict(bleep=[b["bleep"]]), slow(X, N, (-.22, -.18, .04), (.30, .24, -.03))
def reveal2(c, b, N):
    """s8c: closer on the text, sinks slowly along the lines"""
    X, S = EP.run("8", save=False); pages(X["lap"], [(1, 0)], N, .46); c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); D = N / FPS; G = json.loads(os.environ.get("R2", "{}")); k, z0, z1 = G.get("k", .16), G.get("z0", .02), G.get("z1", -.10)
    def fn(t): u = t / D; z = z0 + (z1 - z0) * u; return c0.lerp(a0, k + .12 * u) + V(0, 0, z), a0 + V(0, 0, z)
    return X, {}, fn
def dead(c, b, N):
    """s10: the framing of the first shot, now quiet: half-closed dead eyes, one slow blink, slow push"""
    X, S = EP.run("hook", save=False); leo = X["leo"]; forget(leo); a = M.actor(leo); M.idle(leo, .35, blinks=False); M.expr(leo, "deadpan"); M.look(leo, "camera", -1, .1, 1.); M.blink(leo, .45); M.move(leo, "pitch", .2, 4, .9); M.move(leo, "lean", .2, 3, .9)
    if "mom" in X: mom = X["mom"]; forget(mom); M.actor(mom); M.idle(mom, .5, blinks=False); M.expr(mom, "deadpan")
    c0, a0 = X["cam"].location.copy(), X["tgt"].location.copy(); return X, dict(shutdown=[.15]), lambda t: (c0.lerp(a0, .05 * t), a0)
def ELB(f, N):
    """largest step of elbows and shoulders between two frames, in world units"""
    sc = bpy.context.scene; P_ = None; out = []
    for i in range(1, N + 1):
        sc.frame_set(i); q = [f.elbows[k].matrix_world.translation.copy() for k in "LR"] + [f.arms[k].matrix_world.translation.copy() for k in "LR"] + [f.head.matrix_world.translation.copy()]
        if P_: out.append((i, *[round((a - b).length, 3) for a, b in zip(q, P_)]))
        P_ = q
    print("ELBOW steps (frame, elbow L, R, shoulder L, R, head), five largest:", sorted(out, key=lambda x: -max(x[1:3]))[:5]); print("ELBOW all", [o for o in out if max(o[1:3]) > .02])
