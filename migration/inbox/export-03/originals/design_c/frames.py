"""frames.py OUT [F1,F2,F3,chars] - design C reproductions of three original frames (BRICK_RES, BRICK_SAMPLES)."""
import sys, os, math, time, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "skill", "scripts")); os.chdir(os.path.join(H, "skill", "scripts"))
import bpy
from mathutils import Vector, Matrix, Euler
import brick_engine as E, figure_ref as FR, room as R, director as D
from cast import look
out = os.path.join(H, "out", sys.argv[1]); os.makedirs(out, exist_ok=True); want = sys.argv[2].split(",") if len(sys.argv) > 2 else ["F1", "F2", "F3"]
res = tuple(int(v) for v in os.environ.get("BRICK_RES", "480x270").split("x")); spp = int(os.environ.get("BRICK_SAMPLES", "16"))
t0 = time.time(); cam, tgt = E.reset_scene(res, 24, "CYCLES", spp); sc = bpy.context.scene; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .04
S = R.build_room(E); names = ["TEEN", "MOM", "GRANDMA", "GRANDPA", "GIRL"]; figs = {n: FR.Figure(n, look(n)) for n in names}; rad = math.radians
cc = bpy.data.collections.new("CAST_LIT")
for f in figs.values():
    for o in [f.root]+list(f.root.children_recursive):
        if o.type in ("MESH", "CURVE"): cc.objects.link(o)
bl = bpy.data.lights.new("beauty", "SUN"); bl.angle = rad(50); bl.color = (1, .93, .90); bl.energy = float(os.environ.get("BEAUTY", "1.2")); blo = bpy.data.objects.new("beauty", bl); sc.collection.objects.link(blo)
blo.parent = cam; blo.rotation_euler = (rad(-16), rad(-14), 0); blo.light_linking.receiver_collection = cc
props = []


def reach(f, side, target, down=None, seed=0):
    """aim wrist at a world point: search shoulder (3) + elbow (1); prefers low elbows and a hand direction `down`."""
    bpy.context.view_layer.update(); piv = f.arms[side]; elb = f.elbows[side]; geo = elb.parent; hand = f.props["hand"+side]
    A = piv.parent.matrix_world @ Matrix.Translation(piv.location); G = geo.matrix_basis; B = Matrix.Translation(elb.location); HL = Matrix.Translation(hand.location); T = Vector(target); sx = -1 if side == "L" else 1
    dn = Vector(down).normalized() if down else None
    def cost(q):
        M = A @ Euler(q[:3]).to_matrix().to_4x4() @ G @ B; Hm = M @ Matrix.Rotation(q[3], 4, "X") @ HL; p = Hm.translation
        c = (p-T).length_squared*6 + .05*max(0, M.translation.z-A.translation.z+.3) + .02*(q[1]**2+q[2]**2)
        if dn: c += .35*(1-(Hm.to_3x3() @ Vector((0, 0, -1))).normalized().dot(dn))
        c += 4*max(0, sx*-1*(M.translation-A.translation).dot(A.to_3x3() @ Vector((1, 0, 0)))-.05)
        return c
    best = None; rng = random.Random(seed)
    for s in range(10):
        q = [rng.uniform(-2.2, .2), rng.uniform(-.6, .6), rng.uniform(-.6, .6), rng.uniform(-1.6, 0)]; c = cost(q); st = .5
        while st > .004:
            ok = False
            for i in range(4):
                for d in (st, -st):
                    r = list(q); r[i] += d; r[3] = min(.02, max(-2.1, r[3])); k = cost(r)
                    if k < c: q, c, ok = r, k, True
            if not ok: st *= .5
        if best is None or c < best[0]: best = (c, q)
    piv.rotation_euler = best[1][:3]; elb.rotation_euler = (best[1][3], 0, 0)


