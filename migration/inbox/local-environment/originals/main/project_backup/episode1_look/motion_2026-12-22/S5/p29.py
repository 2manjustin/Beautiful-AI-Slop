s=open('studio_build.py',encoding='utf-8').read()
s=s.replace('    if mk is not None: old = dict(mk.BROW)\n','    if mk is not None: [mk.BROW.__setitem__(m, m) for m in getattr(CF, "MOODS", {})]\n').replace('; mk.BROW[m] = m\n','\n'); open('studio_build.py','w',encoding='utf-8').write(s)
s=open('ep1_clips.py',encoding='utf-8').read()
i=s.index('def clip5(')
new='''def voice(sh, no):
    """the recording of a line and its start in this clip"""
    l = next((q for q in sh["lines"] if q.get("no") == no), None); return (l.get("wav"), l["t0"]) if l else (None, .25)


def clip4a(s, sh, N):
    """Leo pours without spilling, eyes on the cup, one worried look away; Grandpa enjoys it"""
    import teafx as X; K, A, M = s.K, s.A, s.M; s.nolaid("table3"); T = s.TB["table3"]; gp = s.fig("GRANDPA", "table3_grandpa", 12); leo = s.fig("TEEN", "table3_side"); c = K.get("cup", fill=None, loc=(T["pos"][0] + .25, T["pos"][1] + .55, T["z"] + .003)); pot = K.get("teapot"); A.pose(leo, "pour", prop=pot, cup=c, table=T["obj"])
    A.pose(gp, "arms_on_table", table=T["obj"], hands="L", wide=1.0); A.look_at(gp, c); A.upd(); s.shot((-2.75, -9.5, 4.1), (-6.45, -2.7, 3.72), 33.8, [s.hd(leo), s.hd(gp)], key=250, fill=760, off=("lan12",))
    m = pot.matrix_world.copy(); pot.parent = None; pot.matrix_world = m; [bpy.data.objects.remove(o, do_unlink=True) for o in [o for o in bpy.data.objects if o.name.startswith(f"{pot.name}_stream")]]; A.upd()
    M.idle(leo, .7, blinks=False); M.blink(leo, .55, 1.95); M.idle(gp, 1., blinks=False); M.blink(gp, 1.2, 2.9); M.expr(leo, "worried"); M.expr(gp, "smile"); M.look(leo, c); M.look(gp, c); M.look(leo, V(-4.6, -8.2, 3.6), 1.15, .35, .55); M.look(leo, c, 1.95, .35); M.look(gp, leo, 2.1, .5, .7); M.react(gp, "nod", 2.55, .7)
    side = min("LR", key=lambda q: (M.wm(leo.props["hand" + q]).translation - m.translation).length); far = "L" if side == "R" else "R"; free = dict(M.actor(leo).hands[far][0][1]); M.grip_both(leo, pot); M.actor(leo).hands[far][0] = (-1e9, free, 1e-6, "smooth"); M.sway(pot, .8)
    def after():
        q = c.matrix_world @ V(0, 0, .46); sp = V(*pot["spout"]); tips = []; sc = bpy.context.scene
        for f in range(1, N + 1): sc.frame_set(f); bpy.context.view_layer.update(); tips.append(pot.matrix_world @ sp)
        X.stream("tea", tips, tuple(q), 1, sh["fps"], r=.045); X.steam("steam_cup", (q.x, q.y + .05, q.z + .1), 1, N, sh["fps"], w=.5, h=.8, a=.16)
    return {}, [leo, gp], after


def clip4b(s, sh, N):
    """the heavy bag goes over the counter: Leo pushes it across, the customer's waiting hands take the weight"""
    K, A, M = s.K, s.A, s.M; import cast_kit as CA; leo = s.fig("TEEN", "counter_staff"); cu = CA.make("customer4"); s.figs["customer4"] = cu; A.place(cu, dict(s.MK["counter_customer"])); b = K.get("takeout_bag", s=1.15); A.pose(leo, "hand_over", prop=b, other=cu, move=False, at=2.45); A.upd(); s.shot((-6.0, -5.7, 4.4), (-10.45, 1.4, 3.4), 37, [s.hd(leo)], fst=1.1, off=("lan12", "lan11"))
    m = b.matrix_world.copy(); b.parent = None; b.matrix_world = m; A.upd(); M.idle(leo, 1., blinks=False); M.idle(cu, 1.); M.blink(leo, .9); M.expr(leo, "worried"); M.look(leo, V(-8.0, .2, 3.7)); M.look(cu, b, amount=.7); M.grip_both(leo, b); home = b.location.copy(); d = cu.root.location - leo.root.location; d.z = 0; d.normalize()
    a = M.actor(cu); keep = {q: dict(a.hands[q][0][1]) for q in "LR"}; M.grip_both(cu, b); on = {q: dict(a.hands[q][0][1]) for q in "LR"}
    for q in "LR": w = dict(keep[q]); w["W"] = w["W"] + V(0, 0, -.16) + d * .10; a.hands[q][0] = (-1e9, dict(w, arc=None), 1e-6, "smooth"); a.to(q, .35, on[q], .55, "smooth", (0, 0, 0))
    b.location = home - d * .42 + V(0, 0, -.05); M.glide(b, .10, tuple(d * .42 + V(0, 0, .10)), .55); M.glide(b, .68, (0, 0, -.05), .20); M.glide(b, 1.55, tuple(d * .10), .60); M.lunge(leo, .10, 5, .5, back=1.5); M.react(cu, "nod", 1.15, .8); return dict(bag=[.85]), [leo, cu], None


def clip4c(s, sh, N):
    """bag in his arms, Leo catches sight of the untouched homework in the foreground"""
    K, A, M = s.K, s.A, s.M; z = s.z; leo = s.fig("TEEN", "booth4_leo"); nb = K.get("notebook", ink=.3, loc=(.25, .0, z + .003), rot=112); nb.scale = (.95,) * 3; s.dim(nb, .74); s.dim(s.TB["hero"]["obj"], .78); pc = K.get("pen", kind="pencil", loc=(.75, -.62, z + .06)); pc.scale *= 1.35; pc.rotation_euler = (math.radians(90), 0, math.radians(70)); K.get("cup", loc=(-.75, .75, z + .003), s=.8); A.place(leo, dict(pos=(-5.0, -.55, 0), rot=78)); bag = K.get("takeout_bag"); A.upd(); h = [None]
    def pose(): A.pose(leo, "holds", prop=bag, hand="both", at="chest"); A.look_at(leo, nb); h[0] = s.hd(leo)
    P = M.study(leo, pose, [bag]); s.shot((3.3, .35, 3.75), (-1.6, -.25, 2.75), 40, h, focus=nb.location + V(.2, 0, .05), fst=.8); M.pose_to(leo, P, -1); M.take(leo, bag, -1, P); M.idle(leo, 1., blinks=False); M.blink(leo, .52, 2.2, 4.1); M.expr(leo, "worried"); M.look(leo, V(-2.0, -5.5, 3.6), amount=.6); M.look(leo, nb, .50, .40, .9); M.react(leo, "sigh", 2.4); M.expr(leo, "sad", 2.6, .4)
    return {}, [leo], lambda: s.steam("steam_cup", (-.75, .77, z + .34), N, sh["fps"])


def clip5(s, sh, N):
    """on the phone, manic, while the printer never stops; lips shut for the voice-over"""
    K, A, M = s.K, s.A, s.M; import props_desk as D; leo = s.fig("TEEN", "counter_phone", -16); p = s.SP["printer"]; pr = K.get("receipt_printer", loc=p, rot=90, length=20, drop=p[2], edge=.50, first=16); K.get("receipt_curl", loc=(-10.70, .03, p[2] + .002), rot=90, length=.55, w=.34, r=.10, first=12); ph = K.get("handset", s=1.18); paper = V(p[0] + 3.5, p[1] - .6, p[2] + .5); h = [None]
    def pose(): A.pose(leo, "phone_call", prop=ph, side="R", front=.7, out=22, only=None); A.look_at(leo, paper, amount=.5, body_=0); h[0] = s.hd(leo)
    P = M.study(leo, pose, [ph]); s.dim(leo.arms["R"], .84, only="skin"); q = s.SP["counter_phone"]; dp = K.get("desk_phone", lifted=True, loc=q, rot=-90); A.upd(); s.shot((-5.1, -1.9, 3.5), (-11.4, .12, 3.25), 42, h, off=("lan11", "name")); w, t0 = voice(sh, "5a_leo"); t2 = voice(sh, "5b_leo")[1]
    M.pose_to(leo, P, -1); M.take(leo, ph, -1, P); M.idle(leo, 1.1, blinks=False); M.blink(leo, 3.72, 6.3); M.expr(leo, "manic"); M.look(leo, paper, amount=.5); end = M.talk(leo, w, t0, text="Yes, fifteen minutes! No broccoli! Extra duck sauce!"); M.look(leo, "camera", 1.2, .35, .5); M.look(leo, paper, end + .1, .45, .5); M.expr(leo, "manic_closed", min(end + .02, t2 - .2), .15); M.look(leo, "camera", t2 + 1.2, .5, .5); M.look(leo, paper, 6.4, .5, .5)
    M.gesture(leo, "beat", .35, 1.7, "L"); M.gesture(leo, "beat", 1.8, end + .2, "L"); B = [0., 1.45, 2.9, 4.35, 5.6]; hold = lambda fr: D.receipt_key(pr, fr)
    for i, b in enumerate(B): M.animate("receipt", lambda v: D.receipt_set(pr, v), hold, b, 10. + 2.5 * i, 1.0, start=8.)
    return dict(printer=B, leo=[t0, end]), [leo], lambda: cord_follow(K, lambda: dp.matrix_world @ Vector(dp["cord"]), lambda: ph.matrix_world @ Vector(ph["cord"]), N)


def clip6(s, sh, N):
    """Grandma sets the bao down and slides it over without a word (plate sound at 3.0 s); Mei shows her test at "my eight-year-old sister" (5.9 s); Leo melts a little"""
    K, A, M = s.K, s.A, s.M; z = s.z; TB = s.TB["hero"]["obj"]; leo = s.fig("TEEN", "booth4_leo", 0, (.1, 0)); nb = K.get("notebook", ink=.7, loc=(.12, .25, z + .003), rot=176); nb.scale = (.8,) * 3; s.nolegs(leo); A.pose(leo, "arms_on_table", table=TB); gm = s.fig("GRANDMA", "booth4_side", 14, (-.12, 0)); pl = K.get("plate", loc=(1.3, -.75, z + .003), rot=-90); pl.scale = (.8,) * 3; A.pose(gm, "slide", prop=pl, table=TB); c = (.1, -10.6, 4.3)
    me = s.fig("GIRL", "booth4_left", -42, (.42, -.35)); test = K.get("spelling_test"); P = M.study(me, lambda: A.pose(me, "hold_up", prop=test, to=c), [test]); A.look_at(leo, pl); A.upd(); H = [s.hd(f) for f in (leo, gm, me)]; s.shot(c, (.43, 1.4, 3.62), 36, H, fst=1.1)
    m = pl.matrix_world.copy(); pl.parent = None; pl.matrix_world = m; A.upd(); home = pl.location.copy(); M.idle(gm, 1.); g = M.actor(gm); side = min("LR", key=lambda q: (M.wm(gm.props["hand" + q]).translation - home).length); far = "L" if side == "R" else "R"; free = dict(g.hands[far][0][1]); M.grip_both(gm, pl); g.hands[far][0] = (-1e9, free, 1e-6, "smooth")
    pl.location = home + V(.42, .06, .42); M.glide(pl, 1.95, (-.10, -.02, -.42), .80); M.glide(pl, 3.0, (-.32, -.04, 0), .85); M.expr(gm, "smile"); M.look(gm, pl); M.look(gm, leo, 4.3, .5, .7); M.react(gm, "nod", 5.0, .8); M.look(gm, pl, 9.0, .6)
    M.idle(leo, .8); M.expr(leo, "exhausted"); M.look(leo, nb, amount=.6); M.look(leo, pl, 3.05, .5); M.look(leo, gm, 4.45, .5, .8); M.expr(leo, "smirk", 4.5, .5); M.look(leo, me, 6.3, .45, .8); M.look(leo, pl, 8.6, .6); M.expr(leo, "smile", 8.7, .4)
    low = M.level(P, test, (.30, -1.0, .05), me); M.idle(me, 1.2); M.pose_to(me, low, -1, .5, "R"); M.take(me, test, -1, dict(low, rel=P["rel"])); M.pose_to(me, {"R": P["R"]}, 5.85, .55, "R", "settle"); M.wind_up(me, 5.6, .8); M.expr(me, "smile"); M.expr(me, "grin", 5.8, .25); M.look(me, pl); M.look(me, leo, 4.9, .5, .8); M.look(me, "camera", 6.6, .5, .8)
    def after():
        o = s.steam("steam_bao", tuple(pl.location + V(-.08, .13, .22)), N, sh["fps"], w=.95, h=1.25, a=.45); o.parent = pl; o.matrix_parent_inverse = pl.matrix_world.inverted()
    return dict(plate=[3.0]), [leo, gm, me], after


def clip8(s, sh, N):
    """Grandpa steps up, slaps the sign on at 2.00 s, turns, and drinks at 4.00 s with his eyes shut"""
    K, A, M = s.K, s.A, s.M; gp = s.fig("GRANDPA", "booth4_wall"); sign = K.get("note"); W = [None]
    def pin(): A.pose(gp, "pin_up", prop=sign, at=s.SP["sign"]); A.upd(); W[0] = sign.matrix_world.copy()
    M.study(gp, pin, [sign]); M.begin(); A.place(gp, dict(pos=(2.30, 1.75, 0), rot=-38)); cup = K.get("cup", s=1.16); h = [None]
    def still(): A.pose(gp, "drink", prop=cup, side="R", tip=14); h[0] = s.hd(gp)
    A.upd(); PC = M.study(gp, still, [cup]); s.shot((-.2, -6.7, 4.1), (1.2, 2.9, 4.1), 36.5, h, key=460); M.begin(); start = (3.95, 1.35); A.place(gp, dict(pos=(*start, 0), rot=-90)); A.upd()
    wall, stand = W[0], (2.30, 1.75); M.idle(gp, .7, blinks=False); M.blink(gp, 1.02, 3.42); M.expr(gp, "deadpan"); g = Vector(wall.translation); g.z += .3; M.look(gp, g); M.walk(gp, stand, -.45, 1.0, face=-97, style="stroll", swing=False)
    def grip(): sign.matrix_world = wall; A.hold(gp, sign, "L", None)
    PS = M.study(gp, grip, [sign], t=2.); low = M.level(PC, cup, (.42, -1.18, .30), gp)
    hold = dict(PS["L"], TW=PS["L"]["TW"] + V(.10, .50, -.75)); M.pose_to(gp, {"L": hold}, -1, sides="L"); M.pose_to(gp, low, -1, sides="R"); M.take(gp, sign, -1, {**PS, "L": hold}); M.take(gp, cup, -1, PC)
    M.stick(gp, sign, wall, 2.0, "L"); M.freeze(gp, 2.0, 2.45); M.lunge(gp, 1.84, 4., .18, back=2.5); M.turn_to(gp, -38, 2.45, 1.0); M.look(gp, "camera", 2.55, .70, .5); M.sip(gp, 3.1, 4.0, 5.6, PC, "R", low["R"], tilt=6.); M.freeze(gp, 5.1, 9.); M.expr(gp, "sipping_shut", 3.75, .3)
    return dict(thwap=[2.0], slurp=[4.0]), [gp], None


SET = {"4a": ("rush", "table3_grandpa"), "4b": ("rush", "counter_staff"), "4c": ("rush", "booth4_leo"), "5": ("rush", "counter_phone"), "6": ("closed", "booth4_leo"), "8": ("closed", "booth4_leo")}; ACT = {"4a": clip4a, "4b": clip4b, "4c": clip4c, "5": clip5, "6": clip6, "8": clip8}
'''
s=s[:i]+new+s[s.index('\n\ndef build('):]
s=s.replace("    def shot(s, c, at,","    def steam(s, name, at, N, fps, w=.5, h=.8, a=.16):\n        import teafx as X; r = X.steam(name, at, 1, N, fps, w=w, h=h, a=a); return r if getattr(r, 'matrix_world', None) is not None else bpy.data.objects[name]\n    def shot(s, c, at,",1)
open('ep1_clips.py','w',encoding='utf-8').write(s)
