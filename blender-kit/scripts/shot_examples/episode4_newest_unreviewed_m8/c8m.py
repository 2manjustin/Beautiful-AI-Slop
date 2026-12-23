"""c8m.py : c8c, 72 frames. Leo content at Booth Four, the customers of c3 stand frozen round him with open mouths; at CLAP they all burst into a standing ovation at once. Staging of v3 without the pointing -> work/c8c.blend"""
import sys, os, math, time; T0 = time.time(); sys.dont_write_bytecode = True; H0 = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H0)
import ep4 as EP; from ep4 import *; H0 = os.path.dirname(os.path.abspath(EP.__file__)).replace("\\", "/"); FPS, N, W = 24, 72, "c8c"; CL = float(os.environ.get("CLAP", 1.43))      # seconds: on "Five-star" in line 9 (line starts at c8a+0.7 = -0.3 here; the word comes 1.5 to 2.2 s later in the eight takes). ONE number: set it again when the take is chosen
en = lambda k, d: float(os.environ.get(k, d)); X = EP.X; X.clear(); X["cam"], X["tgt"] = start((W_, H_)); X["fo"] = bpy.data.objects.new("focus", None); sc = bpy.context.scene; sc.collection.objects.link(X["fo"]); cam, tgt, fo = X["cam"], X["tgt"], X["fo"]
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x))); seg = lambda t, a, b: sm((t - a) / (b - a)); inv3 = lambda u: .5 - math.sin(math.asin(1 - 2 * max(0., min(1., u))) / 3)
def k_(o, *p): [o.keyframe_insert(q, frame=i) for q in p]
ST, R = {}, {}
def face(f, key):
    key = (f.name, *key)
    if key not in ST: f.faces.pop(("shown", False), None); C4.show(f, key[1], key[2], lid=key[3], gaze=key[4]); ST[key] = f.faces[("shown", False)][0]; ST[key].name = f"{f.name}_shown{len(ST)}"
    R.setdefault(f.name, {})[i] = key
S, MK, TB, T, f0 = booth4(-2, .18); A.pose(f0, "arms_on_table", table=T, wide=.55); leg0(f0); [setattr(o, "hide_render", True) for o in pick("chair_4s")]
G = dict(angry1=stand("angry1", en("C1X", -1.12), en("C1Y", -2.75), en("C1R", 29), "angry"), clapper=stand("clapper", en("KX", 3.22), en("KY", .42), en("KR", -36), "smile"), angry3=stand("angry3", en("C3X", -2.25), en("C3Y", -.30), en("C3R", 62), "angry")); G["angry3"].root.location.z = 1.345; A.upd(); H = hd(f0); a3 = G["angry3"]; FU = pick("hero_", "table_hero", "bench", "div", "column"); FT = tree(FU)
a3.root.location = (en('C3X', -2.10), en('C3Y', -.30), 1.345); a3.root.rotation_euler.z = rad(en('C3R', 48)); A.upd(); print('PLACE big man', [o.name for o in FU if tree([o]).overlap(tree(ms([a3.root])))])
for f in (f0, *G.values()): [bpy.data.objects.remove(o, do_unlink=True) for o in f.faces.pop(("shown", False), [])]
eye, at = V(1.35, -11.0, 4.15), V(.42, .3, 3.0); shoot(eye, at, 30, H, 6); A.look_at(f0, eye, .5, body_=0); h0 = V(*f0.head.rotation_euler); Z = {}
LK = dict(clapper=.40, angry1=.55, angry3=.25)      # heads only partly towards Leo: the faces stay visible
FRZ = dict(clapper="worried", angry1="worried", angry3="shock")
look = lambda n, f: A.look_at(f, eye if n == 'angry3' else H, .55 if n == 'angry3' else LK[n], body_=0)      # the big man shows his face to the camera
for n, f in G.items():
    look(n, f); z = Z[n] = dict(still=A.snap(f), at=f.root.location.copy()); m = A.M(f)
    if n != "angry3":
        def clap(o, x): A.zero(f); m = A.M(f); [A.arm(f, s, (x * m.w + .42 * o, -(m.fr + .60 * m.L), m.sz * .70), (-.10 * o, -.85, .50), (1, 0, 0), (.9, .3, -.7), "flat") for s in "RL"]; C4.hands_out(f); A.upd()
        x = .46
        while x > .2:
            clap(0., x)
            if A.Solid([A.hand_obj(f, "L")]).depth(A.hand_pts(f, "R"))[0] > .002: break
            x -= .01
        for q, o in (("a", 0.), ("b", en("OPEN", 1.9))): clap(o, x); look(n, f); z[q] = A.snap(f)
        print("palms", round(x, 2))
    else:
        x = .60
        while x < 1.3:      # on the way up the fists pass close before the chest, so that no arm crosses Leo
            A.zero(f); m = A.M(f); [A.arm(f, s, (x, -(m.fr + en("SY", .40) * m.L), m.sz - en("SZ", .34) * m.L), (0, -.12, 1), (0, -1, .1), (1.2, .3, -.7), "flat") for s in "RL"]; C4.hands_out(f); A.upd(); n_ = len(tree(ms([f.elbows["L"]])).overlap(tree(ms([f.elbows["R"]]))))
            if not n_: break
            x += .05
        look(n, f); z["m"] = A.snap(f); print("chest", round(x, 2), "arms into each other", n_, "with Customer 1", len(tree(ms([f.root])).overlap(tree(ms([G["angry1"].root])))))
        for q, u in (("a", .78), ("b", 1.0)): [A.arm(f, s, (m.px + en("ARM", .24) * m.L, -.30, m.sz + u * m.L), (.35, 0, 1), (0, 1, 0), (1, 0, .2)) for s in "RL"]; C4.hands_out(f); look(n, f); z[q] = A.snap(f)
