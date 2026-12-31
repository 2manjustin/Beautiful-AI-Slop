"""places_ep7.py - STREET, CARS and PROPS of Episode 7 (parallel parking). Imports the kit, places_ep4 and places_ep5 (read only). Numbers, marks and cameras: NOTES.md; test scenes: stage7.py

    import places_ep7 as P7
    S = P7.street()                      the whole street with the three cars (S["suv"], S["sedan"], S["red"]), marks and one camera per shot
    P7.park_at(S, t)  P7.nudge(S, u)     sedan's reverse swing 0..1, then the last bit back until the bumpers touch
    P7.shoot(S, cam, tgt, "s3a", figs=[dev])   camera, focus, light on faces. ONCE per scene
Every *_at / roll / door ... only SETS a state; P7.key(i, S["sedan"], ...) then writes keys for frame i.
World: road z -.43, pavement z -.02, rot 0 faces -Y. Cars: nose -x, own zero on the road under the middle. The kerb side is +y, the driver sits on the -y (road, camera) side."""
import math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, room as R, props_a as PA, props_kit as K, set_kit as SK, places_ep4 as PL, places_ep5 as P5
from brick_engine import empty, hexc
from figure_sculpt import pmat, block, stroke
rad = math.radians; HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.join(HERE, "tex"); os.makedirs(TX, exist_ok=True); P5.TX = PL.TX = TX
V, mk, lamp, glow, quad = P5.V, P5.mk, P5.lamp, P5.glow, P5.quad
ROAD, WALK, FY, KERB = -.43, -.02, PL.FY, PL.FY - 7.66      # KERB = y of the kerb's face
SK.MOOD.update(street7=dict(SK.MOOD["evening"], rig=(430, 400, 470, (1, .97, .94)), world=(.22, .28, .50), amb=.55))
def ease(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def black(): return pmat("p7_black", "#1C1E23", .48, .2)
def rubber(): return pmat("p7_tyre", "#1A1A1D", .72, .08)
def chrome(): return pmat("p7_chrome", "#D3D7DB", .16, .3, metallic=.9)
def dull(): return pmat("p7_dull", "#A3A4A3", .42, .1, metallic=.55)
def clear():
    m = pmat("p7_glass", "#7E9BB8", .05, .5); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .14; return m
def smoked():
    m = pmat("p7_glass2", "#26344A", .08, .6); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .72; return m


# ---------------------------------------------------------------- shapes
def fillet(P, r):
    """round the corners of a side view. P = [(x, z[, own radius])]"""
    out = []; n = len(P)
    for i, p in enumerate(P):
        a, b, c = Vector(P[i - 1][:2]), Vector(p[:2]), Vector(P[(i + 1) % n][:2]); q = p[2] if len(p) > 2 else r; u, v = (a - b), (c - b); lu, lv = u.length, v.length; u.normalize(); v.normalize(); an = u.angle(v)
        if q <= 0 or an > rad(174): out.append(tuple(b)); continue
        d = min(q / math.tan(an / 2), lu * .48, lv * .48); q = d * math.tan(an / 2); m = b + (u + v).normalized() * (q / math.sin(an / 2)); s, e = b + u * d - m, b + v * d - m; k = max(2, int(math.degrees(math.pi - an) / 9)); w = s.angle_signed(e)
        for j in range(k + 1): t = -w * j / k; out.append((m.x + s.x * math.cos(t) - s.y * math.sin(t), m.y + s.x * math.sin(t) + s.y * math.cos(t)))
    return out


def slab(name, P, y0, y1, mat, parent, bevel=.08, seg=4, warp=None, ny=1):
    """side view P [(x, z)] pulled from y0 to y1; warp(x, y, z) -> (x, y, z) bends it afterwards"""
    n = len(P); Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]; vs = [(x, y, z) for y in Y for x, z in P]
    if warp: vs = [warp(*v) for v in vs]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [tuple(range(n)), tuple(range(n * ny, n * ny + n))[::-1]] + [(j * n + i, j * n + n + i, j * n + n + (i + 1) % n, j * n + (i + 1) % n) for j in range(ny) for i in range(n)])
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); SK._link(o, parent)
    for p in me.polygons: p.use_smooth = True
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = rad(38); b.use_clamp_overlap = False; b.harden_normals = False
    w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = False; w.weight = 80; return o


def dent(o, cx, cz, side, r, deep):
    """push a real dent into the flat side of a slab"""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); bm = bmesh.new(); bm.from_mesh(me)
    for ax, c in ((0, cx), (2, cz)):
        for i in range(-17, 18): n = V(0, 0, 0); n[ax] = 1; p = V(0, 0, 0); p[ax] = c + r * i / 15; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n)
    ymax = max(v.co.y * side for v in bm.verts)
    for v in bm.verts:
        if v.co.y * side < ymax - .3: continue
        x, z = (v.co.x - cx) / r, (v.co.z - cz) / r / .72; a = math.atan2(z, x); d = math.hypot(x, z) * (1 + .16 * math.sin(3 * a + 1) + .08 * math.sin(5 * a))
        if d < 1: v.co.y -= side * deep * (1 - d * d) ** 1.4 * (1 + .10 * math.sin(5 * x + 3 * z))
    bm.to_mesh(me); bm.free(); o.data = me
    for p in me.polygons: p.use_smooth = True


def patch(name, cx, cz, w, h, y, side, mat, parent, seed=0, flat=False):
    """a matt spot of old filler on the paint (flat = on the bonnet, then cx, y, cz are its middle)"""
    r = random.Random(seed); f = [r.uniform(-.30, .30) for _ in range(6)]; P = []
    for i in range(48): a = 2 * math.pi * i / 48; k = 1 + sum(f[j] * math.sin((j + 2) * a + j) for j in range(5)) * .55; u, v = w / 2 * k * abs(math.cos(a)) ** .7 * math.copysign(1, math.cos(a)), h / 2 * k * abs(math.sin(a)) ** .7 * math.copysign(1, math.sin(a)); P.append((cx + u, y + side * .012, cz + v) if not flat else (cx + u, y + v, cz))
    o = SK._mesh(name, P, [tuple(range(48))], mat, parent); return o


def ring(name, R_, r, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0), n=48):
    o = stroke(name, [(R_ * math.cos(2 * math.pi * i / n), R_ * math.sin(2 * math.pi * i / n), 0) for i in range(n)], r, mat, parent, True, loc); o.rotation_euler = rot; return o


def own_glow(name, col, e, base):
    """a lamp glass of one car only: its strength can be keyed"""
    m = pmat(name, base, .22, .5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexc(col)[:3], 1); b.inputs["Emission Strength"].default_value = e; m.cycles.emission_sampling = "NONE"; return m
def _e(m, v): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v


# ---------------------------------------------------------------- the cars
# x: nose -L/2. wf, wr wheels; cowl, wb (windscreen foot, head), roof end, rear glass foot; door = (hinge, rear edge); belt = lower edge of the windows
KIND = dict(
    sedan=dict(L=11.0, W=4.5, r=.86, wf=-3.65, wr=3.45, low=.50, hood=1.92, cowl=-2.05, belt=2.30, wt=-.95, roof=4.86, re=2.30, rg=3.65, deck=2.22, door=(-1.80, 1.12), tum=.13, bev=.10, fr=.22, seat=.67, sx=.42, bz=.98),
    red=dict(L=8.6, W=4.2, r=.84, wf=-2.65, wr=2.65, low=.48, hood=1.95, cowl=-1.55, belt=2.42, wt=-.55, roof=4.50, re=1.35, rg=3.05, deck=2.30, door=(-1.35, 1.15), tum=.17, bev=.185, fr=.62, seat=.82, sx=.55, bz=.98),
    suv=dict(L=12.2, W=5.0, r=1.14, wf=-3.90, wr=3.80, low=.80, hood=2.95, cowl=-2.45, belt=3.20, wt=-1.62, roof=6.06, re=5.35, rg=5.80, deck=3.20, door=(-2.20, 1.02), tum=.09, bev=.17, fr=.20, seat=1.54, sx=.20, bz=1.25))
PAINT = dict(sedan=("#989C9C", .46, .14, .30), red=("#C4101A", .16, .9, 0.), suv=("#E4E5E6", .22, .6, 0.))


