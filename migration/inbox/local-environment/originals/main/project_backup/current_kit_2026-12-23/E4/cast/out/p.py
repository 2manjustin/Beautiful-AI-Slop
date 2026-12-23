s=open("cast_ep4.py",encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('skin="#DEAE93"','skin="#D4A68C"')
r('             scroll=dict(','             stunned=dict(base="shock", eye="wide", browup=3., mouth=(.85, -.75, 0)), scroll=dict(')
r('"for_yale": ("for_yale", 0)}','"for_yale": ("for_yale", 0), "snap": ("for_yale", 0), "disbelief": ("disbelief", 0)}')
r('CF.MOODS.setdefault("for_yale",','CF.MOODS.setdefault("disbelief", dict(base="worried", eye="wide", browup=2.5, mouth=(.75, .25, -.3))); CF.MOODS.setdefault("for_yale",')
r('if ex == "for_yale" and mo','if ex in ("for_yale", "snap") and mo')
# folding sides
r("    def leg(k, a, b, w):\n        a, b = Vector(a), Vector(b); d = b - a; o = FS.block(f\"{n}_{k}\", (w, w, d.length), (a + b) / 2, W_, r, .03)","    def leg(k, a, b, w, p=None):\n        a, b = Vector(a), Vector(b); d = b - a; o = FS.block(f\"{n}_{k}\", (w, w, d.length), (a + b) / 2 - (p.location if p else Vector()), W_, p or r, .03)")
r("leg(f\"armp{sx}\", (sx * .755, -.32, seat - .08), (sx * .755, -.34, seat + TRAY - .11), .09); leg(f\"arm{sx}\", (sx * .755, -.44, seat + TRAY - .08), (sx * .755, .47, seat + TRAY - .08), .105)",
"h = empty(f\"{n}_fold{sx}\", (sx * .80, 0, seat - .06), r); leg(f\"armp{sx}\", (sx * .80, -.32, seat - .08), (sx * .80, -.34, seat + TRAY - .11), .09, h); leg(f\"arm{sx}\", (sx * .80, -.44, seat + TRAY - .08), (sx * .80, .47, seat + TRAY - .08), .105, h)")
i=s.index("def tray_down("); j=s.index("def sit_baby(")
s=s[:i]+'''def open_chair(ch, on=True):
    """ready for the scoop: tray unhooked and hanging low between the front legs (its bowl is cleared away), both armrests folded down beside the seat. Do it before the shot starts"""
    t = tray_of(ch); z = ch["seat"]; t.location = (0, -.80, z - .55) if on else (0, -.67, z + TRAY); t.rotation_euler = (rad(90 if on else 0), 0, 0)
    for o in ch.children_recursive:
        if o.name.endswith("_bowl"): o.hide_render = on
        elif "_fold" in o.name: o.rotation_euler = (0, rad(166 * (1 if o.location.x > 0 else -1)) if on else 0, 0)
    A.upd()


'''+s[j:]
i=s.index("def scoop("); j=s.index("def door_kick(")
s=s[:i]+'''REACH, GRIP, LIFTED = 0., 1., 2.
def scoop(f, b, ch, t=GRIP, up=1.05, lean=22, check=True):
    """takes the toy out of the open chair; t = REACH 0 (open hands wide and above) .. GRIP 1 (palms on its sides, under its arms) .. LIFTED 2 (straight up, Leo nearly upright). Any t in between is a valid frame, the feet never move.
    Goes on into hold_out(f, b, "in"). Returns depths (0 = free): hands and arms in the chair, toy in the chair, hands in the toy"""
    open_chair(ch); g = ch.matrix_world.to_euler().z; k = f.root.scale.x; kb = b.root.scale.x; n = Vector((math.sin(g), -math.cos(g), 0)); sm = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
    A.zero(f); lifted_shoulders(f); hands_out(f); f.root.rotation_euler = (0, 0, g + math.pi); m = A.M(f); hw = b.K["torso"][1][1] * CK.K * kb / 2 / k
    def toy(u): sit_baby(b, ch); scream(b, 152, 80 * (1 - sm(u * 1.6))); b.root.location.z += up * u; A.upd()
    def wrist(): return b.root.matrix_world @ Vector((0, 0, b.hips_z + b.th * GRAB)) + n * GOUT * m.w * k
    toy(0); w = wrist(); f.torso.rotation_euler.x = rad(lean); lo, hi = .8, 4.
    def far(d): f.root.location = (*(w + n * d).xy, ch.matrix_world.translation.z); A.upd(); q = f.torso.matrix_world.inverted() @ w; return (Vector((hw + .2 * m.w, q.y, q.z)) - Vector((m.px, 0, m.sz))).length
    for _ in range(14): c = (lo + hi) / 2; lo, hi = (lo, c) if far(c) > .97 * m.L else (c, hi)
    far(lo); close, u = sm((t - .45) / .55), sm(t - 1); f.torso.rotation_euler.x = rad(lean + (4 - lean) * u); toy(u); w = wrist(); q = f.torso.matrix_world.inverted() @ (w + Vector((0, 0, .50 * (1 - sm(t / .6))))); z0 = f.torso.matrix_world.to_3x3().inverted()
    fw = z0 @ (-n); upv = z0 @ Vector((0, 0, 1)); body = A.Solid(body_objs(b)); lo, hi = 0., .55
    def go(d, s): A.arm(f, s, (hw + d, q.y, q.z), tuple(fw), (1, 0, 0), POLE, "slab", free=False, bend=70); return body.depth(A.hand_pts(f, s))[0]
    for _ in range(9): mid = (lo + hi) / 2; lo, hi = (mid, hi) if go(mid, "R") > .003 else (lo, mid)
    [go(hi + .34 * (1 - close), s) for s in "RL"]; A.look_at(f, b, body_=0, down=24)
    if not check: return {}
    mine = set(A.meshes(b)); ob = [o for o in A.meshes(ch) if o not in mine and not o.hide_render]; chair = A.Solid(ob); toy_ = A.Solid(A.meshes(b)); P = np.concatenate([np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s, .0), A._co(A.arm_mesh(f, s))[0]]) for s in "RL"]); H_ = np.concatenate([A.hand_pts(f, s) for s in "RL"]); Lg = np.array([p for o in A.meshes(f) if "_kleg" in o.name or "_shoe" in o.name or "_legm" in o.name or "_torso_m" in o.name for p in A._co(o)[0].tolist()])
    return dict(arms_chair=round(chair.depth(P)[0], 4), clear=round(chair.gap(P), 3), body_chair=round(chair.depth(Lg)[0], 4), in_toy=round(toy_.depth(P)[0], 4), toy_gap=round(body.gap(H_), 3), toy_chair=round(chair.depth(np.array(every_pts(b)))[0], 3), elbow=round(max(math.degrees(-f.elbows[s].rotation_euler.x) for s in "RL"), 1))
GRAB, GOUT = .28, .72      # where the palms sit: height on the toy's body, how far the wrist stays in front of its middle (hand widths)


'''+s[j:]
# punt drop
r("(m.px + .22 * m.L, -(m.fr + .60 * m.L), m.sz * 1.02), (.35, -1, .35), (1, 0, .2))","(m.px + .40 * m.L, -(m.fr + .58 * m.L), m.sz * 1.02), (.40, -1, .30), (1, 0, .2))")
r('if phase == "drop": b.root.location = c0 - Vector((0, 0, .75)); A.upd(); A.look_at(f, b, body_=0)','if phase == "drop": b.root.location = c0 - Vector((0, 0, .95)); A.upd(); A.look_at(f, b, body_=0); r["hands_free"] = round(min(A.Solid(A.meshes(b)).gap(np.concatenate([A.hand_pts(f, s), A.fore_pts(f, s)])) for s in "RL"), 3)')
# mom
i=s.index("def lean_out("); j=s.index("def tea_slide(")
s=s[:i]+'''def lean_out(f, edge, side="R", target=None, tilt=32, hide=.10, stretch=.95):
    """somebody leaning out from behind a door post and pointing. The whole body tips as one piece, so shirt and trousers stay closed; hips and legs stay behind the post, only head, shoulder and arm show.
    edge = world point on the post's visible edge at the floor, side = "R": out to the right in the picture when they face the camera, tilt = degrees, hide = how far the hip stays behind the edge, target = whom the finger means (to the side of the body: then the finger is seen in profile)"""
    q = 1 if side == "R" else -1; A.zero(f); yaw = f.root.rotation_euler.z; t = rad(tilt); hipw = f.S["torso"][0][1] * FB.K / 2 * f.root.scale.x; f.root.rotation_euler = (0, q * t, yaw); hz = (f.hips_z + .30) * f.root.scale.x
    x = -(hipw * math.cos(t) + hz * math.sin(t) + hide); f.root.location = Vector(edge) + Matrix.Rotation(yaw, 3, "Z") @ Vector((q * x, .95, hipw * math.sin(t) * .5)); A.upd(); f.head.rotation_euler = (0, rad(-q * tilt * .55), 0); A.upd()
    s = A.POSES["point"](f, A.M(f), side=side, target=target, stretch=stretch, cross=True); A.upd(); return s


def hands_up(f, table=None):
    """"how is that MY problem?!": both C hands thrown up beside the head, palms to the front, body leaning back"""
    f.torso.rotation_euler = (rad(-5), 0, 0); f.head.rotation_euler = (rad(3), rad(4), 0); A.upd(); m = A.M(f); [A.arm(f, s, (m.px + .34 * m.L, -(m.fr + .22 * m.L), m.sz + .30 * m.L), (.32, -.10, 1), (0, 1, .1), (.8, .2, -1), "mitt") for s in "RL"]; A.upd()


def read_up(f, book, table, dist=.80, tip=16, open_=.13, hunch=5):
    """reads with the book standing on the table: AP PHYSICS on the cover faces the viewer, right way up. One palm at each outer edge"""
    f.torso.rotation_euler = (rad(hunch), 0, 0); f.head.rotation_euler = (0, 0, 0); A.upd(); m = A.M(f); z = A.table_z(table); yaw = f.root.matrix_world.to_euler().z; book_shut(book, open_); k = book.scale.x
    R0 = Matrix.Rotation(yaw + math.pi, 3, "Z") @ Matrix.Rotation(rad(90 - tip), 3, "X") @ Matrix.Rotation(rad(-90 * open_), 3, "Y"); book.rotation_mode = "XYZ"; book.rotation_euler = R0.to_euler("XYZ"); p = A.W(f, (0, -(m.fr + dist * m.L), 0)); book.location = (p.x, p.y, 0); A.upd()
    C = np.concatenate([A._co(o)[0] for o in A.meshes(book)]); book.location.z = z + .003 - C[:, 2].min(); A.upd(); C = np.concatenate([A._co(o)[0] for o in A.meshes(book)]); I = np.array(f.torso.matrix_world.inverted()); C = C @ I[:3, :3].T + I[:3, 3]; solid = A.Solid(A.meshes(book)); out = {}
    for s, q in (("R", 1), ("L", -1)):
        lo, hi = 0., 1.2; e = C[C[:, 0] * q > (C[:, 0] * q).max() - .08].mean(0)
        def go(d): A.arm(f, s, (e[0] * q - .3 + d, e[1] + .52 * m.w, e[2] - .02), (-.10, -1, .05), (1, 0, .1), (.7, .2, -.8), "slab", free=False, bend=70); return solid.depth(A.hand_pts(f, s))[0]
        for _ in range(10): c = (lo + hi) / 2; lo, hi = (c, hi) if go(c) > .003 else (lo, c)
        go(hi); out[s] = (round(solid.gap(A.hand_pts(f, s)), 3), round(float(A.hand_pts(f, s)[:, 2].min()) - z, 3))
    A.look_at(f, book, body_=0, down=9); return out


'''+s[j:]
open("cast_ep4.py","w",encoding="utf-8").write(s)

t=open("test2.py",encoding="utf-8").read()
i=t.index('elif kind == "scoop":'); j=t.index('elif kind == "kick":')
t=t[:i]+'''elif kind == "scoop":
    cam, tgt = start((1800, 800)); floor(); C4._path = 1
    for i, u in enumerate((0., 1., 2.)): ch = C4.highchair(((i - 1) * 5.2 + .8, 0, 0), -58, f"H{i}"); b = C4.baby(f"B{i}"); f = fam("TEEN", f"L{i}"); f.show_("serene"); print("hold", u, C4.scoop(f, b, ch, u)); print("check", A.check(f))
    w = [(round(u, 2), C4.scoop(f, b, ch, u)) for u in np.linspace(0, 2, 21)]; [print("path", *q) for q in w]; C4.scoop(f, b, ch, 2.)
    aim(cam, tgt, (0, -40, 5.4), (0, 0, 2.7), 36 * 40 / 16.4)
'''+t[j:]
t=t.replace("import cast_ep4 as C4,","import numpy as np, cast_ep4 as C4,",1)
t=t.replace('C4.lean_out(m, (-5.0, .2, 0), "R", Vc(-1.5, -7, 3.4))','C4.lean_out(m, (-5.0, -.2, 0), "R", Vc(4, -3.2, 2.6))').replace('("flat", "twitch", "twitch_hard", "serene", "for_yale")','("flat", "disbelief", "for_yale", "serene", "twitch")')
t=t.replace('elif kind == "faces2":','''elif kind == "stun":
    cam, tgt = start((1700, 640)); floor()
    for i, n in enumerate(("angry1", "angry2", "angry3", "clapper")): f = C4.make(n); A.place(f, dict(pos=((i - 1.5) * 3.1, 0), rot=0)); f.show("stunned")
    aim(cam, tgt, (0, -40, 4.4), (0, 0, 4.0), 36 * 40 / 13)
elif kind == "faces2":''')
open("test2.py","w",encoding="utf-8").write(t)

t=open("stage2.py",encoding="utf-8").read()
def r2(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:80]); t=t.replace(a,b)
r2('print("hold", C4.scoop(f, b, ch, .0)); c = (V(6.9, -7.6, 4.2), V(8.1, .8, 2.9), 36)','print("hold", C4.scoop(f, b, ch, dict(scoopr=1., scoopa=0., scoopz=2.)[w])); c = (V(4.6, -7.4, 4.5), V(8.0, .8, 2.9), 36)')
r2('if w == "scoopr": ','if w[:5] == "scoop": '); r2('elif w in ("scoopr", "holdr"):','elif w in ("scoopr", "scoopa", "scoopz", "holdr"):'); r2('w in ("clip2", "scoopr", "holdr")','w in ("clip2", "scoopr", "scoopa", "scoopz", "holdr")')
r2('pos=(2.95, 1.35), rot=-42','pos=(3.2, 1.30), rot=-42')
r2('print("check Grandpa in Leo",','L_ = [o for o in A.meshes(f) if "_arm" in o.name or "_bd" in o.name]; print("check gap Leo-Grandpa", round(A.Solid(L_).gap(np.concatenate([A._co(o)[0] for o in A.meshes(g)] + [A.hand_pts(g, s) for s in "RL"] + [A.fore_pts(g, s, 0) for s in "RL"])), 3)); print("check Grandpa in Leo",')
r2('elif w.startswith("sk_"):','''elif w in ("clip3", "clip3s"):
    f0 = fam("TEEN"); A.place(f0, dict(MK["booth4_leo"], rot=-2), table=T); C4.hands_up(f0, T); C4.show(f0, "snap" if w == "clip3" else "disbelief"); leg0(f0); heads["leo"] = hd(f0)
    for n, x, y, r, e in (("angry1", -2.35, .15, 38, "shouting"), ("angry2", 3.35, -.35, -34, "shouting"), ("angry3", 2.65, 2.15, -20, "angry")):
        f = C4.make(n); A.place(f, dict(pos=(x, y), rot=r)); [A.hang(f, A.M(f), s) for s in "RL"]; f.show(e if w == "clip3" else "stunned")
        if w == "clip3" and n != "angry3": print("point", n, A.pose(f, "point", side="R", target=(V(.9, 1.2, 3.0) if n == "angry1" else V(9.3, -1.5, 2.9)), stretch=.8))
        heads[n] = hd(f); print("check", n, A.check(f))
    rg = "booth_four"; shoot(V(.45, -12.2, 4.9), V(.5, 1.2, 3.25), 31, heads["leo"], 6)
elif w == "clip1c":
    f = fam("TEEN"); A.place(f, dict(MK["booth4_leo"], rot=-4), table=T); bk = C4.physics_book("PHYS", s=.8); print("hold read", C4.read_up(f, bk, T)); C4.show(f, "focused", gaze=(0, -1)); leg0(f); heads["leo"] = hd(f); cup = K.get("cup", id="CUP1", s=.8); cup.location = (1.62, -.10, A.table_z(T) + .002); print("check", A.check(f, [], T)); rg = "booth_four"; shoot(V(-.35, -6.6, 4.5), V(.42, 1.4, 3.35), 40, heads["leo"], 4)
elif w == "yale":
    f = fam("TEEN"); A.place(f, dict(pos=(3.2, -2.2), rot=-12)); C4.show(f, "for_yale"); heads["leo"] = h = hd(f); rg = "booth_four"; shoot(h + V(-.8, -6, .1), h + V(0, 0, -.2), 50, h, 4)
elif w.startswith("sk_"):''')
r2('C4.show(f, "focused", gaze=(0, -1)); leg0(f); heads["leo"] = hd(f); rg = "booth_four"; shoot(V(-.55','C4.show(f, "focused", gaze=(0, -1)); leg0(f); cup = K.get("cup", id="CUP1", s=.8); cup.location = (1.72, -.45, A.table_z(T) + .002); heads["leo"] = hd(f); rg = "booth_four"; shoot(V(-.55')
open("stage2.py","w",encoding="utf-8").write(t)