print("T poses", round(time.time() - T0), flush=True); CK = []; DEL = dict(clapper=0., angry1=.09, angry3=.03); PER = dict(clapper=.25, angry1=.292, angry3=.42)
for i in range(1, N + 1):
    t = (i - 1) / FPS
    for n, f in G.items():
        z = Z[n]; u = t - CL - DEL[n]; w = seg(u, 0, .21 if n == "angry3" else .17); ph = .5 - .5 * math.cos(2 * math.pi * max(0, u) / PER[n]); hop = 0.
        if w <= 0: A.load(f, z["still"]); face(f, (FRZ[n], None, .95 if n == "angry3" and 28 <= i <= 29 else 0., (0, 0)))
        else:
            b = A.blend(z["a"], z["b"], inv3(ph)); A.load(f, b if w >= 1 else (A.blend(z["still"], z["m"], w / .45) if w < .45 else A.blend(z["m"], b, (w - .45) / .55)) if n == "angry3" else A.blend(z["still"], b, inv3(w))); k = max(0, u - .10) / (.42 if n == "angry1" else PER[n]); hop = 0 if n == "clapper" else .5 * .60 * (k % 1) * (1 - k % 1) if n == "angry1" else .60 * (k % 1) * (1 - k % 1); f.head.rotation_euler.x += rad(3) * math.sin(2 * math.pi * u / .4); face(f, ("smile", "AH" if (u / .25) % 2 < 1.3 else None, 0., (0, 0)))
        f.root.location = z["at"] + V(0, 0, hop); A.key(f, i)
    f0.head.rotation_euler = h0 + V(rad(4 * (seg(t, 1.5, 1.7) - seg(t, 1.75, 2.0))), 0, rad(2 * math.sin(t * 1.6))); face(f0, ("satisfied" if t < CL + .12 else "smile", None, {20: .6, 21: .95, 22: .95, 23: .6}.get(i, 0.), (0, 0))); A.key(f0, i)
    jolt = .05 * math.exp(-(t - CL) / .12) * math.sin((t - CL) * 40) if t > CL else 0.; cam.location = eye + (at - eye).normalized() * (.8 * sm(t / 3.1)) + V(0, 0, jolt); tgt.location = at + V(0, 0, .12 * sm(t / 3.1)); fo.location = H; k_(cam, "location"); k_(tgt, "location"); k_(fo, "location")
    if i == 1 or i >= 34:
        A.upd(); fur = pick("hero_", "table_hero", "chair", "bench", "div", "column"); P = dict(leo=f0, **G); nm = list(P); tr = {n: tree(ms([f.root])) for n, f in P.items()}; CK.append((i, "people", [(a, b) for k, a in enumerate(nm) for b in nm[k + 1:] if tr[a].overlap(tr[b])], "furniture", {n: [o.name for o in fur if tree([o]).overlap(tr[n])][:5] for n in G}, "big man's hand", box(ms([a3.props['handL']])), "pennant", box(pick("pennant"))))
# one face per figure that is always there, its picture changes per frame (from n3/c3m.py: a face switched on in a moving frame has no past for the motion blur and turns pale)
import shutil; SQ = f"{H0}/work/{os.path.basename(sys.argv[1])[:-6]}_faces"; shutil.rmtree(SQ, ignore_errors=True)
def pn(o): return next(nd for nd in o.data.materials[0].node_tree.nodes if nd.type == "TEX_IMAGE")
for n, r_ in R.items():
    d_ = f"{SQ}/{n}"; os.makedirs(d_)
    for i in range(1, N + 1): shutil.copyfile(bpy.path.abspath(pn(ST[r_[i]]).image.filepath), f"{d_}/face_{i:04d}.png")
    one = ST[r_[1]]; [bpy.data.objects.remove(o, do_unlink=True) for k, o in ST.items() if k[0] == n and o is not one]; one.hide_render = one.hide_viewport = False; im = bpy.data.images.load(f"{d_}/face_0001.png", check_existing=False); im.name = f"faceseq_{n}"; im.source = "SEQUENCE"; nd = pn(one); nd.image = im; u_ = nd.image_user; u_.frame_duration = N; u_.frame_start = 1; u_.frame_offset = 0; u_.use_auto_refresh = True; u_.use_cyclic = False
for a in bpy.data.actions:
    for c in [c for l in a.layers for s_ in l.strips for q in s_.channelbags for c in q.fcurves]: [setattr(p, "interpolation", "CONSTANT" if "hide" in c.data_path else "LINEAR") for p in c.keyframe_points]
sc.frame_start, sc.frame_end = 1, N; r = sc.render; r.fps = FPS; r.use_motion_blur = True; r.motion_blur_shutter = .35; r.motion_blur_position = "CENTER"; sc.frame_set(1); A.upd(); Hs = [H] + [hd(f) for f in G.values()]
SK.light(S, eye, sum(Hs, V(0, 0, 0)) / len(Hs), **{k: v * .92 for k, v in PL.rig(S, "booth_four").items()}); print("HIDDEN", SK.clear_view(S, [eye], Hs, near=1.4)); print("FACES", len(ST)); [print("C", *c) for c in CK]
bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1], compress=True); print("BUILT", W, round(time.time() - T0), flush=True)