def car(name, kind, loc=(0, 0, 0), rot=0):
    """a civil car, hollow, big enough to sit in. Returns C with
    obj (moves the whole car), body (nods on the springs; seated people belong on it: ride(C, f)), doors["driver"], glass, steer, spin, wheel (steering wheel), M (lamp materials), seat numbers and size"""
    k = KIND[kind]; g = empty(name, loc); g.rotation_euler.z = rad(rot); b = empty(name + "_body", (0, 0, 0), g); C = dict(obj=g, body=b, kind=kind, name=name, k=k, steer=[], spin=[], M={}, lamps=[], glass={}, doors={}, state=dict(roll=0., steer=0.)); L, W, r = k["L"], k["W"], k["r"]; H = W / 2
    col, ro, co, me_ = PAINT[kind]; pt = pmat(f"p7_paint_{kind}", col, ro, co, metallic=me_, spec=.5, mottle=.05 if kind == "sedan" else 0); tr = chrome() if kind == "red" else dull() if kind == "sedan" else black(); se = pmat("p7_seat_" + kind, {"sedan": "#5B5148", "red": "#D9C7A6", "suv": "#3A3E46"}[kind], .62, .1); inn = pmat("p7_in_" + kind, {"sedan": "#77736B", "red": "#B9A98C", "suv": "#6A6F78"}[kind], .7, .08); bk = black(); gl = smoked() if kind == "red" else clear(); bv, belt, tum = k["bev"], k["belt"], k["tum"]
    B_ = lambda n, s, p, m, bv=.05, sg=4, par=b, **q: block(f"{name}_{n}", s, p, m, par, bv, sg, **q)
    lean = lambda y, z: y - math.copysign(max(0, z - belt) * tum, y); bow = lambda x, y: x + math.copysign(1, x) * -(.55 if kind == "red" else .20) * (abs(y) / H) ** 4 * max(0, (abs(x) - L / 2 + 1.6) / 1.6)
    wp = lambda x, y, z: (bow(x, y), lean(y, z), z); ra = r + .14; lo = k["low"]
    def arch(c): a = math.asin(max(-1, (lo - r) / ra)); return [(c + ra * math.cos(math.pi - a - (math.pi - 2 * a) * i / 30) * -1, r + ra * math.sin(a + (math.pi - 2 * a) * i / 30), 0) for i in range(31)]
    X = L / 2; f_ = k["fr"]; ny = 14
    # nose and tail are one solid each, with the wheel arches cut through
    nose = [(-X, lo, .12), (-X, k["hood"], f_ * 1.5), (k["cowl"] - .9, belt - .10, .5), (k["cowl"] + .25, belt, .05), (k["cowl"] + .25, lo, 0)] + [(x, z, 0) for x, z, _ in arch(k["wf"])]
    tail = [(X, lo, .12)] + [(x, z, 0) for x, z, _ in arch(k["wr"])] + [(k["wr"] - ra - .42, lo, 0), (k["wr"] - ra - .42, k["deck"], .05), (X, k["deck"] - (.02 if kind != "red" else .28), f_ * 1.6)]
    slab(name + "_nose", fillet([(q[0], q[1], 0 if len(q) < 3 or q[2] < bv * 1.3 else q[2]) for q in nose], 0), -H, H, pt, b, bv, 5, wp, ny); T_ = slab(name + "_tail", fillet([(q[0], q[1], 0 if len(q) < 3 or q[2] < bv * 1.3 else q[2]) for q in tail], 0), -H, H, pt, b, bv, 5, wp, ny); xt = k["wr"] - ra - .42
    B_("well", (L - 1.4, W - 1.9, r * 1.7), (0, 0, lo * .55 + r * .85), bk, .05); C["tail"] = T_
    # floor, sills, side panels behind the driver's door
    B_("floor", (xt - k["cowl"] + .3, W - .3, .10), ((xt + k["cowl"]) / 2, 0, lo + .10), pmat("p7_mat", "#2E3036", .9, .02), .01); d0, d1 = k["door"]
    for q in (-1, 1):
        y = q * H; B_("sill", (xt - k["cowl"] - .1, .24, .34), ((xt + k["cowl"]) / 2, q * (H - .13), lo + .17), pt if kind != "suv" else bk, .06)
        P = [(d1 + .03, lo + .34), (xt + .05, lo + .34), (xt + .05, belt), (d1 + .03, belt)]; slab(f"{name}_rear{q}", fillet(P, .05), q * (H - .20), y, pt, b, .05)
        slab(f"{name}_trim{q}", [(d1 + .1, belt - .03), (xt + (.9 if kind != "red" else .4), belt - .03), (xt + (.9 if kind != "red" else .4), belt + .05), (d1 + .1, belt + .05)], q * (H - .16), q * (H + .02), bk, b, .02); B_(f"han{q}", (.44, .10, .11), (min(xt - .45, d1 + 1.9), y + q * .05, belt - .42), tr if kind != "suv" else bk, .04)
        # pillars and roof rail, one frame per side
        zr = k["roof"]; A_ = [(k["cowl"] + .10, belt - .04), (k["wt"], zr - .10), (k["wt"] + .30, zr - .10), (k["cowl"] + .42, belt - .04)]; slab(f"{name}_pa{q}", A_, q * (H - .26), q * (H - .06), pt, b, .05, 3, wp)
        slab(f"{name}_pb{q}", [(d1 + .02, belt - .04), (d1 - .02, zr - .1), (d1 + .24, zr - .1), (d1 + .28, belt - .04)], q * (H - .24), q * (H - .07), bk if kind != "sedan" else pt, b, .04, 3, wp)
        cw = .62 if kind == "sedan" else .95 if kind == "red" else .55; Q = [(k["rg"] - cw * .9, belt - .05), (k["re"] - cw, zr - .1), (k["re"], zr - .10), (k["rg"] + .10, belt - .05)]; slab(f"{name}_pc{q}", Q, q * (H - .28), q * (H - .06), pt, b, .06, 3, wp)
        slab(f"{name}_gr{q}", [(d1 + .2, belt), (d1 + .16, zr - .16), (k["re"] - cw + .05, zr - .16), (k["rg"] - cw * .9 + .05, belt)], q * (H - .18), q * (H - .15), gl, b, 0, 1, wp)
        if kind == "suv": xm = 3.35; slab(f"{name}_pd{q}", [(xm, belt - .04), (xm - .05, zr - .1), (xm + .20, zr - .1), (xm + .25, belt - .04)], q * (H - .24), q * (H - .07), bk, b, .04, 3, wp); slab(f"{name}_clad{q}", [(d1, lo + .10), (xt + .1, lo + .10), (xt + .1, lo + .55), (d1, lo + .55)], q * (H - .1), q * (H + .05), bk, b, .05); slab(f"{name}_rail{q}", fillet([(-1.0, zr + .06), (-.8, zr + .30), (4.6, zr + .30), (4.9, zr + .06), (4.6, zr + .06), (4.45, zr + .17), (-.65, zr + .17), (-.75, zr + .06)], .05), q * 1.70, q * 1.86, chrome(), b, .03)
        # doors: the driver's one turns round its front edge
        D = empty(f"{name}_door{q}", (d0, q * (H - .10), 0), b); D["q"] = q; C["doors"]["driver" if q < 0 else "passenger"] = D; dp = pt if not (kind == "sedan" and q < 0) else pmat("p7_paint_door", "#727C87", .5, .12, metallic=.2, spec=.5); w = d1 - d0
        o = slab(f"{name}_dp{q}", fillet([(.03, lo + .34), (w - .03, lo + .34), (w - .03, belt), (.03, belt)], .06), -.10, .10, dp, D, .05); block(f"{name}_di{q}", (w - .3, .08, belt - lo - .6), (w / 2, -q * .12, (belt + lo) / 2 + .15), inn, D, .03); block(f"{name}_da{q}", (w * .5, .16, .13), (w * .52, -q * .20, belt - .55), se, D, .05); block(f"{name}_dt{q}", (w - .02, .20, .08), (w / 2, q * .01, belt), bk, D, .02); block(f"{name}_dh{q}", (.44, .10, .11), (w - .45, q * .15, belt - .42), tr if kind != "suv" else bk, D, .04)
        if kind == "suv": block(f"{name}_dc{q}", (w - .06, .12, .45), (w / 2, q * .10, lo + .58), bk, D, .04)
        s0 = (k["wt"] - k["cowl"]); G = slab(f"{name}_dg{q}", [(k["cowl"] + .40 - d0, belt), (k["wt"] + .28 - d0, zr - .16), (w - .02, zr - .16), (w, belt)], -.02, .02, gl, D, 0, 1, lambda x, y, z: (x, y - q * (z - belt) * tum - q * .05, z)); C["glass"]["driver" if q < 0 else "passenger"] = G
        mx = k["cowl"] + .62 - d0; block(f"{name}_ms{q}", (.12, .30, .10), (mx, q * .20, belt + .12), bk, D, .03); block(f"{name}_mb{q}", (.26, .56, .42 if kind != "suv" else .58), (mx, q * .50, belt + .30), pt if kind != "suv" else bk, D, .10, 5); block(f"{name}_mg{q}", (.02, .44, .30 if kind != "suv" else .44), (mx + .135, q * .50, belt + .30), chrome(), D, .008)
        # wheels: turn (steer) and roll (spin)
        for fr, x in (("f", k["wf"]), ("r", k["wr"])):
            st = empty(f"{name}_st{fr}{q}", (x, q * (H - .33), r), g); sp = empty(f"{name}_sp{fr}{q}", (0, 0, 0), st); C["spin"].append(sp); fr == "f" and C["steer"].append(st); o = q * .30; ry = (rad(90), 0, 0)
            E.cyl(f"{name}_ty", r, .60, (0, 0, 0), rubber(), sp, rot=ry, seg=56, bevel=.11); mi = kind == "sedan" and q < 0 and fr == "r"      # that one lost its cap
            if mi:
                E.cyl(f"{name}_rim", r * .60, .06, (0, o, 0), pmat("p7_steelrim", "#3B3632", .6, .05, metallic=.3), sp, rot=ry, seg=40, bevel=.02); E.cyl(f"{name}_hub", r * .20, .12, (0, o + q * .03, 0), dull(), sp, rot=ry, seg=24, bevel=.03)
                for i in range(5): a = 2 * math.pi * i / 5; E.cyl(f"{name}_nut", .055, .08, (r * .34 * math.cos(a), o + q * .05, r * .34 * math.sin(a)), dull(), sp, rot=ry, seg=8); E.cyl(f"{name}_hole", .07, .03, (r * .48 * math.cos(a + .6), o + q * .025, r * .48 * math.sin(a + .6)), bk, sp, rot=ry, seg=16)
            else:
                rm = chrome() if kind == "red" else dull() if kind == "sedan" else pmat("p7_rim_suv", "#A7ABB2", .28, .3, metallic=.75); E.cyl(f"{name}_dish", r * .66, .05, (0, o, 0), bk if kind != "red" else pmat("p7_whitewall", "#E9E4D8", .5, .1), sp, rot=ry, seg=44, bevel=.02); ring(f"{name}_lip", r * .62, .045, rm, sp, (0, o + q * .03, 0), ry); E.cyl(f"{name}_cap", r * (.20 if kind != "red" else .36), .12, (0, o + q * .04, 0), rm, sp, rot=ry, seg=30, bevel=.04)
                if kind != "red":
                    for i in range(5 if kind == "suv" else 8): a = 2 * math.pi * i / (5 if kind == "suv" else 8); m_ = block(f"{name}_spoke", (r * .50, .07, .20 if kind == "suv" else .10), (r * .36 * math.cos(a), o + q * .03, -r * .36 * math.sin(a)), rm, sp, .025, 3); m_.rotation_euler = (0, a, 0)
                else:
                    for i in range(6): a = 2 * math.pi * i / 6; E.cyl(f"{name}_dot", .05, .04, (r * .50 * math.cos(a), o + q * .035, r * .50 * math.sin(a)), rm, sp, rot=ry, seg=14)
    # roof, screens
    zr = k["roof"]; Wr = H - .05; cr = lambda x, y, z: (x, y * (1 - (zr - belt) * tum / H), z + (.10 if kind != "red" else .20) * (1 - (y / Wr) ** 2)); rp = [(k["wt"] - .04, zr - .20), (k["wt"] + .10, zr - .02, .2), ((k["wt"] + k["re"]) / 2, zr + (.05 if kind != "red" else .16), 3), (k["re"] - .10, zr - .02, .2), (k["re"] + .06, zr - .20)]
    slab(name + "_roof", fillet(rp, .05), -Wr, Wr, pt if kind != "suv" else bk, b, .08, 4, cr, 14); B_("lining", (k["re"] - k["wt"] - .2, W - 1.0, .03), ((k["wt"] + k["re"]) / 2, 0, zr - .21), inn, .005)
    hb, ht = H - .24, H - .24 - (zr - belt) * tum
    for n, xb, xt_, m in (("ws", k["cowl"] + .22, k["wt"] + .12, gl), ("rs", k["rg"] - .05, k["re"] - .06, gl)): C["glass"][n] = SK._mesh(f"{name}_{n}", [(xb, -hb, belt - .03), (xb, hb, belt - .03), (xt_, ht, zr - .14), (xt_, -ht, zr - .14)], [(0, 1, 2, 3)], m, b)
    for y in (-.9, .75): o = B_("wiper", (.05, 1.25, .05), (k["cowl"] + .16, y, belt + .05), bk, .015); o.rotation_euler.x = rad(4)
    # bumpers: the outer skin of all lies in one height so that they really meet
    bz = k["bz"]; bh = .46 if kind != "suv" else .62; xb = X + .02; C["front"], C["rear"] = -(X + .16), X + .16
    for s, n in ((-1, "bf"), (1, "br")):
        P = [(s * (X - .22), bz - bh / 2), (s * (X + .16), bz - bh / 2, .10), (s * (X + .16), bz + bh / 2, .10), (s * (X - .22), bz + bh / 2)]; C[n] = slab(f"{name}_{n}", fillet(P, .03), -H - .03, H + .03, tr if kind != "suv" else bk, b, .07, 4, lambda x, y, z: (bow(x, y), y, z), 16)
        if kind != "suv":
            for u, v in ((-H * .82, -.64), (.64, H * .82)): slab(f"{name}_{n}s", [(s * (X + .10), bz - .06), (s * (X + .175), bz - .06), (s * (X + .175), bz + .06), (s * (X + .10), bz + .06)], u, v, bk if kind == "sedan" else chrome(), b, .02, 3, lambda x, y, z: (bow(x, y), y, z), 12)
        else: B_("skid", (.12, 2.4, .20), (s * (X + .10), 0, bz - .38), chrome(), .04)
    word = {"sedan": "LEO 168", "red": "MAMA 1", "suv": "360 CAM"}[kind]
    for s in (-1, 1):
        zp = bz + (.02 if s < 0 else .02); q = quad(f"{name}_plate", 1.05, .36, (s * (X + .172), 0, zp), PL.sign_mat("plate7_" + kind, word, 760, 260, (232, 230, 220), (28, 36, 70), .22, "arialbd.ttf"), b, -90 if s < 0 else 90); B_("platef", (.03, 1.13, .43), (s * (X + .150), 0, zp), bk, .01)
    # lamps
    M = C["M"]; M["head"] = own_glow(name + "_head", "#FFE9BE" if kind != "suv" else "#EAF3FF", 1.0, "#F2E6C8"); M["brake"] = own_glow(name + "_brake", "#FF0E05", .25, "#A00A08"); M["ind"] = own_glow(name + "_ind", "#FF8A10", .05, "#C9781C"); zl = {"sedan": 1.52, "red": 1.55, "suv": 2.30}[kind]
    for q in (-1, 1):
        if kind == "sedan": x = -X + .02; B_("hlb", (.10, 1.02, .50), (x, q * 1.62, zl), bk, .05); B_("hl", (.10, .86, .36), (x - .03, q * 1.62, zl), M["head"], .06); B_("ind", (.10, .18, .36), (x + .04, q * 2.11, zl), M["ind"], .04); B_("tlb", (.10, 1.12, .52), (X - .02, q * 1.55, zl + .02), bk, .05); B_("tl", (.10, .66, .38), (X + .02, q * 1.70, zl + .02), M["brake"], .05); B_("rl", (.10, .26, .38), (X + .02, q * 1.20, zl + .02), pmat("p7_revlamp", "#C9C6BC", .3, .3), .04); B_("indr", (.11, .10, .38), (X, q * 2.07, zl + .02), M["ind"], .03)
        if kind == "red":
            x = -X + .10; E.cyl(f"{name}_hr", .40, .16, (x - .02, q * 1.42, zl), chrome(), b, rot=(0, rad(90), 0), seg=44, bevel=.05); s = E.sphere(f"{name}_hl", .32, (x - .09, q * 1.42, zl), M["head"], b, seg=36); s.scale = (.42, 1, 1); B_("ind", (.12, .34, .15), (x - .02, q * 1.42, zl - .52 + .02), M["ind"], .06) if False else None; E.cyl(f"{name}_tr", .30, .12, (X - .10, q * 1.50, zl), chrome(), b, rot=(0, rad(90), 0), seg=36, bevel=.04); s = E.sphere(f"{name}_tl", .24, (X - .05, q * 1.50, zl), M["brake"], b, seg=30); s.scale = (.45, 1, 1); s = E.sphere(f"{name}_ind", .12, (x + .02, q * 1.90, zl + .02), M["ind"], b, seg=20); s.scale = (.6, 1, 1)
        if kind == "suv": x = -X; B_("hlb", (.14, 1.22, .74), (x + .02, q * 1.72, zl), bk, .08); [B_("hl", (.12, .46, .46), (x - .04, q * (1.72 + e), zl + .06), M["head"], .10) for e in (-.27, .27)]; B_("ind", (.12, 1.04, .09), (x - .04, q * 1.72, zl - .29), M["ind"], .03); B_("tlb", (.12, .52, 1.30), (X - .01, q * 2.05, zl + .1), bk, .05); B_("tl", (.12, .38, 1.12), (X + .03, q * 2.05, zl + .1), M["brake"], .07)
        o = lamp(f"{name}_beam{q}", "SPOT", (-X - .3, q * 1.6, zl), 0, (1, .90, .72) if kind != "suv" else (.88, .94, 1), .25, (-X - 9, q * 1.7, -.2), 62, b); C["lamps"].append(("head", o, 420 if kind != "sedan" else 210)); o = lamp(f"{name}_bl{q}", "POINT", (X + .7, q * 1.6, zl), 0, (1, .06, .03), .25, parent=b); C["lamps"].append(("brake", o, 34))
    # face of each car
    if kind == "sedan":
        B_("grb", (.10, 2.10, .46), (-X + .02, 0, zl), bk, .04); [B_("grs", (.10, 2.0, .045), (-X - .03, 0, zl + z), dull(), .015) for z in (-.13, 0, .13)]; pr = pmat("p7_primer", "#59524C", .92, 0, bump=.2, bscale=14); ru = pmat("p7_rust", "#5E3E2C", .92, 0, bump=.4, bscale=12)
        patch(name + "_p1", -.55, 1.52, 1.0, .62, -H, -1, pr, b, 3); patch(name + "_p2", 4.75, 1.86, .8, .42, -H, -1, pr, b, 5) if False else None; patch(name + "_p3", 1.95, 1.02, .62, .24, -H, -1, ru, b, 8); patch(name + "_p4", 2.2, 1.5, .85, .5, H, 1, pr, b, 9)
        for i, (x0, z0, x1, z1) in enumerate(((1.4, 1.62, 2.35, 1.70), (1.55, 1.50, 2.10, 1.545))): stroke(f"{name}_scr{i}", [(x0, -H - .002, z0), ((x0 + x1) / 2, -H - .002, (z0 + z1) / 2 + .02), (x1, -H - .002, z1)], .011, pr, b)
        dent(T_, 4.72, 1.62, -1, .52, .20); PA.tube(name + "_aerial", [(-2.3, 1.85, 2.2), (-2.25, 1.86, 3.0), (-2.05, 1.86, 4.3)], [.022, .018, .012], dull(), b, 12, 8); E.cyl(name + "_exh", .10, .5, (X - .1, 1.3, .50), dull(), b, rot=(0, rad(90), 0), seg=18, bevel=.02)
    if kind == "red":
        for z, w in ((1.42, 1.2), (1.58, 1.3), (1.74, 1.2)): B_("grs", (.10, w, .07), (-X - .02, 0, z), chrome(), .03)
        stroke(name + "_bead", [(-X + .42, 0, k["hood"] + .06), (-X + 1.2, 0, 2.21), (k["cowl"] - .5, 0, 2.38)], .035, chrome(), b)
        for q in (-1, 1): slab(f"{name}_side{q}", fillet([(k["wf"] + ra + .12, 1.36), (k["wr"] - ra - .12, 1.36), (k["wr"] - ra - .12, 1.44), (k["wf"] + ra + .12, 1.44)], .03), q * (H - .02), q * (H + .05), chrome(), b, .02)
    if kind == "suv":
        B_("grb", (.12, 2.0, .80), (-X, 0, zl), bk, .08); [B_("grs", (.10, .10, .70), (-X - .05, y, zl), chrome(), .03) for y in (-.75, -.45, -.15, .15, .45, .75)]
        for x in (k["wf"], k["wr"]):
            for q in (-1, 1): a = [(x + (ra + .02) * math.cos(t), z) for t, z in [(rad(-14 + 208 * i / 40), r + (ra + .02) * math.sin(rad(-14 + 208 * i / 40))) for i in range(41)]]; o = [(x + (ra + .24) * math.cos(t), r + (ra + .24) * math.sin(t)) for t in [rad(-14 + 208 * i / 40) for i in range(41)]]; slab(f"{name}_flare", a + o[::-1], q * (H - .10), q * (H + .07), bk, b, .04)
        cm = own_glow(name + "_lens", "#36C8FF", 1.6, "#123A55"); C["M"]["lens"] = cm      # the eight camera pods
        for i, (p, d) in enumerate((((-X - .10, 0, 2.86), (-1, 0, 0)), ((-1.35, -1.75, zr + .16), (-1, -.7, 0)), ((-1.35, 1.75, zr + .16), (-1, .7, 0)), ((5.0, -1.75, zr + .12), (.8, -1, 0)), ((5.0, 1.75, zr + .12), (.8, 1, 0)), ((-2.0, -H - .92, belt + .42), (-.5, -1, 0)), ((-2.0, H + .92, belt + .42), (-.5, 1, 0)), ((X + .06, 0, 3.3), (1, 0, 0)))):
            e = empty(f"{name}_cam{i}", p, b); e.rotation_euler = Vector(d).to_track_quat("Y", "Z").to_euler(); block(f"{name}_cb", (.44, .34, .36), (0, 0, 0), bk, e, .10, 4); E.cyl(f"{name}_cr", .15, .10, (0, .18, 0), chrome(), e, rot=(rad(90), 0, 0), seg=26, bevel=.02); E.cyl(f"{name}_cl", .105, .06, (0, .22, 0), cm, e, rot=(rad(90), 0, 0), seg=24, bevel=.02)
    # inside
    z0, sx = k["seat"], k["sx"]; C["seat"] = z0; dx = k["cowl"] + .62; B_("dash", (.80, W - .55, .60), (dx - .05, 0, belt - .18), pmat("p7_dash_" + kind, "#2B2D33", .55, .15), .14, 5); lay = [(sx, q * 1.12) for q in (-1, 1)]
    for x, y in lay: B_("fs", (1.35, 1.55, .40), (x, y, z0 - .20), se, .14, 5); B_("fb", (.36, 1.55, 1.75), (x + 1.08, y, z0 + .85), se, .15, 5, rot=(0, rad(10), 0)); B_("fh", (.28, .82, .50), (x + 1.40, y, z0 + 2.00), se, .12, 5); [E.cyl(f"{name}_hp", .035, .3, (x + 1.30, y + e, z0 + 1.72), dull(), b, seg=10) for e in (-.2, .2)]
    B_("bench", (1.2, W - .9, .38), (xt - .55, 0, z0 - .12), se, .14, 5); B_("bback", (.36, W - .9, 1.6), (xt + .05, 0, z0 + .75), se, .14, 5, rot=(0, rad(9), 0)); B_("fire", (.10, W - .4, belt - lo), (k["cowl"] + .22, 0, (belt + lo) / 2), bk, .01); B_("cons", (2.0, .55, .5), (sx - .2, 0, z0 - .12), inn, .1)
    wh = C["wheel"] = empty(name + "_wheel", (sx - 1.42, -1.12, z0 + 1.20), b); wh.rotation_euler = (0, rad(-68), 0); wh.rotation_mode = "XYZ"; t = C["wheel_turn"] = empty(name + "_wheelt", (0, 0, 0), wh); wm = pmat("p7_wheel", "#24262B", .42, .25); ring(name + "_rimw", .50, .065, wm, t); E.cyl(name + "_hubw", .17, .10, (0, 0, 0), wm, t, seg=28, bevel=.04); [block(f"{name}_spw", (.42, .11, .05), (.26 * math.cos(a), .26 * math.sin(a), 0), wm, t, .02, 3, rot=(0, 0, a)) for a in (rad(90), rad(-90), rad(180))]; E.cyl(name + "_col", .07, .75, (0, 0, -.38), wm, wh, seg=14)
    C["wheel_at"] = dict(z=z0 + 1.20, dist=1.42, half=.50); lamp(name + "_dome", "AREA", ((k["wt"] + k["re"]) / 2, 0, zr - .3), {"suv": 42, "sedan": 26, "red": 14}[kind], (1, .86, .70), 1.4, (sx, 0, 0), parent=b)
    if kind == "suv": C["screen"] = _screen(name, b, (dx + .30, .20, belt + .60), 44)
    head(C, True); return C


