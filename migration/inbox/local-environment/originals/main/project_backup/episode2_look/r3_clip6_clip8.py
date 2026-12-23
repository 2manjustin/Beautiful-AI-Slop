def clip6(s, sh, N):
    """Grandma sets the bao down and slides it over without a word (plate sound at 3.0 s); Mei shows her test at "my eight-year-old sister" (5.9 s); Leo melts a little"""
    K, A, M = s.K, s.A, s.M; z = s.z; TB = s.TB["hero"]["obj"]; leo = s.fig("TEEN", "booth4_leo", 0, (.1, 0)); nb = K.get("notebook", ink=.7, loc=(.12, .25, z + .003), rot=176); nb.scale = (.8,) * 3; s.nolegs(leo); A.pose(leo, "arms_on_table", table=TB); gm = s.fig("GRANDMA", "booth4_side", 14, (-.12, 0)); pl = K.get("plate", loc=(1.3, -.75, z + .003), rot=-90); pl.scale = (.8,) * 3; A.pose(gm, "slide", prop=pl, table=TB); c = (.1, -10.6, 4.3)
    me = s.fig("GIRL", "booth4_left", -42, (.42, -.35)); test = K.get("spelling_test"); P = M.study(me, lambda: A.pose(me, "hold_up", prop=test, to=c), [test]); A.look_at(leo, pl); A.upd(); H = [s.hd(f) for f in (leo, gm, me)]; s.shot(c, (.43, 1.4, 3.62), 36, H, fst=1.1)
    m = pl.matrix_world.copy(); pl.parent = None; pl.matrix_world = m; A.upd(); home = pl.location.copy(); M.idle(gm, 1.); g = M.actor(gm); side = min("LR", key=lambda q: (M.wm(gm.props["hand" + q]).translation - home).length); far = "L" if side == "R" else "R"; free = dict(g.hands[far][0][1]); M.grip_both(gm, pl); g.hands[far][0] = (-1e9, free, 1e-6, "smooth")
    # her arm is open from the first frame: the plate starts out in front of her, comes down once and slides on towards Leo
    pl.location = home + V(-.10, -.35, .28); M.glide(pl, 1.55, (.07, .02, -.28), 1.20); M.glide(pl, 3.0, (.03, .33, 0), .85); M.expr(gm, "smile"); M.look(gm, pl); M.look(gm, leo, 4.3, .5, .38); M.move(gm, "lean", 4.2, float(os.environ.get("LEAN", "8.5")), .7); M.move(gm, "lean", 8.9, 0, .7); M.move(gm, "dy", 4.15, -.17, .8); M.glide(pl, 4.15, (-.17, -.13, 0), .8); M.react(gm, "nod", 5.0, .8); M.look(gm, pl, 9.0, .6)
    M.idle(leo, .8); M.expr(leo, "exhausted"); M.look(leo, nb, amount=.6); M.look(leo, pl, 3.05, .5); M.look(leo, gm, 4.45, .5, .8); M.expr(leo, "smirk", 4.5, .5); M.look(leo, me, 6.3, .45, .8); M.look(leo, pl, 8.6, .6); M.expr(leo, "smile", 8.7, .4)
    low = M.level(P, test, (.40, -.80, 0), me); side, rel = P["rel"][test.name]; R = Quaternion((1, 0, 0), math.radians(-62)); q = R @ low[side]["Q"]; TW = V(.22, -.56, -.62) - q @ rel.translation; low[side] = dict(low[side], Q=q, TW=TW, pole=M.best_pole(me, side, TW, q))      # the test lies in her lap until she shows it
    M.pose_to(me, {"L": P["L"]}, -1, sides="L") if side == "R" else None; M.idle(me, 1.2); M.pose_to(me, low, -1, .5, "R"); M.take(me, test, -1, dict(low, rel=P["rel"])); M.pose_to(me, {"R": P["R"]}, 5.62, .75, "R", "settle", Vector((.34, -.16, 0)));
    for o in [test, *test.children_recursive]:      # under the table until the raise begins: no loose corner beside her sleeve
        for f_, h_ in ((1, True), (139, False)): o.hide_render = h_; o.keyframe_insert("hide_render", frame=f_)
    M.wind_up(me, 5.37, .8); M.expr(me, "smile"); M.expr(me, "grin", 5.6, .25); M.look(me, pl, amount=.5); M.look(me, leo, 4.9, .5, .8); M.look(me, "camera", 6.6, .5, .8)
    def after():
        o = s.steam("steam_bao", tuple(pl.location + V(-.10, .10, .20)), N, sh["fps"], w=.52, h=.74, a=.16)
        nt = o.data.materials[0].node_tree; ND, L = nt.nodes, nt.links; mx = next(q for q in ND if q.type == "MIX_SHADER"); em = next(q for q in ND if q.type == "EMISSION"); tr = next(q for q in ND if q.type == "BSDF_TRANSPARENT"); f_ = mx.inputs[0].links[0].from_socket; out_ = mx.outputs[0].links[0].to_socket; tr.inputs[0].default_value = (1, 1, 1, 1)      # steam only ADDS warm light and hides nothing: it cannot turn grey like smoke
        k_ = ND.new("ShaderNodeMath"); k_.operation = "MULTIPLY"; k_.inputs[1].default_value = float(os.environ.get("STEAM", "3.5")); L.new(f_, k_.inputs[0]); em.inputs[0].default_value = (1., .80, .58, 1.); L.new(k_.outputs[0], em.inputs[1]); ad = ND.new("ShaderNodeAddShader"); L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out_)
        o.parent = pl; o.matrix_parent_inverse = pl.matrix_world.inverted()
    return dict(plate=[3.0]), [leo, gm, me], after