def pose(n, x, y, yaw, z=None, sit=True, head=(0, 0, 0), lean=0, expr="smile", L=None, Rr=None, dL=None, dR=None):
    f = figs[n]; f.root.location = (x, y, (1.25-f.hips_z if sit else 0) if z is None else z); f.root.rotation_euler = (0, 0, rad(yaw)); f.torso.rotation_euler = (rad(lean), 0, 0); f.head.rotation_euler = [rad(a) for a in head]
    for s in "LR": f.legs[s].rotation_euler = (rad(-90) if sit else 0, 0, 0); f.arms[s].rotation_euler = (0, 0, 0); f.elbows[s].rotation_euler = (0, 0, 0)
    for (k, tk), os_ in f.faces.items():
        for o in os_: o.hide_render = not (k == expr and not tk)
    if L: reach(f, "L", L, dL)
    if Rr: reach(f, "R", Rr, dR, 1)
    return f


def clear():
    for f in figs.values(): f.root.location = (0, 0, -80)
    for p in props:
        for o in [p]+list(p.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
    props.clear()


def shoot(name, loc, aim, lens, focus, fst=2.8, r=None):
    cam.location = loc; tgt.location = aim; cam.data.lens = lens; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = focus; cam.data.dof.aperture_fstop = fst
    sc.render.resolution_x, sc.render.resolution_y = r or res; sc.render.filepath = p = os.path.join(out, name+".png"); t = time.time(); bpy.ops.render.render(write_still=True); finish(p); print(name, "%.1fs" % (time.time()-t), flush=True)


def finish(p):
    """soft highlight bloom + gentle vignette (the originals are clean and bright, so no heavy grade)."""
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(p).convert("RGB"); a = np.asarray(im).astype("f")/255; h, w, _ = a.shape; lum = a.max(-1, keepdims=True); hi = Image.fromarray((np.clip((lum-.8)/.2, 0, 1)*a*255).astype("uint8"))
    a = a + .22*np.asarray(hi.filter(ImageFilter.GaussianBlur(w*.02))).astype("f")/255
    yy, xx = np.mgrid[0:h, 0:w]; q = np.sqrt(((xx/w-.5)*2)**2+((yy/h-.5)*2)**2)/1.414; a *= (1-.16*np.clip(q-.45, 0, 1)/.55)[..., None]
    Image.fromarray((np.clip(a, 0, 1)*255+.5).astype("uint8")).save(p)


BL = next((k for k, t in figs["GRANDPA"].faces if k in ("blink", "closed", "sleepy") and not t), "smile")


def F1():
    R.set_zone(S, "booth", "straight"); S["pennant"].location = (.42, 2.6, 4.15)
    pose("GRANDPA", -1.6, .1, 40, head=(0, 0, 32), expr=BL, L=(-1.75, -1.1, 2.12), Rr=(-.35, -.95, 2.1), dL=(.45, -1, -.25), dR=(.6, -1, -.25))
    pose("TEEN", 2.35, .1, -30, z=-.02, sit=False, head=(4, 0, -12), expr="smile", L=(1.30, -.95, 3.24), Rr=(1.95, -.95, 3.16), dL=(.5, -.6, -.6), dR=(-.5, -.4, -.7))
    c = Vector((1.50, -1.25, 2.76)); k = .74
    props.append(R.table("t1", 4.6, 2.6, (.6, -1.9, 2.0), "#BD875A")); props.append(R.cup("c1", (.42, -1.45, 2.0), .24)); props.append(R.teapot("tp1", c, -22, k))
    e = c + Matrix.Rotation(rad(-22), 3, "Y") @ Vector((-1.2, 0, .3))*k
    props.append(R.tube("stream", [e, e+Vector((-.10, -.04, -.06)), Vector((.46, -1.45, 2.36))], [.04, .045, .04], R.pm("teaS", "#8A4518", .08, .6)))
    shoot("F1", (.05, -7.4, 2.75), (.05, 0, 3.3), 39, 7.2)


def F2():
    X = R.KX; R.set_zone(S, "kitchen")
    pose("GRANDMA", X-1.95, .1, 42, z=.22, sit=False, head=(0, 0, 14), expr="flat", L=(X-1.95, -1.0, 2.25), Rr=(X-1.05, -.45, 2.5), dL=(.7, -1, -.1), dR=(1, -.5, .1))
    pose("GRANDPA", X+.08, 1.5, 0, expr="smile", L=(X-.72, .75, 2.15), Rr=(X+.9, .75, 2.15), dL=(.2, -1, -.2), dR=(-.2, -1, -.2))
    pose("TEEN", X+2.55, -.1, -46, head=(0, 0, -14), expr="smile", L=(X+1.55, -.35, 2.3), Rr=(X+1.95, -1.25, 2.2), dL=(-.8, -.5, -.2), dR=(-1, -.3, -.2))
    props.append(R.table("t2", 3.2, 2.5, (X+.0, -.45, 2.05), "#B97E50", box=True)); props.append(R.bao_plate("bp", 4, (X-.32, -.6, 2.05), .92, .33)); props.append(R.cup("c2", (X+1.05, -.6, 2.05), .26))
    shoot("F2", (X+.1, -8.0, 3.0), (X+.05, 0, 3.2), 40, 8.2)


def F3():
    R.set_zone(S, "booth", "U"); S["pennant"].location = (.55, 2.6, 4.75)
    pose("MOM", -2.7, -.35, 36, head=(0, 0, 14), expr="smile", L=(-2.55, -1.45, 2.2), Rr=(-1.65, -1.0, 2.25), dL=(.6, -1, -.2), dR=(.8, -1, -.2))
    pose("GIRL", -.2, 1.1, 4, z=.35, head=(0, -5, -4), expr="grin", L=(-.7, .45, 2.2), Rr=(.72, .62, 2.85), dL=(.2, -1, -.2), dR=(.1, -.2, 1))
    pose("GRANDMA", 3.0, -.3, -40, z=.12, head=(0, 0, -14), expr="smile", L=(2.05, -.75, 2.3), Rr=(2.65, -1.35, 2.3), dL=(-.8, -.8, -.2), dR=(-.7, -1, -.2))
    s = R.test_sheet("sheet3", None, (.92, .42, 3.3)); s.rotation_euler = (0, rad(9), rad(6)); props.append(s)
    props.append(R.table("t3", 4.6, 2.9, (.1, -1.45, 2.0), "#D0A47C", rot=-13))
    props.append(R.bao_plate("b1", 3, (-1.25, -1.35, 2.0), .72, .26)); props.append(R.bao_plate("b2", 3, (.0, -.4, 2.0), .68, .24)); props.append(R.bao_plate("b3", 2, (1.55, -1.6, 2.0), .72, .26))
    shoot("F3", (.1, -8.3, 3.6), (.1, 0, 3.05), 36, 8.0)


def chars():
    from PIL import Image
    R.set_zone(S, "booth", "straight"); W, Hh = 480, 540; b = Image.new("RGB", (W*5, Hh))
    for i, n in enumerate(names):
        clear(); f = pose(n, 0, 0, 24, sit=False, expr="smile"); z = f.head_z; shoot("char_"+n, (0, -5.2, z-.1), (0, 0, z-.45), 50, 5.0, 2.8, (W, Hh)); b.paste(Image.open(os.path.join(out, f"char_{n}.png")), (i*W, 0))
    b.save(os.path.join(out, "chars.jpg"), quality=93)


print(sorted(figs["GRANDPA"].faces), flush=True); print("build %.1fs" % (time.time()-t0), flush=True)
for w in want: clear(); globals()[w]()
if "F1" in want and "F2" in want and "F3" in want:
    from PIL import Image
    W, Hh = 960, 540; c = Image.new("RGB", (W*3, Hh*2))
    for i, (n, t) in enumerate((("F1", "t197.5"), ("F2", "t211"), ("F3", "t44.5"))):
        c.paste(Image.open(os.path.join(H, "../../look4/target", t+".png")).convert("RGB").resize((W, Hh)), (i*W, 0)); c.paste(Image.open(os.path.join(out, n+".png")).convert("RGB").resize((W, Hh)), (i*W, Hh))
    c.save(os.path.join(out, "compare.jpg"), quality=92)