def _paint_sensor(d, W, H, im):
    d.rounded_rectangle([0, 0, W, H], 40, fill=(8, 18, 34)); d.rounded_rectangle([10, 10, W - 10, H - 10], 36, outline=(60, 190, 240), width=8)
    for i in range(1, 8): d.line([(W * i / 8, H * .27), (W * i / 8, H * .95)], fill=(16, 40, 66), width=3); y = H * (.27 + .68 * i / 8); d.line([(W * .03, y), (W * .97, y)], fill=(16, 40, 66), width=3)
    F = P5._fit(d, "360° SENSOR", "arialbd.ttf", W * .86, H * .135); P5._mid(d, W / 2, H * .145, "360° SENSOR", F, (120, 232, 255)); x, y, a, b = W / 2, H * .62, W * .125, H * .20      # the car from above, nose to the left
    a, b = H * .24, H * .115; d.rounded_rectangle([x - a, y - b, x + a, y + b], 34, fill=(236, 240, 244)); d.rounded_rectangle([x - a * .48, y - b * .80, x - a * .18, y + b * .80], 10, fill=(40, 60, 84)); d.rounded_rectangle([x + a * .55, y - b * .75, x + a * .76, y + b * .75], 8, fill=(40, 60, 84)); [d.ellipse([x - a * .98, y + s * b * .66 - 9, x - a * .84, y + s * b * .66 + 9], fill=(255, 220, 130)) for s in (-1, 1)]


