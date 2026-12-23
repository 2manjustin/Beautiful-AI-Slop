"""c3m.py c3a|c3b : three angry customers crowd Booth Four (53 frames) / Leo throws his hands up and snaps back (91 frames). Staging = v3 of ep4.py; every customer moves as one rigid figure, only the head turns by itself -> work/SHOT.blend"""
import sys, os, math, time, shutil; T0 = time.time(); sys.dont_write_bytecode = True; H0 = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H0); W = sys.argv[1]
import ep4 as EP; from ep4 import *; H0 = os.path.dirname(os.path.abspath(EP.__file__)).replace("\\", "/"); FPS = 24; N = dict(c3a=53, c3b=91)[W]; J_ = json.load(open(H0 + "/lips.json", encoding="utf8")); LIP, ACC = J_[W], J_[W + "_accents"]
X = EP.X; X.clear(); X["cam"], X["tgt"] = start((W_, H_)); X["fo"] = bpy.data.objects.new("focus", None); sc = bpy.context.scene; sc.collection.objects.link(X["fo"]); cam, tgt, fo = X["cam"], X["tgt"], X["fo"]
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x))); seg = lambda t, a, b: sm((t - a) / (b - a)); mix = lambda a, b, u: a + (b - a) * u
def kick(u, up=.07, down=.16): return 0. if u <= 0 else sm(u / up) if u < up else math.exp(-(u - up) / down) * math.cos((u - up) * 9)
J = lambda t: sum(kick(t - a + .03) for a in ACC); lip = lambda t: next((v for a, v in reversed(LIP) if t >= a - .001), None)
def k_(o, *p): [o.keyframe_insert(q, frame=i) for q in p]
ST, R = {}, {}
def face(f, key):
    key = (f.name, *key)
    if key not in ST: f.faces.pop(("shown", False), None); C4.show(f, key[1], key[2], key[3], key[4], smile=-1., browup=key[5]); ST[key] = f.faces[("shown", False)][0]; ST[key].name = f"{f.name}_shown{len(ST)}"
    R.setdefault(f.name, {})[i] = key
P, rg, lf, props, _, chk = EP.v3(); S = X["S"]; T = S["tables"]["hero"]["obj"]; z = A.table_z(T); A.upd(); f0, a1, a2, a3 = P["leo"], P["c1"], P["c2"], P["c3"]
for f in P.values(): [bpy.data.objects.remove(o, do_unlink=True) for o in f.faces.pop(("shown", False), [])]
eye, at = cam.location.copy(), tgt.location.copy(); G = dict(c1=a1, c2=a2, c3=a3); M0 = {k: f.root.matrix_world.copy() for k, f in G.items()}; HB = {k: V(*f.head.rotation_euler) for k, f in G.items()}; hb = V(*f0.head.rotation_euler)
bk = None
if W == "c3a":      # he still holds the book
    [A.hang(f0, A.M(f0), s) for s in "RL"]; f0.torso.rotation_euler = (0, 0, 0); f0.head.rotation_euler = (0, 0, 0); bk = C4.physics_book("PHYS", s=.8); print("hold", C4.read_up(f0, bk, T)); over_edge(f0, bk); hb = V(rad(-3), 0, 0); lens, fst, foc = 30, 6., "c1"
else: bk = C4.physics_book("PHYS", loc=(float(os.environ.get("BX", -.55)), -.45, z + .002), rot=168, shut=1.0, s=.8); eye, at = V(1.05, -7.6, 3.95), hd(f0) + V(-.02, 0, -.42); lens, fst, foc = 40, 3.6, "leo"
shoot(eye, at, lens, hd(P[foc]), fst); CK = []
def group(k, dx, dy, dz, rx, rz):
    M = M0[k]; b = M.translation; G[k].root.matrix_world = Matrix.Translation(b + V(dx, dy, dz)) @ Matrix.Rotation(rad(rz), 4, "Z") @ Matrix.Rotation(rad(rx), 4, (Matrix.Rotation(M.to_euler().z, 3, "Z") @ V(1, 0, 0))) @ Matrix.Translation(-b) @ M
m0 = A.M(f0); AR = {}
if W == "c3b":
    for s, up in (("R", .30), ("L", .52)): AR[s] = (V(m0.px * .75, -(m0.fr + .62 * m0.L), max(m0.sz - .42 * m0.L, 0)), V(m0.px + (.34 if s == "R" else .30) * m0.L, -(m0.fr + .22 * m0.L), m0.sz + up * m0.L), V(.32 if s == "R" else .25, -.10, 1))