def clip8(s, sh, N):
    """Grandpa steps up, slaps the sign on at 2.00 s, turns, and drinks at 4.00 s with his eyes shut"""
    K, A, M = s.K, s.A, s.M; gp = s.fig("GRANDPA", "booth4_wall"); sign = K.get("note"); W = [None]
    def pin(): A.pose(gp, "pin_up", prop=sign, at=s.SP["sign"]); A.upd(); W[0] = sign.matrix_world.copy()
    M.study(gp, pin, [sign]); A.place(gp, dict(pos=(2.30, 1.75, 0), rot=-38)); reseat(M, gp); cup = K.get("cup", s=1.16); h = [None]
    def still(): A.pose(gp, "drink", prop=cup, side="R", tip=14); h[0] = s.hd(gp)
    A.upd(); PC = M.study(gp, still, [cup]); s.shot((-.2, -6.7, 4.1), (1.2, 2.9, 4.1), 36.5, h, key=460); E_ = lambda k, d: float(os.environ.get(k, d)); start = (E_("AX", 4.05), E_("AY", 1.85)); face_ = E_("FACE", -60); wall, stand, home = W[0], (E_("SX", 2.80), E_("SY", 1.50)), (2.30, 1.75)
    A.place(gp, dict(pos=(*stand, 0), rot=face_)); reseat(M, gp); an = math.radians(E_("AN", 45)); corner = wall @ V(E_("CO", .47), 0, .08); fw = V(-math.cos(an), 0, math.sin(an))      # he half turns to the wall: the whole arm is seen from shoulder to hand, beside his face
    def grip(): sign.matrix_world = wall; A.hold(gp, sign, "L", None)
    PS = M.study(gp, grip, [sign], t=2.); q_, rel_ = PS["rel"][sign.name]; H0 = wall @ rel_.inverted(); Q1 = (H0.to_quaternion() @ V(0, 0, -1)).rotation_difference(fw) @ H0.to_quaternion(); print("SOUNDS grip", H0.translation, H0.to_quaternion() @ V(0, 0, -1), H0.to_quaternion() @ V(0, -1, 0), "->", Q1 @ V(0, -1, 0), PS["L"]["kind"])
    H1 = Matrix.LocRotScale(V(corner.x, H0.translation.y, corner.z) - fw * .28, Q1, None); PS["rel"][sign.name] = (q_, H1.inverted() @ wall); TI = M.wm(gp.torso).inverted(); up_ = V(E_("PX", .6), E_("PY", -.5), -1); PS["L"] = dict(PS["L"], TW=TI @ H1.translation, Q=M.rot(TI).to_quaternion() @ Q1, pole=up_)
    A.place(gp, dict(pos=(*start, 0), rot=-90)); reseat(M, gp); M.idle(gp, .7, blinks=False); M.blink(gp, 1.02, 3.42); M.expr(gp, "deadpan"); g = Vector(wall.translation); g.z += .3; M.look(gp, g); M.walk(gp, stand, -.45, 1.15, face=face_, style="stroll", swing=False)
    low = M.level(PC, cup, (.42, -1.18, .30), gp); hold = dict(PS["L"], TW=PS["L"]["TW"] + V(E_("CX", .55), E_("CY", -.40), E_("CZ", -.60)), Q=Quaternion((0, 0, 1), math.radians(E_("CR", 32))) @ PS["L"]["Q"]); M.pose_to(gp, {"L": hold}, -1, sides="L"); M.pose_to(gp, low, -1, sides="R"); M.take(gp, sign, -1, {**PS, "L": hold}); M.take(gp, cup, -1, PC)
    M.stick(gp, sign, wall, 2.0, "L"); M.freeze(gp, 2.0, 2.45); M.lunge(gp, 1.84, 4., .18, back=2.5); ac = M.actor(gp); L_ = ac.hands["L"]; [k[1].update(pole=up_) for k in L_]; del L_[-2:]; p0 = L_[-1][1]; W0, Q0 = p0["W"].copy(), p0["Q"]; PH = Vector(M.HANG["pole"]); PH.x *= M.SX["L"]
    def down(t):      # the arm comes down calmly beside him and the hand follows the forearm: the cuff stays closed
        u = M.smooth(min(1., max(0., (t - 2.32) / 1.25))); W1, _, _ = ac.where("L", M.HANG, t); W = W0.lerp(W1, u) + Vector((-.30, -.35, 0)) * math.sin(math.pi * u) ** 1.5; E = M.solve(gp, "L", W, up_.lerp(PH, u))[3]; F = Q0 @ Vector((0, 0, -1)); d = (W - E).normalized(); v = M.smooth(min(1., max(0., (t - 2.32) / .35)))
        return W, Quaternion().slerp(F.rotation_difference(d), v) @ Q0
    ac.hold["L"][-1] = (2.30, None); ac.to("L", 2.30, dict(fn=down, pole=PH, kind=p0["kind"]), .9, "smooth", (0, 0, 0))
    
    def step(t):      # two small side steps to his place, chest to us all the time (a walk would turn him away again); the feet are behind the table
        u = M.smooth(min(1., max(0., (t - 2.50) / .95))); k = math.sin(2 * math.pi * u); q = V(*stand, 0).lerp(V(*home, 0), u); return q, math.radians(face_ + (-38 - face_) * u), {"L": 5. * k, "R": -5. * k}, .035 * abs(k), 1.6 * k
    ac.walks.append((2.50, 3.45, step)); M.look(gp, "camera", 2.55, .70, .5); M.sip(gp, 3.1, 4.0, 5.6, PC, "R", low["R"], tilt=6.); M.freeze(gp, 5.1, 9.); M.expr(gp, "sipping_shut", 3.75, .25)
    
    def gap():      # the sign may never sink into the wall while he carries it
        sc = bpy.context.scene; G = []
        for f in range(1, 49): sc.frame_set(f); G.append((round(wall.translation.y - max((q.matrix_world @ Vector(c)).y for q in [sign, *sign.children_recursive] if q.type == "MESH" for c in q.bound_box), 3), f))
        print("SOUNDS sign to wall plane, smallest gap", min(G), "at the slap", G[-1])
    return dict(thwap=[2.0], slurp=[4.0]), [gp], gap