def _screen(name, parent, loc, turn):
    """tablet on the dashboard, front towards the seats (+x), turned by `turn` degrees to the passenger side"""
    g = empty(name + "_screen", loc, parent); g.rotation_euler = (0, 0, rad(90 + turn)); w, h = 2.05, 1.50; block(name + "_scb", (w + .16, .12, h + .16), (0, .07, 0), black(), g, .06); block(name + "_scf", (.3, .12, .7), (0, .14, -.8), black(), g, .03); quad(name + "_scq", w, h, (0, -.002, 0), P5._pic(P5.art("sensor", w, h, _paint_sensor, px=1300), 1.0, .3), g); ms = []
    for i in range(3):
        m = own_glow(f"{name}_arc{i}", "#FF2A18", .4, "#5A0C08"); ms.append(m)
        for q, (cx, cz) in ((0, (.42, 0)), (180, (-.42, 0)), (62, (.24, .14)), (118, (-.24, .14)), (242, (-.24, -.14)), (298, (.24, -.14))): R_ = .15 + .115 * i; sp = 38 if q in (0, 180) else 22; o = stroke(f"{name}_arc", [(cx + R_ * math.cos(rad(q + a)), -.018, -.18 + cz + R_ * math.sin(rad(q + a))) for a in np.linspace(-sp, sp, 14)], .024, m, g)
    l = lamp(name + "_scl", "AREA", (0, -.25, 0), 16, (.35, .75, 1), 1.2, None, parent=g); l.rotation_euler = (rad(90), 0, 0); l2 = lamp(name + "_scr", "POINT", (0, -.5, -.1), 0, (1, .10, .05), .5, parent=g); return dict(obj=g, arcs=ms, lamps=[l, l2])