for i in range(1, N + 1):
    t = (i - 1) / FPS; j = J(t); v = lip(t)
    if W == "c3a":      # they come in with two quick steps, from both sides and from behind, then only jab and shout
        st = lambda d: (1 - seg(t + .14, d, d + .55), abs(math.sin(math.pi * 2 * max(0, min(1, (t + .14 - d) / .55)))) * .07)
        q, h = st(0); group("c1", -1.05 * q, -.35 * q, h, 2.6 * j + 1.5 * (1 - q), 0); q, h = st(.10); w2 = sum(kick(t - a) for a in (.45, .98, 1.52)); group("c2", 1.15 * q, -.30 * q, h, 1.8 * w2, 0); q, h = st(.18); group("c3", -.42 * q, 0, .3 * h, 1.2 * math.sin(t * 5) * (1 - q), 0)
        a1.head.rotation_euler = HB["c1"] + V(rad(4 * J(t - .03)), 0, rad(2.5 * math.sin(t * 7))); a2.head.rotation_euler = HB["c2"] + V(rad(3 * w2), 0, rad(3 * math.sin(t * 5 + 1))); a3.head.rotation_euler = HB["c3"] + V(0, 0, rad(4 * math.sin(t * 4.2)))
        face(a1, ("shouting" if v or t < .2 else "angry", v, 0., (.9, .3), 0.)); face(a2, ("angry", "OH" if .45 <= t < .62 or 1.52 <= t < 1.72 else "EH" if .62 <= t < .8 or .98 <= t < 1.2 else None, 0., (-.8, 0), 0.)); face(a3, ("angry", None, .9 if 1.0 <= t < 1.09 else 0., (.7, -.5), 0.))
        L_ = seg(t, .22, .36) * (1 - seg(t, .92, 1.08)); R_ = seg(t, .95, 1.10) * (1 - seg(t, 1.55, 1.7)); f0.head.rotation_euler = hb + V(rad(4 * seg(t, .1, .25) + 1.5 * j), rad(-3 * L_ + 3 * R_), rad(-26 * L_ + 24 * R_))      # looks from one to the other
        face(f0, ("focused" if t < .15 else "angry", None, .95 if .19 <= t < .27 or .95 <= t < 1.03 else .30 if t > .27 else 0., (-1.6 * L_ + 1.6 * R_ > .8 and (1.4, .3) or L_ > .5 and (-1.4, .3) or (0, .2)), 1.))
        cam.location = eye + (at - eye).normalized() * (.55 * sm(t / 2.2)); fo.location = hd(a1).lerp(hd(f0), .55)
    else:
        u = seg(t, .06, .24); ov = kick(t - .20, .08, .14) * .06; beat = sum(kick(t - a + .02, .07, .15) for a in ACC[1:]); dn = seg(t, 3.30, 3.62)
        f0.torso.rotation_euler = (rad(mix(3, -5, u) + 1.6 * beat + 5 * dn), rad(1.2 * math.sin(t * 6)), 0); f0.head.rotation_euler = hb + V(rad(4.5 * J(t - .03) - 2 * dn), rad(3 * math.sin(t * 5.2) * (1 - dn)), rad(11 * math.sin(t * 3.1) * u * (1 - dn))); A.upd()
        for s, x_ in (("R", 1), ("L", -1)):
            a, b, d = AR[s]; p = a.lerp(b, u * (1 - .85 * dn)); p = p + V(.10 * math.sin(math.pi * u) * m0.L, -.10 * math.sin(math.pi * u) * m0.L, (ov + .07 * beat + .025 * math.sin(t * 9 + x_)) * m0.L * (1 - dn)); A.arm(f0, s, tuple(p), tuple(V(.1, -.8, .5).lerp(d, u * (1 - dn))), (0, 1, .1), (.8, .2, -1) if s == "R" else (.9, .2, -.8), "mitt")
        A.upd(); face(f0, ("snap", v, .35 if t > 3.4 else .9 if 2.28 <= t < 2.36 else 0., (0, 0) if t < 3.3 else (-.6, .2), 1. if beat > .45 else 0.))
        shock = seg(t, .16, .34); group("c1", -.10 * shock, -.06 * shock, 0, -2.4 * shock + .5 * math.sin(t * 4), 0); group("c2", .12 * shock, -.05 * shock, 0, -2.2 * shock + .5 * math.sin(t * 3.6 + 1), 0); group("c3", -.05 * shock, 0, 0, -1.4 * shock, 0)
        for k, f in G.items(): f.head.rotation_euler = HB[k] + V(rad(-3 * shock), 0, rad(1.5 * math.sin(t * 2.5 + len(k))))
        face(a1, ("angry", "OH" if .3 <= t < 1.4 else None, .95 if 1.6 <= t < 1.68 else 0., (.9, .3), 2. if t > .25 else 0.)); face(a2, ("angry", "EH" if .35 <= t < 1.1 else None, .95 if 2.0 <= t < 2.08 else 0., (-.8, 0), 2. if t > .25 else 0.)); face(a3, ("angry", None, 0., (.7, -.5), 0.))
        cam.location = eye + (at - eye).normalized() * (.75 * sm(t / 3.7)) + V(.014 * beat, 0, .012 * beat); fo.location = hd(f0)
    tgt.location = at; k_(cam, "location"); k_(tgt, "location"); k_(fo, "location"); [A.key(f, i) for f in P.values()]
    if i % 6 == 1: print('T', i, round(time.time() - T0), flush=True)
    if i in ((25,) if W == "c3a" else (13,)):
        A.upd(); fur = pick("hero_", "table_hero", "chair", "bench", "div", "column"); hp = [round(A.Solid([o for o in ms([T]) if "_top" in o.name]).depth(A.hand_pts(f0, s))[0], 3) for s in "LR"]; hb_ = [round(A.Solid(body(f0)).depth(A.hand_pts(f0, s))[0], 3) for s in "LR"]
        CK.append((i, "hands in table, body", hp, hb_, "in furniture", {k: [o.name for o in fur if tree([o]).overlap(tree(ms([f.root])))][:4] for k, f in G.items()}, "people in each other", [a + b for a, b in (("c1", "leo"), ("c2", "leo"), ("c3", "leo"), ("c1", "c2"), ("c1", "c3")) if tree(ms([P[a].root])).overlap(tree(ms([P[b].root])))], "heads", {k: box(ms([f.head])) for k, f in P.items()}))