def sensor(C, t, rate=5.2):
    """red arcs run outwards, `rate` beeps a second; the red light on the driver's face goes with them"""
    p = (t * rate) % 1; [_e(m, .12 + 2.4 * max(0, 1 - abs((p * 1.5 - i * .30) - .25) / .34)) for i, m in enumerate(C["screen"]["arcs"])]; C["screen"]["lamps"][1].data.energy = 15 * max(0, math.sin(math.pi * min(1, p * 1.4))) ** 2


# ---------------------------------------------------------------- moving parts
def roll(C, dist, steer=None):
    """wheels for a way driven FORWARD (backwards = smaller number), steer in degrees, + = to the driver's side (-y)"""
    for s in C["spin"]: s.rotation_euler.y = -dist / C["k"]["r"]
    if steer is not None:
        for s in C["steer"]: s.rotation_euler.z = rad(steer)
        C["wheel_turn"].rotation_euler.z = rad(steer * 2.2)
    C["state"].update(roll=dist)
def door(C, deg, side="driver"): d = C["doors"][side]; d.rotation_euler.z = rad(d["q"] * max(0, min(78, deg)))
def window(C, down, side="driver"): g = C["glass"][side]; g.location.z = -down * (C["k"]["roof"] - C["k"]["belt"] - .10); g.hide_render = g.hide_viewport = down > .97
def brake(C, v): _e(C["M"]["brake"], .25 + 1.0 * v); [setattr(o.data, "energy", e * v) for n, o, e in C["lamps"] if n == "brake"]
def head(C, on=1.): on = float(on); _e(C["M"]["head"], .25 + (.75 if C["kind"] != "sedan" else .45) * on); [setattr(o.data, "energy", e * on) for n, o, e in C["lamps"] if n == "head"]
def bump(C, t, a=1., push=1):
    """t = seconds after the tap: the body nods and rocks on its springs; push +1 = pushed towards its tail (red car), -1 towards its nose (sedan)"""
    k = 0. if t <= 0 else math.exp(-t / .26) * math.sin(t * 15) * min(1, t / .02); b = C["body"]; b.location.x = push * .10 * a * k; b.rotation_euler.y = rad(-push * 1.9 * a * k); b.location.z = .055 * a * abs(k)
def blink(C, t):
    """alarm chirp: two quick flashes from t = 0 (0-.13 s, .26-.39 s), lamps too"""
    on = 1. if 0 <= t < .13 or .26 <= t < .39 else 0.; _e(C["M"]["ind"], .05 + 5 * on); _e(C["M"]["head"], .6 + 1.8 * on); return on
def ride(C, f):
    """a seated figure goes with the car from now on (keeps its place)"""
    bpy.context.view_layer.update(); M_ = f.root.matrix_world.copy(); f.root.parent = C["body"]; f.root.matrix_parent_inverse = Matrix(); bpy.context.view_layer.update(); f.root.matrix_world = M_
def place(C, x, y, rot): C["obj"].location = (x, y, ROAD); C["obj"].rotation_euler.z = rad(rot)
def at(C, x, y, z=0.): return V(*C["obj"].location) + Matrix.Rotation(C["obj"].rotation_euler.z, 3, "Z") @ V(x, y, z)
def seat(C, what="drive"):
    """mark for act_kit.place in the car as it stands now. drive = at the wheel; back = turned to the passenger, looking backwards; out = turned to the driver's window"""
    x, y, r = dict(drive=(0, -1.12, -90), back=(.02, -.98, -152), out=(-.42, -.62, 0))[what]; p = at(C, C["k"]["sx"] + x, y); return dict(pos=(p.x, p.y, ROAD), rot=(r + math.degrees(C["obj"].rotation_euler.z) + 180) % 360 - 180, seated=True, seat=ROAD + C["seat"])


def key(i, *things):
    """keys for frame i: cars (all moving parts, lamps), objects, or dicts/lists of them"""
    for c in things:
        if isinstance(c, dict) and "spin" in c:
            key(i, c["obj"], c["body"], *c["spin"], *c["steer"], c["wheel_turn"], *c["doors"].values(), c["glass"]["driver"], c["glass"]["passenger"], *[o for _, o, _ in c["lamps"]], *c["M"].values()); "screen" in c and key(i, *c["screen"]["arcs"], *c["screen"]["lamps"])
        elif isinstance(c, dict): key(i, *c.values())
        elif isinstance(c, (list, tuple)): key(i, *c)
        elif isinstance(c, bpy.types.Material): b = c.node_tree.nodes["Principled BSDF"].inputs; b["Emission Strength"].keyframe_insert("default_value", frame=i); b["Alpha"].keyframe_insert("default_value", frame=i)
        elif isinstance(c, bpy.types.Object): [c.keyframe_insert(p, frame=i) for p in ("location", "rotation_euler", "scale", "hide_render")]; c.type == "LIGHT" and c.data.keyframe_insert("energy", frame=i)


# ---------------------------------------------------------------- the street
RED = (9.70, KERB - .34 - 2.10); GAP = .377; SED = (RED[0] - 4.475 - .37 - 5.675, KERB - .32 - 2.25); SUV = (-26.4, KERB - 4.75, 21.0); _PATH = None
def _path(n=600, D=5.55, R_=8.3, straight=1.2):
    """drives OUT of the space along the wheels' own circle (rear axle without side slip); read backwards it is the way in"""
    wb, xr = KIND["sedan"]["wr"] - KIND["sedan"]["wf"], KIND["sedan"]["wr"]
    def go(th):
        a = th * R_ * 1.16; Ls = 2 * a + straight; x, y, h, s = SED[0] + xr, SED[1], 0., 0.; out = []; ds = Ls / n
        for i in range(n + 1):
            out.append((s, x, y, h)); u = s / a; k = 0
            for m, sg in ((0, 1), (1, -1)):
                v = u - m
                if 0 <= v < 1: k = sg * min(1, v / .16, (1 - v) / .16)
            hm = h + k / R_ * ds / 2; x -= math.cos(hm) * ds; y -= math.sin(hm) * ds; h += k / R_ * ds; s += ds; out[-1] = (*out[-1], math.degrees(math.atan(wb * k / R_)))
        return out
    lo, hi = .2, 1.3
    for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if SED[1] - go(m)[-1][2] < D else (lo, m)
    return go(lo)


def park_path(t):
    """t 0 = beside the SUV on the road, 1 = in the space, dead parallel. -> dict(x, y, rot, steer, dist)"""
    global _PATH; _PATH = _PATH or _path(); P = np.array(_PATH); s = P[-1, 0] * (1 - max(0, min(1, t))); s_, x, y, h, st = [float(np.interp(s, P[:, 0], P[:, i])) for i in range(5)]; xr = KIND["sedan"]["wr"]; return dict(x=x - xr * math.cos(h), y=y - xr * math.sin(h), rot=math.degrees(h), steer=st, dist=s)
def park_at(S, t): p = park_path(t); place(S["sedan"], p["x"], p["y"], p["rot"]); roll(S["sedan"], p["dist"], p["steer"]); return p
def nudge(S, u): p = park_at(S, 1); S["sedan"]["obj"].location.x += GAP * u; roll(S["sedan"], -GAP * u, 0)      # u 1 = the bumpers touch


def _soft(m):
    """thick in the middle, fading out towards the outline"""
    N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = .5; q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs[1].default_value = .25; q.inputs[2].default_value = .92; q.inputs[3].default_value = .78; q.inputs[4].default_value = 0.; L.new(w.outputs["Facing"], q.inputs[0]); L.new(q.outputs[0], b.inputs["Alpha"]); b.inputs["Emission Color"].default_value = (.62, .64, .72, 1); b.inputs["Emission Strength"].default_value = .22; m.cycles.emission_sampling = "NONE"


def smoke(S, n=14):
    """tyre smoke behind the wheels, smoke_at(S, t) t 0..1"""
    m = pmat("p7_smoke", "#D5D3D6", .95, 0, sss=.1); _soft(m); r = random.Random(4); S["smoke"] = []
    for i in range(n): o = PL.balls(f"p7_smoke{i}", [((r.uniform(-.5, .5), r.uniform(-.35, .35), r.uniform(-.1, .4)), r.uniform(.38, .62)) for _ in range(7)], m, None, (0, 0, 0), voxel=.07, smooth=9); o.scale = (0,) * 3; o.visible_shadow = False; S["smoke"].append(o)
    return S["smoke"]
def smoke_at(S, t, at_=None):
    c = S["sedan"]
    for i, o in enumerate(S["smoke"]):
        u = (t - .034 * i) / .55; s = 0 if not 0 < u < 1 else math.sin(math.pi * min(1, u * 1.15) ** .6) if u * 1.15 < 1 else 0; q = -1 if i % 3 else 1; pz = park_path(min(1, .30 + .050 * i)); h = rad(pz["rot"]); w = (KIND["sedan"]["wf" if i % 2 else "wr"], q * 2.3); o.location = (pz["x"] + w[0] * math.cos(h) - w[1] * math.sin(h), pz["y"] + w[0] * math.sin(h) + w[1] * math.cos(h), ROAD + .35 + .9 * max(0, u)); o.scale = (max(.001, s * 1.15),) * 3; o.hide_render = s <= .01; o.rotation_euler.z = i * 1.3 + u


def street(sign="Golden Lantern", sedan=1.0, people=None):
    """the restaurant front of Episodes 4 and 5 at night, wide road, three cars. sedan = park_path time"""
    PL.night_windows(); S4 = SK.restaurant(mood="evening", focus=(2, -10), lantern_lights=2); PL.front_door(S4); X_ = PL.outside(S4, sign); S = dict(mood="street7", marks={}, cams={}, spots={}, walls={}, groups={n: bpy.data.objects[n] for n in ("post1", "post2", "post3", "post4", "hyd", "plant0", "plant1")}, size=(-99, 99, -99, 99, 99), shell=[], rest=S4, out=X_)
    g = X_["obj"]; pv = bpy.data.objects["sidewalk"].data.materials[0]; ks = pmat("kerb", "#A89B8C"); asp = pmat("asphalt", "#34343C")      # the street goes on to both sides
    for s in (-1, 1):
        x = s * 62; block("road_x", (54, 13.4, .3), (x, FY - 14.3, -.58), asp, g, 0); [block("walk_x", (54, w, .4), (x, y, -.22), pv, g, 0) for y, w in ((FY - 3.6, 7.3), (FY - 23.4, 5))]; [block("kerb_x", (54, .42, .46), (x, y, -.24), ks, g, .05) for y in (FY - 7.45, FY - 21.0)]; [block("lane_x", (2.0, .20, .02), (s * (36.9 + 4.1 * i), FY - 14.3, -.425), pmat("lane", "#D8C68C", .7, 0), g, .004) for i in range(8)]
    x = 26.1
    for i, (w, h) in enumerate(((10, 12), (12, 15.5), (11, 13))): PL.building(f"nbRx{i}", x, x + w - .05, h, FY + .1, g, i + 1, 60 + i); x += w
    x = -37.1
    for i, (w, h) in enumerate(((11, 12.5), (12, 16))): PL.building(f"nbLx{i}", x - w, x - .05, h, FY + .1, g, i + 3, 70 + i); x -= w
    for s in (-1, 1): e = PL.building(f"nbE{s}", -13, 13, 14.5, 0, g, 1 if s < 0 else 2, 80 + s); e.location = (s * 62, FY - 14, 0); e.rotation_euler.z = rad(90 * -s)
    PL.lamp_post("post5", -29.5, FY - 6.7, g); PL.lamp_post("post6", 22, FY - 6.7, g)
    S["groups"]["far"] = [o for o in bpy.data.objects if o.name.startswith("far") and len(o.name) == 4]; S["suv"] = car("suv", "suv", (SUV[0], SUV[1], ROAD), SUV[2]); S["red"] = car("red", "red", (*RED, ROAD)); S["sedan"] = car("sedan", "sedan", (*SED, ROAD)); brake(S["sedan"], 0); head(S["red"], 0); park_at(S, sedan)
    ln = pmat("p7_bay", "#E8E4D6", .7, 0)      # painted bays: a huge one for the SUV, a tight one for the sedan
    for x in (-32.6, SED[0] - 6.25, RED[0] - 4.63, RED[0] + 4.75): block("bay", (.22, 5.2, .02), (x, KERB - 2.72, ROAD + .008), ln, None, .004)
    for a, b_ in ((-32.6, SED[0] - 6.25), (SED[0] - 6.25, RED[0] - 4.63), (RED[0] - 4.63, RED[0] + 4.75)):
        for x, s in ((a, 1), (b_, -1)): block("bay", (.9, .22, .02), (x + s * .45, KERB - 5.21, ROAD + .008), ln, None, .004)
    # more light than in the arrest scene: warm from the shop front, cool long edge from above for the cars, both also seen as reflections in the paint
    for n, x, y, z, e, c, sz, to, gls in (("warm1", -3.5, FY - 1.2, 6.2, 520, (1, .70, .42), 5, (-3, -24, 0), 1), ("warm2", 8.5, FY - 1.2, 6.2, 520, (1, .70, .42), 5, (9, -24, 0), 1), ("cool1", -2, KERB + 1.5, 11.5, 900, (.58, .74, 1), 7, (0, -25, 0), 1), ("cool2", -24, KERB + 2, 11.5, 900, (.58, .74, 1), 7, (-24, -26, 0), 1), ("road1", 2, KERB - 15, 9, 620, (.86, .90, 1), 8, (3, -23, 1), 1), ("road2", -22, KERB - 15, 9, 620, (.86, .90, 1), 8, (-23, -25, 1), 1), ("warm3", -22, FY - 1.2, 6.0, 420, (1, .72, .46), 5, (-23, -25, 0), 1)): o = lamp("p7_" + n, "AREA", (x, y, z), e, c, sz, to); o.visible_glossy = bool(gls)
    w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.22, .28, .50, 1); w.inputs[1].default_value = .55; window(S["suv"], 1); window(S["sedan"], 1); sensor(S["suv"], .1); _marks(S); _cams(S); return S


BILL = ((-4.10, -.16, 2.80), (-30, 0, -32))      # paint bill on the front corner of the red bonnet (own space of the car)
def _marks(S):
    m = lambda n, x, y, rot, z=WALK, **k: S["marks"].__setitem__(n, dict(pos=(x, y, z), rot=rot, seated=False, **k)); s0 = park_path(0); x0, y0 = s0["x"], s0["y"]
    m("leo_walk", -24.7, -34.0, 14, ROAD); m("leo_door", x0 + 1.55, y0 - 3.75, 18, ROAD); m("mom_window", 1.75, FY + 1.75, 0, 0.); m("mom_out", -5.4, FY - 2.6, 28); m("mom_bumper", 5.6, KERB + 1.35, -4); m("leo_pave", -.9, -19.35, -72); m("mom_pave", .1, -17.15, -84); S["marks"]["gp_chair"] = dict(pos=(-1.3, -15.15, WALK), rot=-62, seated=True, seat=WALK + 1.30); m("leo_dead", -.9, -19.0, -66); m("leo_bill", 5.0, KERB + 1.35, -26); m("mom_bill", 7.9, KERB + 1.05, -34); m("leo_tray", -10.2, -18.4, -8); m("devon_tray", -12.3, -17.5, 40)