# one face per figure that is always there, its picture changes per frame (a face switched on in a moving frame has no past for the motion blur and turns pale)
SQ = f"{H0}/work/{W}_faces"; shutil.rmtree(SQ, ignore_errors=True)
def pn(o): return next(nd for nd in o.data.materials[0].node_tree.nodes if nd.type == "TEX_IMAGE")
for n, r_ in R.items():
    d_ = f"{SQ}/{n}"; os.makedirs(d_)
    for i in range(1, N + 1): shutil.copyfile(bpy.path.abspath(pn(ST[r_[i]]).image.filepath), f"{d_}/face_{i:04d}.png")
    one = ST[r_[1]]; [bpy.data.objects.remove(o, do_unlink=True) for k, o in ST.items() if k[0] == n and o is not one]; one.hide_render = one.hide_viewport = False; im = bpy.data.images.load(f"{d_}/face_0001.png", check_existing=False); im.name = f"faceseq_{n}"; im.source = "SEQUENCE"; nd = pn(one); nd.image = im; u_ = nd.image_user; u_.frame_duration = N; u_.frame_start = 1; u_.frame_offset = 0; u_.use_auto_refresh = True; u_.use_cyclic = False
def curves(a): return [q for l in a.layers for s in l.strips for b in s.channelbags for q in b.fcurves]
for a in bpy.data.actions:
    for q in curves(a):
        rot = "rotation" in q.data_path; pv = None
        for p in q.keyframe_points:
            if rot:
                y = p.co.y
                while pv is not None and y - pv > math.pi: y -= 2 * math.pi
                while pv is not None and y - pv < -math.pi: y += 2 * math.pi
                p.co.y = y; pv = y
            p.interpolation = "CONSTANT" if "hide" in q.data_path else "LINEAR"
sc.frame_start, sc.frame_end = 1, N; r = sc.render; r.fps = FPS; r.use_motion_blur = True; r.motion_blur_shutter = .4; r.motion_blur_position = "CENTER"; sc.frame_set(N // 2); A.upd(); H = [hd(f) for f in P.values()]
SK.light(S, eye, sum(H, V(0, 0, 0)) / len(H), **{k: v * lf for k, v in PL.rig(S, rg).items()}); print("HIDDEN", SK.clear_view(S, [eye], H, near=1.4)); PO = {}
for i in range(1, N + 1):
    sc.frame_set(i); A.upd()
    for o in ms([f.root for f in P.values()]):
        if "_shown" not in o.name and not o.hide_render: PO.setdefault(o.name, []).append(np.array([o.matrix_world @ Vector(c) for c in o.bound_box]))
Q = []
for n, L in PO.items():
    if len(L) == N: L = np.array(L); d = np.linalg.norm(np.diff(L, axis=0), axis=2).max(1); a = np.linalg.norm(np.diff(L, 2, axis=0), axis=2).max(1); Q.append((round(float(a.max()), 3), int(a.argmax()) + 2, round(float(d.max()), 3), int(d.argmax()) + 2, n))
print("JUMP change, frame, step, frame:", sorted(Q, reverse=True)[:8]); print("FACES", len(ST)); [print("C", *c) for c in CK]
sc.frame_set(1); A.upd(); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{H0}/work/{W}.blend", compress=True); print("BUILT", W, round(time.time() - T0), flush=True)