def _cams(S):
    C = S["cams"]
    def c(n, eye, at_, h, **k): e, a = V(*eye), V(*at_); C[n] = dict(eye=tuple(e), at=tuple(a), lens=36 * (e - a).length / h, **{"fst": 5, **k})
    far = ("far", "post3", "post4"); s0 = park_path(0); x0, y0 = s0["x"], s0["y"]; bx = RED[0] - 4.46; by = RED[1]
    c("s1a", (bx - 1.1, by - 7.4, .55), (bx, by - 1.2, .95), 4.3, hide=(*far, "post2")); c("s1b", (1.2, -20.6, 4.0), (1.75, FY + 1.7, 3.7), 4.4)
    c("s2a", (-27.4, -47.0, 8.6), (-25.9, -27.0, 1.6), 21.5, hide=far, key=560, fill=420, face=230); sv = S["suv"]; hd = at(sv, .4, -1.1, 4.1); e = at(sv, -.75, 4.7, 4.55); c("s2b", e, at(sv, -.98, -.4, 3.70), 6.7, hide=("suv_pass",))
    w = at(sv, -.1, -2.2, 4.0); c("s3a", at(sv, -1.6, -9.6, 4.3), w + V(0, 0, -.35), 6.0, hide=far); c("s4", at(sv, 3.0, -8.2, 4.4), w + V(.25, 0, -.25), 4.7, hide=far); c("s7b", at(sv, .6, -8.6, 4.0), w + V(0, 0, -.35), 4.8, hide=far)
    c("s3b", (x0 + 7.1, y0 - 9.2, 3.9), (x0 - .3, y0 - 3.2, 3.0), 7.6, hide=far); se = S["sedan"]
    c("s5a", (x0 + .1, y0 + 6.6, 3.3), (x0 + .95, y0 - .4, 2.75), 5.8, hide=("sedan_pass", "sedan_ws", "sedan_pb1", "sedan_gr1")); c("s5b", (-15.8, -37.4, 6.2), (-2.2, -25.0, 1.0), 15.4, hide=far, key=420, fill=320, face=200); X, Y = SED
    c("s5c", (X - 7.0, Y - 2.3, 3.7), (X + .3, Y - 1.05, 2.85), 4.5, hide=(*far, "sedan_ws")); c("s5d", (bx - 3.4, by - 6.4, 4.4), (bx + .1, by - .8, .9), 5.4, hide=far); c("s6a", (-2.4, -21.6, 4.4), (-5.6, -15.6, 3.2), 7.4); c("s6b", (4.0, -31.5, 4.4), (5.5, -19.9, 3.0), 7.6, hide=(*far, "post2")); c("s6c", (X - 1.6, Y - 9.0, 3.4), (X + .3, Y - 1.6, 2.65), 4.8, hide=far)
    c("s7a", (-13.0, -20.3, 5.0), (-.6, -16.95, 2.7), 12.6, hide=("post1", "plant0", "plant1")); c("s7c", (-7.4, -20.4, 4.2), (-.9, -19.0, 3.5), 4.7, hide=("post1",)); c("s8a", (.4, -30.5, 7.2), (6.0, -20.6, 1.55), 9.9, hide=(*far, "post2")); c("s8b", (-10.6, -25.4, 4.1), (-10.7, -18.2, 2.65), 6.2, key=120, fill=80, face=34); c("s8c", (-10.6, -24.2, 4.0), (-10.3, -18.5, 3.95), 3.1, key=105, fill=70, face=30)


def facelight(S, f, eye, e=120, side=1, up=1.2):
    """soft lamp from the camera side that lights only this figure and is blocked only by the figure itself: faces read inside cars and at night"""
    bpy.context.view_layer.update(); col = bpy.data.collections.new("p7_f_" + f.name); [col.objects.link(o) for o in f.root.children_recursive if o.type in ("MESH", "CURVE")]; h = f.head.matrix_world @ V(0, 0, f.CH + f.hh / 2); v = V(*eye) - h; v.z = 0; v.normalize(); r = V(-v.y, v.x, 0); o = lamp("p7_face_" + f.name, "AREA", h + v * 5.2 + r * 2.4 * side + V(0, 0, up), e, (1, .91, .82), 3., h); o.light_linking.receiver_collection = col; o.light_linking.blocker_collection = col; return o


def shoot(S, cam, tgt, name, figs=(), heads=None, face=None, light=True, **over):
    """like places_ep5.shoot, plus facelight on every figure in figs. Call once per scene"""
    c = S["cams"][name]; keep = c.get("hide", ()); hid = []
    for q in keep:
        if q == "far": hid += S["groups"]["far"]
        elif q.endswith("_ws"): hid.append(S[q[:-3]]["glass"]["ws"])
        elif q.endswith("_pass"): C = S[q[:-5]]; hid += [C["doors"]["passenger"]] if q.startswith("suv") else []; window(C, 1, "passenger")
        elif q.startswith("post") or q.startswith("plant") or q == "hyd":      # gone with its shadow, its lamp stays
            for o in S["groups"][q].children_recursive:
                if o.type != "LIGHT": o.hide_render = True
        else: hid.append(S["groups"].get(q) or bpy.data.objects[q])
    for g in hid:
        for o in [g, *g.children_recursive]:
            if o.type != "LIGHT": o.visible_camera = False
    bpy.context.view_layer.update(); hs = heads or [f.head.matrix_world @ V(0, -f.hd / 2, f.CH + f.hh * .5) for f in figs]; S["cams"][name] = {**c, "hide": ()}
    try: r = P5.shoot(S, cam, tgt, name, hs or None, light=light, **{**dict(key=c.get("key", 300), fill=c.get("fill", 230), rim=c.get("rim", 520)), **over})
    finally: S["cams"][name] = c
    for o, q in zip(r["light"], ((1.0, .92, .84), (.70, .80, 1.0), (.62, .76, 1.0))): o.data.color = q
    r["face"] = [facelight(S, f, over.get("eye", c["eye"]), face or c.get("face", 112)) for f in figs]; return r


# ---------------------------------------------------------------- props
def _keyshape(n, g, rot, mat, head_="round"):
    k = empty(n, (0, 0, 0), g); k.rotation_euler = (0, rad(rot), 0); ring(n + "_b", .105, .034, mat, k, (0, 0, -.17), (rad(90), 0, 0), 28); block(n + "_s", (.062, .045, .36), (0, 0, -.45), mat, k, .012, 2); [block(n + "_t", (.075, .042, .045), (.055, 0, z), mat, k, .008, 2) for z in (-.48, -.56, -.62)]; return k
def keys(name="leokeys", parent=None, loc=(0, 0, 0), col="#23252B"):
    """a ring (radius .13) with two keys and a remote; zero = middle of the ring, everything hangs down .8, thin along y. Twirl: turn g.rotation_euler.y"""
    g = empty(name, loc, parent); ring(name + "_r", .13, .022, chrome(), g, rot=(rad(90), 0, 0)); h = empty(name + "_h", (0, 0, -.11), g); _keyshape(name + "_k1", h, 20, pmat("p7_brass", "#D2A548", .28, .3, metallic=.8)); _keyshape(name + "_k2", h, -6, chrome()); f = empty(name + "_f", (0, 0, 0), h); f.rotation_euler = (0, rad(-34), 0); block(name + "_fb", (.24, .10, .40), (0, 0, -.34), pmat("p7_fob" + col, col, .45, .3), f, .05); [block(name + "_fd", (.11, .03, .07), (0, -.05, z), pmat("p7_fobk", "#C93A2C" if z > -.33 else "#C9CCD0", .4, .2), f, .015) for z in (-.27, -.40)]; return dict(obj=g, hang=h)
def lanyard(f, A, name="lany"):
    """spare keys on a red band round Mom's neck; follows her chest. Returns the keys (swing: ["hang"].rotation_euler)"""
    A.upd(); m = A.M(f); T = f.torso; P = np.concatenate([np.array([T.matrix_world.inverted() @ (o.matrix_world @ v.co) for v in o.data.vertices]) for o in f.root.children_recursive if o.type == "MESH" and ("_torso_m" in o.name or "apron" in o.name.lower() or "_bib" in o.name)] or [np.array([[0, -m.fr, 0]])]); top = float(P[:, 2].max()); fr = lambda x, z: float(min([p[1] for p in P if abs(p[0] - x) < .14 and abs(p[2] - z) < .14] or [-m.fr])) - .035
    zb = top - .92; L_ = [(-.40, .10, top + .05), (-.43, -.12, top + .06)] + [(-.42 * (1 - u), fr(-.42 * (1 - u), top - .06 - (top - .06 - zb) * u), top - .06 - (top - .06 - zb) * u) for u in np.linspace(0, 1, 9)]; R_ = [(-x, y, z) for x, y, z in L_[:-1]][::-1]; o = stroke(name + "_band", L_ + R_, .042, pmat("p7_band", "#F2C230", .55, .1), T); k = keys(name + "_keys", T, (0, fr(0, zb) - .05, zb - .10), "#B3161C"); return dict(k, band=o)
def folding_chair(name="gpchair", loc=(0, 0, 0), rot=0, parent=None):
    """seat top 1.30 above the ground, front -Y, 1.9 wide"""
    g = empty(name, loc, parent); g.rotation_euler.z = rad(rot); m = chrome(); c = pmat("p7_canvas", "#2F6B4F", .7, .05, bump=.1, bscale=16); w = .95
    for q in (-1, 1): PA.tube(f"{name}_a{q}", [(q * w, -.72, .04), (q * w, .62, 1.30), (q * w, .80, 2.0), (q * w, .92, 2.75)], [.05] * 4, m, g, 40, 12); PA.tube(f"{name}_b{q}", [(q * (w - .11), .86, .04), (q * (w - .11), .1, .72), (q * (w - .11), -.62, 1.27)], [.05] * 3, m, g, 30, 12); [E.sphere(f"{name}_f", .075, (q * x, y, .06), black(), g, seg=16) for x, y in ((w, -.74), (w - .11, .88))]
    for y, z, x in ((-.55, .20, w), (.72, .22, w - .11), (.90, 2.72, w)): E.cyl(name + "_c", .045, 2 * x, (0, y, z), m, g, rot=(0, rad(90), 0), seg=14)
    block(name + "_seat", (1.84, 1.40, .10), (0, -.02, 1.25), c, g, .045); block(name + "_back", (1.84, .10, .80), (0, .83, 2.22), c, g, .045, rot=(rad(-9), 0, 0)); return g
def _paper(name, w, h, fn, parent, loc, thick=.02, e=.22, *key_): g = empty(name, loc, parent); block(name + "_b", (w, thick, h), (0, thick / 2 + .002, 0), pmat("p7_paper", "#EDEAE0", .8, 0), g, .004, 2); quad(name + "_q", w - .01, h - .01, (0, -.004, 0), P5._pic(P5.art(name, w, h, fn, *key_, px=1200), e, .8), g); return g
def napkin(name="napkin", parent=None, loc=(0, 0, 0)):
    """2.10 x 1.30, front -Y, zero in the middle"""
    def f(d, W, H, im):
        im.paste((250, 248, 240), (0, 0, W, H)); [d.rounded_rectangle([a, a, W - a, H - a], 20, outline=(222, 214, 200), width=5) for a in (26, 44)]; F = P5._fit(d, "9.5 / 10", "segoeprb.ttf", W * .80, H * .60); b = d.textbbox((0, 0), "9.5 / 10", font=F); d.text((W / 2 - (b[0] + b[2]) / 2, H * .45 - (b[1] + b[3]) / 2), "9.5 / 10", font=F, fill=(160, 14, 14), stroke_width=11, stroke_fill=(160, 14, 14)); d.line([(W * .14, H * .80), (W * .5, H * .775), (W * .87, H * .79)], fill=(176, 22, 20), width=16)
    return _paper(name, 2.10, 1.30, f, parent, loc, e=.10)
def bill(name="bill", parent=None, loc=(0, 0, 0)):
    """1.35 x 1.75, front -Y, zero in the middle"""
    def f(d, W, H, im):
        im.paste((250, 249, 243), (0, 0, W, H)); d.rectangle([0, 0, W, H * .30], fill=(186, 24, 26)); P5._mid(d, W / 2, H * .15, "PAINT", P5._fit(d, "PAINT", "ariblk.ttf", W * .84, H * .19), (255, 250, 240)); P5._mid(d, W / 2, H * .51, "$600", P5._fit(d, "$600", "ariblk.ttf", W * .88, H * .27), (24, 24, 28)); [d.rounded_rectangle([W * .10, H * y, W * x, H * (y + .028)], 8, fill=(176, 176, 176)) for y, x in ((.74, .9), (.81, .78), (.88, .60))]
    return _paper(name, 1.35, 1.75, f, parent, loc, e=.10)
def wing_tray(name="wings", parent=None, loc=(0, 0, 0)):
    """foil tray 1.90 x 1.25 x .38 with red-hot wings, zero under its middle, grips at both short ends. wing_glow(T, t)"""
    g = empty(name, loc, parent); fo = pmat("p7_foil", "#D9DBDE", .34, .1, metallic=.6, bump=.4, bscale=11); wx, wy, h = .95, .625, .38; T = dict(obj=g)
    P = lambda a, b, z: [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; vs = P(wx - .14, wy - .14, 0) + P(wx, wy, h) + P(wx + .07, wy + .07, h) + P(wx - .02, wy - .02, h - .01) + P(wx - .16, wy - .16, .03); F = [(3, 2, 1, 0)] + [(a * 4 + i, a * 4 + (i + 1) % 4, a * 4 + 4 + (i + 1) % 4, a * 4 + 4 + i) for a in range(4) for i in range(4)] + [(16, 17, 18, 19)]; o = SK._mesh(name + "_foil", vs, F, fo, g); stroke(name + "_rim", P(wx + .06, wy + .06, h), .035, fo, g, True)
    m = T["mat"] = own_glow(name + "_hot", "#FF1A04", 1.0, "#8E1406"); bone = pmat("p7_bone", "#E9DCC0", .5, .1); r = random.Random(7)
    for i in range(11): x, y = -.66 + .33 * (i % 5) + (.16 if i >= 5 else 0) * (i < 10), (-.28 if i < 5 else .22) if i < 10 else 0; z = .24 if i < 10 else .44; e = empty(f"{name}_w{i}", (x + r.uniform(-.04, .04), y, z), g); e.rotation_euler = (r.uniform(-.2, .2), r.uniform(-.3, .3), r.uniform(-1.2, 1.2)); FS.blob(f"{name}_m{i}", [(0, -.10, 0, .16, .19, .14), (0, .08, 0, .11, .17, .10), (.03, -.18, .03, .13, .11, .12)], m, e, voxel=.03); E.cyl(f"{name}_bn{i}", .038, .16, (0, .28, 0), bone, e, rot=(rad(90), 0, 0), seg=12, bevel=.012)
    T["lamp"] = lamp(name + "_l", "POINT", (0, -.1, .85), 60, (1, .10, .03), .35, parent=g); col = bpy.data.collections.new(name + "_noself"); [col.objects.link(o) for o in g.children_recursive if o.type in ("MESH", "CURVE")]; [setattr(q.light_linking, "link_state", "EXCLUDE") for q in col.collection_objects]; T["lamp"].light_linking.receiver_collection = col; wing_glow(T, 0); return T
def wing_glow(T, t, power=1.): k = power * (.80 + .20 * math.sin(t * 7.5) + .06 * math.sin(t * 19)); _e(T["mat"], .62 * k); T["lamp"].data.energy = 330 * k
def tea_cup(name="gpcup", parent=None, loc=(0, 0, 0)): g = PA.cup(name, parent, 1.0, True); g.location = loc; return g


def touch(S, A_="sedan", B_="red", detail=False):
    """smallest distance of the outlines of two cars on the ground (bodies with bumpers as real corner outlines); below 0 = they overlap"""
    def out(C):
        bpy.context.view_layer.update(); P = []
        for o in C["obj"].children_recursive:
            if o.type == "MESH" and any(q in o.name for q in ("_nose", "_tail", "_bf", "_br", "_rear", "_mb", "_dp", "_flare")): P += [o.matrix_world @ v.co for v in o.data.vertices]
        P = np.array(P)[:, :2]; return P
    from mathutils.geometry import convex_hull_2d
    H = [];
    for n in (A_, B_): P = out(S[n]); H.append(P[convex_hull_2d([tuple(p) for p in P])])
    best = -99
    for h in H:
        for i in range(len(h)):
            e = h[i] - h[i - 1]; l = np.linalg.norm(e)
            if l < 1e-6: continue
            n = np.array([e[1], -e[0]]) / l; a, b = H[0] @ n, H[1] @ n; best = max(best, a.min() - b.max(), b.min() - a.max())
    return float(best)
