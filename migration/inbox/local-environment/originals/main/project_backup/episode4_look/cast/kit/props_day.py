"""props_day.py - everyday props for the props_kit library (imported by it): laundry, clothes, timer, clock, cards, jar, cup, battery.
Moving parts are plain values you can key:  squash(basket, 0..1)   timer_set(t, minutes, ring, tap)   clock_set(c, h, m, s, bend, door)   drips(shirt, t)"""
import hashlib, math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector
import props_kit as K
from props_kit import prop, grip, body_grips, side_grips, sheet, slab, bar, boxes, lathe, pic, font, fit, rrect, pmat, block, empty, _finish, rad, black, glassy
import brick_engine as E, figure_sculpt as FS


# ------------------------------------------------------------------ cloth
def cloth(col, wet=0.0):
    n = f"kit_cloth_{col}_{wet:.1f}"; new = n not in FS._M; m = pmat(n, col, .92 - .62 * wet, .35 * wet, bump=.10 - .085 * wet, bscale=34, mottle=.05 + .05 * wet, spec=.25 + .2 * wet)
    if new and wet: m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = .22
    return m


def GREY(): import newhair; return newhair.GREY


def puff(name, P, thick, mat, parent, folds=(), res=.022, edge=None, keep=.35, loc=(0, 0, 0), rot=(0, 0, 0), bend=None):
    """soft cloth piece from an outline in the XZ plane (front -Y): rounded edge, folds = [(amplitude, x frequency, z frequency, phase)], bend(V) free shaping"""
    G = GREY(); P = np.array(P, float); lo, hi = P.min(0) - .07, P.max(0) + .07; e = min(edge or thick * .5, thick * .5); ax = [np.arange(lo[0], hi[0], res), np.arange(-thick / 2 - .05, thick / 2 + .05, res), np.arange(lo[1], hi[1], res)]; x, z = np.meshgrid(ax[0], ax[2], indexing="ij"); f = G.poly2(x, z, P)
    a = f[:, None, :] + e; b = np.abs(ax[1])[None, :, None] - (thick / 2 - e); f3 = np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - e
    V, F = G.decimate(*G.nets(f3, [q[0] for q in ax], res), keep); V = np.array(V, float)
    for A, kx, kz, ph in folds: V[:, 1] += A * np.sin(kx * V[:, 0] + kz * V[:, 2] + ph)
    if bend: V = bend(V)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], np.asarray(F).tolist()); me.update(); return _finish(name, me, mat, parent, loc, rot)


def lump(name, r, mat, parent, seed=0, loc=(0, 0, 0), rot=0, k=1.0):
    """crumpled piece of clothing: rounded heap with soft creases"""
    rs = random.Random(seed); me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); W = [(Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 1))).normalized() * rs.uniform(2.2, 5.0), rs.uniform(0, 6.28), rs.uniform(.045, .105)) for _ in range(7)]
    for v in bm.verts:
        p = v.co.copy(); d = sum(a * (1 - 2.0 * abs(math.sin(q.dot(p) + ph + .5 * math.sin(3 * p.x + ph))) ** .7) for q, ph, a in W); p = p * (1 + d * k); v.co = Vector((p.x * r[0], p.y * r[1], p.z * r[2] * (1 if p.z > 0 else .75)))
    bm.to_mesh(me); bm.free(); return _finish(name, me, mat, parent, loc, (0, 0, rad(rot)))


SOCK = [(-.115, .62), (.115, .62), (.115, .30), (.135, .20), (.30, .13), (.375, .05), (.355, -.035), (.25, -.065), (.02, -.06), (-.10, -.02), (-.135, .08), (-.115, .24)]
def _smooth(P, n=90): Q = list(P); return [tuple(q) for q in GREY().cr(np.array(Q + Q[:1], float), n)]


def _sock(name, g, col, band, loc, rot=(0, 0, 0), s=1.0, seed=0):
    e = empty(name, loc, g); e.rotation_euler = tuple(rad(v) for v in rot); e.scale = (s,) * 3; puff(f"{name}_s", _smooth(SOCK), .13, cloth(col), e, [(.012, 4, 9, seed)], .020)
    for z in (.45, .52): slab(f"{name}_b{z}", .250, .032, .150, cloth(band), e, .008, .014, (0, -.075 + .012 * math.sin(9 * z + seed), z))
    slab(f"{name}_r", .256, .058, .154, cloth(col), e, .012, .018, (0, -.077 + .012 * math.sin(5.4 + seed), .575)); return e


@prop
def socks(g, n, col="#EDEAE2", band="#B5342C", **k):
    """pair lying flat; hold by the cuffs"""
    for i in range(2): _sock(f"{n}_{i}", g, col, band, (-.20 + .30 * i, -.02 - .07 * i, .08), (-90, 0, 12 - 26 * i), 1, i)
    grip(g, (0, .54, .08), (1, 0, 0), (0, -1, 0)); grip(g, (0, .54, .08), (1, 0, 0), (0, 0, -1))


@prop
def sock(g, n, col="#EDEAE2", band="#B5342C", **k): _sock(f"{n}_0", g, col, band, (0, 0, .08)); grip(g, (0, 0, .66), (1, 0, 0), (0, 0, -1)); grip(g, (0, 0, .66), (0, 1, 0), (0, 0, -1))


def _dark(col, f): c = [max(0, min(1, q * f)) for q in K.hexc(col)]; return "#" + "".join(f"{int(max(0, 1.055 * v ** (1 / 2.4) - .055) * 255):02X}" for v in c)


@prop
def shirt(g, n, col="#F1EFE9", trim="#24407A", wet=0.0, crest=True, drip=0.0, long=True, **k):
    """school shirt hanging from the shoulders. wet = 0..1 (darker, shiny, heavier folds). drip = seconds of dripping from the right cuff, see drips()"""
    m = cloth(_dark(col, 1 - .34 * wet), wet); tm = cloth(trim, wet * .6); A1, A2 = .017 + .010 * wet, .012 + .008 * wet
    H = [(.17, 1.33), (.30, 1.31), (.49, 1.22), (.60, 1.05), (.70, .66), (.775, .30), (.585, .255), (.52, .58), (.475, .80), (.47, .45), (.485, .02), (.25, -.015)] if long else [(.17, 1.33), (.30, 1.31), (.49, 1.22), (.70, .90), (.52, .78), (.475, .84), (.47, .45), (.485, .02), (.25, -.015)]
    puff(f"{n}_b", H + [(-x, z) for x, z in H[::-1]], .115, m, g, [(A1, 13, 1.5, .4), (A2, 23, -2, 1.9), (.006, 3, 14, 0)])
    fy = lambda x, z: -.0575 + A1 * math.sin(13 * x + 1.5 * z + .4) + A2 * math.sin(23 * x - 2 * z + 1.9) + .006 * math.sin(3 * x + 14 * z)
    for s in (-1, 1): FS.plate(f"{n}_col{s}", [(s * .015, 1.235), (s * .13, 1.375), (s * .225, 1.33), (s * .165, 1.13)], -.105, .05, tm, g, .014)
    slab(f"{n}_nk", .30, .06, .09, tm, g, .02, .014, (0, -.02, 1.31)); boxes(f"{n}_pl", [(0, fy(0, z) - .004, z, .075, .018, .055) for z in np.arange(.03, 1.14, .05)], m, g, .004)
    for i, z in enumerate((.20, .42, .64, .86, 1.06)): E.cyl(f"{n}_bt{i}", .019, .014, (0, fy(0, z) - .018, z), pmat("kit_button", "#D9D4C6", .3, .3), g, rot=(rad(90), 0, 0), seg=16)
    if long:
        for s in (-1, 1): e = empty(f"{n}_cuff{s}", (s * .680, 0, .285), g); e.rotation_euler = (0, rad(-s * 13), 0); slab(f"{n}_cf{s}", .225, .085, .155, tm, e, .02, .02, (0, -.0775, -.045))
    if crest: x, z = .235, .93; yy = min(fy(x + a, z + b) for a in (-.07, 0, .07) for b in (-.08, 0, .08)); FS.plate(f"{n}_cr", [(x - .075, z + .08), (x + .075, z + .08), (x + .075, z - .01), (x, z - .10), (x - .075, z - .01)], yy - .014, .03, cloth(trim), g, .006); FS.plate(f"{n}_cr2", [(x - .045, z + .02), (x, z + .06), (x + .045, z + .02), (x, z - .055)], yy - .020, .02, cloth("#E2B84A"), g, .004)
    g["cuff"] = (.695, 0.0, .215)
    if wet:
        w = pmat("kit_drop", "#C6DAE0", .05, .4, spec=.8); w.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .72
        for i in range(4): d = lathe(f"{n}_drop{i}", [(0, -.045), (.022, -.040), (.034, -.018), (.033, .002), (.020, .032), (.008, .066), (0, .085)], w, g, n=20); d["drop"] = i
        drips(g, drip)
    for q in (.27, .43): grip(g, (q, 0, 1.27 - (q - .27) * .5), (1, 0, -.35), (-.35, 0, -1)); grip(g, (-q, 0, 1.27 - (q - .27) * .5), (1, 0, .35), (.35, 0, -1))
    grip(g, (0, .02, 1.33), (1, 0, 0), (0, 0, -1))


def drips(g, t, every=.85, fall=None):
    """water drops from the cuff at time t: each swells, lets go and falls for `fall` units (default: down to world z = 0)"""
    c = Vector(g["cuff"]); bpy.context.view_layer.update(); L = fall if fall is not None else max(.3, (g.matrix_world @ c).z)
    for o in g.children:
        if "drop" in o: u = (t + o["drop"] * every) % (4 * every); a = min(1, u / (every * .7)); f = max(0, u - every * .7); d = 4.5 * f * f; o.location = c + Vector((0, 0, -.03 * a - min(d, L))); o.scale = (max(.02, a if d < L else .02),) * 3


@prop
def towel(g, n, col="#4C8C8A", stripe="#F1ECE0", state="hung", w=.80, h=1.25, **k):
    """state = hung (from one held edge) | folded | crumpled | over (draped over an arm or rail: origin = the rail)"""
    m, st = cloth(col), cloth(stripe)
    if state == "folded":
        for i in range(3): slab(f"{n}_{i}", w * .92 - .012 * i, .60 - .008 * i, .085, m, g, .035, .038, (0, .0, .088 * i), flat=True)
        for q in (-.27, .27): block(f"{n}_s{q}", (.05, .59, .012), (q, 0, .262), st, g, .005)
        for s in (-1, 1): grip(g, (s * w * .46, 0, .13), (0, 1, 0), (-s, 0, 0), "palm"); grip(g, (s * w * .25, 0, 0), (1, 0, 0), (0, 0, 1), "palm")
    elif state == "crumpled": lump(f"{n}_l", (.42, .34, .22), m, g, 5, (0, 0, .165)); body_grips(g, .36, .2)
    else:
        over = state == "over"; F = [(.035, 11, .8, .3), (.022, 19, -1, 2)]; pin = lambda V: _hang(V, h, over); puff(f"{n}_t", rrect(w, h, .04, 4, 0, h / 2), .06, m, g, F, bend=pin, keep=.6)
        for z in (.14, .21, h - .21, h - .14): puff(f"{n}_s{z}", rrect(w + .008, .040, .012, 2, 0, z), .090, st, g, F, .014, bend=pin, keep=.6)
        if not over:
            for x in (-.26, 0, .26): grip(g, (x, 0, h - .045), (1, 0, 0), (0, 0, -1))


def _hang(V, h, over):
    if not over: k = V[:, 2] / h; V[:, 0] *= 1 - .22 * k ** 3; V[:, 1] *= .55 + .65 * (1 - k); return V
    s = V[:, 2] - h / 2; y = V[:, 1].copy() * .8; r = .10; a = np.clip(s / r, -math.pi / 2, math.pi / 2); ex = np.maximum(0, np.abs(s) - r * math.pi / 2); V[:, 1] = (r - y) * np.sin(a); V[:, 2] = (r - y) * np.cos(a) - ex; return V


PAL = ("#B5443A", "#E3DDD0", "#3E6C9C", "#D9A441", "#5F8A5E", "#7A5A8C", "#C9744A", "#2F3F5C")


@prop
def clothes(g, n, count=7, w=1.15, seed=2, wet=0.0, trail=True, **k):
    """armful of clothes; trail = a sock and a sleeve hang out at the bottom"""
    rs = random.Random(seed); lay = [(0, 0, .26, 1.15)] + [(.30 * math.cos(i * 2.4 + 1), .16 * math.sin(i * 2.4 + 1), .20 + .30 * (i / count) + .10 * (i % 2), .82) for i in range(count - 1)]
    for i, (x, y, z, q) in enumerate(lay): lump(f"{n}_{i}", (.36 * q * w / 1.15, .27 * q, .20 * q), cloth(PAL[(i + seed) % len(PAL)], wet), g, seed * 10 + i, (x * w / 1.15, y, z), rs.uniform(-40, 40))
    if trail: _sock(f"{n}_sk", g, "#EDEAE2", "#B5342C", (-.34 * w, -.16, .16), (6, 172, 14), .85); puff(f"{n}_sl", _smooth([(-.12, .5), (.12, .5), (.13, .1), (.10, -.08), (-.10, -.08), (-.13, .1)]), .11, cloth(PAL[(seed + 2) % len(PAL)], wet), g, [(.02, 14, 4, 0)], loc=(.32 * w, -.20, -.12), rot=(rad(5), rad(-9), 0))
    for s in (-1, 1): grip(g, (s * .30 * w, 0, .07), (1, 0, 0), (0, 0, 1), "palm"); grip(g, (s * .50 * w, 0, .24), (0, 1, 0), (-s, 0, .4), "palm"); grip(g, (s * .34 * w, 0, .06), (0, 1, 0), (-s * .3, 0, 1), "palm")


# ------------------------------------------------------------------ baskets
def _perim(w, d, r, N):
    P = rrect(w, d, r, 8); Q = []; L = [0]; n = len(P); j = 0
    for i in range(n): a, b = P[i], P[(i + 1) % n]; L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for i in range(N):
        s = L[-1] * i / N
        while L[j + 1] < s: j += 1
        a, b = P[j], P[(j + 1) % n]; u = (s - L[j]) / max(1e-9, L[j + 1] - L[j]); Q.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return Q


BW, BD, BH, NEST = 1.62, 1.08, .80, .21


def _basket(name, g, mat, z0, w, d, h, N=104):
    """slatted plastic basket: one closed shell with real slots, a rolled rim and two hand openings"""
    Z = [0, .10, .17, .34, .39, .56, .625, .705, h]; T = .030; V, F, idx = [], [], {}; pout, pin = _perim(w, d, .20, N), _perim(w - 2 * T, d - 2 * T, .20 - T, N)
    def vert(i, j, side):
        q = (i % N, j, side)
        if q not in idx: z = Z[j]; k = .84 + .16 * z / h; x, y = (pin if side else pout)[i % N]; idx[q] = len(V); V.append((x * k, y * k, z0 + z))
        return idx[q]
    def solid(i, j):
        if not 0 <= j < len(Z) - 1: return False
        x, y = pout[i % N]; return i % 4 in (0, 1) if j in (2, 4) else not (abs(x) > w / 2 - .06 and abs(y) < .24) if j == 6 else True
    for j in range(len(Z) - 1):
        for i in range(N):
            if not solid(i, j): continue
            a, b, c, e = [vert(i + p, j + q, 0) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]; p, q, r, s = [vert(i + u, j + v, 1) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; F += [(a, b, c, e), (q, p, s, r)]
            if not solid(i + 1, j): F.append((b, q, r, c))
            if not solid(i - 1, j): F.append((p, a, e, s))
            if not solid(i, j + 1): F.append((e, c, r, s))
            if not solid(i, j - 1): F.append((p, q, b, a))
    b0 = len(V); fl = [(x * .83, y * .83) for x, y in pin]; V += [(x, y, z0 + .004) for x, y in fl] + [(x, y, z0 + .035) for x, y in fl]; F += [tuple(range(b0, b0 + N))[::-1], tuple(range(b0 + N, b0 + 2 * N))] + [(b0 + i, b0 + (i + 1) % N, b0 + N + (i + 1) % N, b0 + N + i) for i in range(N)]
    sec = [(-.012, h - .055), (.045, h - .060), (.062, h - .035), (.050, h - .002), (.0, h + .012), (-.042, h + .004), (-.044, h - .03)]; b1 = len(V); m = len(sec)
    for dx, z in sec: V += [(x * (1 + 2 * dx / w), y * (1 + 2 * dx / d), z0 + z) for x, y in pout]
    F += [(b1 + a * N + i, b1 + a * N + (i + 1) % N, b1 + (a + 1) % m * N + (i + 1) % N, b1 + (a + 1) % m * N + i) for a in range(m) for i in range(N)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return _finish(name, me, mat, g, bevel=.009, seg=2, angle=40)


@prop
def basket(g, n, count=1, col="#E9E4D8", cols=None, fill=0, over=False, w=BW, d=BD, h=BH, squash_=0.0, seed=4, **k):
    """laundry basket. count > 1 = nested stack (sit on it, squash it: squash(g, 0..1)). fill = pieces of washing inside, over=True heaps it high"""
    C = cols or [col, "#7FA6B8", "#D98A6A", "#E9E4D8", "#8FB08A"]; H = h + NEST * (count - 1); top = NEST * (count - 1); rs = random.Random(seed)
    for i in range(count): c = C[i % len(C)]; _crushkey(_basket(f"{n}_{i}", g, pmat("kit_plastic" + c, c, .42, .15, spec=.42, sss=.04), i * NEST, w, d, h), H, i)
    for i in range(fill):
        a = i * 2.4; q = 0 if i == 0 else .55 if i < 7 else .32; lv = .42 if i < 7 else .66 if i < 12 else .92
        lump(f"{n}_c{i}", (.38, .30, .21), cloth(PAL[(i + seed) % len(PAL)]), g, seed * 20 + i, (q * w * .5 * math.cos(a), q * d * .5 * math.sin(a), top + lv * h + (.12 if over else 0) + rs.uniform(-.03, .05)), rs.uniform(0, 180))
    if over: _sock(f"{n}_sk", g, "#EDEAE2", "#B5342C", (-.40 * w, -.50, top + h * .98), (0, 172, 8), .9)
    for s in (-1, 1): grip(g, (s * (w / 2 + .03), 0, top + h - .025), (0, 1, 0), (-s, 0, 0)); grip(g, (s * (w / 2 + .03), -.22, top + h - .025), (0, 1, 0), (-s, 0, 0)); grip(g, (s * w * .27, 0, .0), (1, 0, 0), (0, 0, 1), "palm"); grip(g, (s * w * .455, 0, top + h * .45), (0, 1, 0), (-s, 0, -.2), "palm")
    g["seat"] = H; squash(g, squash_)


def _crushkey(o, H, i):
    """shape key `crush`: the shell folds down like a concertina and bulges out"""
    o.shape_key_add(name="Basis"); q = o.shape_key_add(name="crush"); q.slider_min, q.slider_max = -.3, 1.3
    for v, c in zip(o.data.vertices, q.data): x, y, z = v.co; t = z / H; a = math.atan2(y * 1.4, x); b = 1 + .055 * math.sin(t * 5 * math.pi + i * .6) + .10 * math.sin(math.pi * min(1, t)) + .03 * math.sin(a * 5 + i * 2 + t * 9); c.co = (x * b + .05 * t, y * b, z * .20 + .022 * math.sin(a * 3 + i) * t + .010 * i)


def squash(g, v):
    """0 = whole, 1 = squashed flat (a little below 0 or above 1 works for a bounce). Returns the seat height that is left"""
    for o in g.children:
        if o.type == "MESH" and o.data.shape_keys and "crush" in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks["crush"].value = v
    return g["seat"] * (1 - .78 * v)


def squash_key(g, frame):
    for o in g.children:
        if o.type == "MESH" and o.data.shape_keys and "crush" in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks["crush"].keyframe_insert("value", frame=frame)


# ------------------------------------------------------------------ dials
def _file(tag, *key): os.makedirs(K.OUT, exist_ok=True); return os.path.join(K.OUT, f"{tag}_{hashlib.md5(repr(key).encode()).hexdigest()[:10]}.png")
def _rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def dial(kind, P=900, worn=False, bg=(246, 240, 224), ink=(34, 32, 36)):
    from PIL import Image, ImageDraw; fn = _file("dial", kind, worn, bg, ink, 4)
    if os.path.exists(fn): return fn
    im = Image.new("RGB", (P, P), bg); d = ImageDraw.Draw(im); c = P / 2
    for i in range(60): a = rad(i * 6); b = i % 5 == 0; r0, r1 = c * (.80 if b else .85), c * .91; d.line([(c + r0 * math.sin(a), c - r0 * math.cos(a)), (c + r1 * math.sin(a), c - r1 * math.cos(a))], fill=ink, width=14 if b else 6)
    for i in range(12): t = str(i * 5) if kind == "timer" else str(i or 12); f = font("arialbd.ttf", P * (.095 if kind == "timer" else .125)); a = rad(i * 30); r = c * .655; bx = d.textbbox((0, 0), t, font=f); d.text((c + r * math.sin(a) - (bx[0] + bx[2]) / 2, c - r * math.cos(a) - (bx[1] + bx[3]) / 2), t, fill=ink, font=f)
    if worn:
        rs = random.Random(3); q = Image.effect_noise((P // 5, P // 5), 60).resize((P, P)).point(lambda v: 0 if v < 150 else min(90, (v - 150) * 2)); im = Image.composite(Image.new("RGB", (P, P), (150, 112, 70)), im, q); d = ImageDraw.Draw(im)
        for i in range(9): x, y, a = rs.uniform(.2, .8) * P, rs.uniform(.2, .8) * P, rs.uniform(0, 6.28); d.line([(x, y), (x + 60 * math.cos(a), y + 60 * math.sin(a))], fill=(196, 184, 160), width=2)
    im.save(fn); return fn


def disc(name, r, mat, parent, y=0, z=0, n=64):
    V = [(0, y, z)] + [(r * math.sin(6.28318 * i / n), y, z + r * math.cos(6.28318 * i / n)) for i in range(n)]; F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    if me.polygons[0].normal.y > 0: me = bpy.data.meshes.new(name); me.from_pydata(V, [], [q[::-1] for q in F]); me.update()
    u = me.uv_layers.new(name="UVMap").data
    for l in me.loops: v = V[l.vertex_index]; u[l.index].uv = (.5 + v[0] / r / 2, .5 + (v[2] - z) / r / 2)
    return _finish(name, me, mat, parent)


def _ylathe(name, prof, mat, parent, z=0, n=64): o = lathe(name, prof, mat, parent, (0, 0, z), n); o.rotation_euler = (rad(90), 0, 0); return o      # profile z = towards the viewer
def chrome(): return pmat("kit_chrome", "#C9CBD0", .22, .2, metallic=.85)


@prop
def timer(g, n, minutes=10, col="#C23A30", ring=0.0, tap=0.0, r=.30, **k):
    """wind-up kitchen timer standing on two feet. Animate with timer_set()"""
    b = empty(f"{n}_rock", (0, 0, 0), g); b["part"] = "rock"; m = pmat("kit_timer" + col, col, .34, .25, spec=.45); cr = chrome(); z = r + .055; s = r / .30
    _ylathe(f"{n}_b", [(0, -.10), (r * .80, -.10), (r * .97, -.07), (r, -.02), (r, .05), (r * .975, .085), (r * .92, .095), (r * .885, .075), (0, .070)], m, b, z); disc(f"{n}_f", r * .885, pic(dial("timer"), 0, .4, .2), b, -.0745, z)
    kb = empty(f"{n}_knob", (0, -.076, z), b); kb["part"] = "knob"; _ylathe(f"{n}_k", [(0, 0), (.105 * s, 0), (.105 * s, .03), (.092 * s, .045), (0, .045)], m, kb); block(f"{n}_kw", (.05 * s, .05, .180 * s), (0, -.055, 0), m, kb, .018); FS.plate(f"{n}_p", [(-.024 * s, .09 * s), (.024 * s, .09 * s), (0, .178 * s)], -.022, .012, pmat("kit_ink", "#1C1A1C", .4, .1), kb, .002)
    for q in (-1, 1): E.cyl(f"{n}_ft{q}", .035 * s, .12, (q * r * .55, 0, .055), cr, b, rot=(0, rad(-q * 22), 0), seg=16, bevel=.012)
    bt = empty(f"{n}_btn", (0, .0, z + r), b); bt["part"] = "btn"; bt["z0"] = z + r; E.cyl(f"{n}_bt", .062 * s, .10, (0, .0, .02), cr, bt, seg=24, bevel=.018); E.cyl(f"{n}_bs", .085 * s, .05, (0, 0, z + r - .012), m, b, seg=24, bevel=.012)
    wv = pmat("kit_wave", "#F4C95A", .5, 0); w = wv.node_tree.nodes["Principled BSDF"]; w.inputs["Emission Color"].default_value = (*K.hexc("#F4B93A"), 1); w.inputs["Emission Strength"].default_value = .7
    for q in (-1, 1):
        for j in (0, 1): R = r * (1.22 + .24 * j); o = bar(f"{n}_w{q}{j}", [(q * R * math.cos(rad(a)), -.02, z + r * .10 + R * math.sin(rad(a))) for a in (8, 22, 36, 50)], .014, wv, g, 8, 18); o["part"] = "wave"; o.visible_shadow = False
        grip(g, (q * r, 0, z), (0, 1, 0), (-q, 0, 0), "palm"); grip(g, (q * r * .94, 0, z - .1), (0, 0, 1), (-q, 0, .1), "palm")
    grip(g, (0, .10, z), (1, 0, 0), (0, -1, 0), "palm"); e = grip(g, (0, 0, z + r + .07), (1, 0, 0), (0, 0, -1), "palm"); e["use"] = "tap"; timer_set(g, minutes, ring, tap)


def timer_set(g, minutes=None, ring=None, tap=None):
    """minutes left on the dial | ring = phase in turns (0 = silent, any other value rocks the timer and shows the ring marks) | tap = button 0..1"""
    for o in g.children_recursive:
        p = o.get("part")
        if p == "knob" and minutes is not None: o.rotation_euler = (0, rad(minutes * 6), 0)
        if p == "rock" and ring is not None: o.rotation_euler = (0, rad(7 * math.sin(ring * 2 * math.pi)) if ring else 0, 0)
        if p == "wave" and ring is not None: o.hide_render = o.hide_viewport = not ring
        if p == "btn" and tap is not None: o.location.z = o["z0"] - .035 * tap


@prop
def clock(g, n, h=11, m=59, s=20, kind="wall", col="#2F4A44", worn=False, glow=0.0, r=.78, bend=0.0, door=0.0, battery=True, **k):
    """wall clock, or kind="shelter": metal housing with a battery hatch below the dial. Hands: clock_set(). glow = lit dial"""
    c = pmat("kit_clock" + col, col, .45, .15, bump=.12 if worn else 0, bscale=5, mottle=.22 if worn else 0); blk = pmat("kit_ink", "#1C1A1C", .4, .1); red = pmat("kit_sec", "#B5281E", .4, .2); z = r + (.62 if kind == "shelter" else 0) + .10; f = empty(f"{n}_d", (0, 0, z), g)
    if kind == "shelter":
        block(f"{n}_h", (2 * r + .28, .36, 2 * r + .86), (0, .19, r + .43), c, g, .07, 5); block(f"{n}_hood", (2 * r + .46, .62, .09), (0, .08, 2 * r + .89), c, g, .03); w = 1.0; block(f"{n}_well", (w, .04, .40), (0, .002, .33), black(), g, .01)
        if battery: b = empty(f"{n}_bat", (-.28, -.10, .33), g); b.rotation_euler = (0, rad(90), 0); _battery(f"{n}_bt", b, .070, .56)
        dr = empty(f"{n}_door", (-w / 2, -.19, .33), g); dr["part"] = "door"; block(f"{n}_dp", (w + .04, .035, .44), (w / 2, 0, 0), c, dr, .014); block(f"{n}_dk", (.05, .04, .12), (w - .06, -.03, 0), chrome(), dr, .012)
        for q in (-1, 1): block(f"{n}_ds{q}", (.03, .17, .44), (q * (w / 2 + .012), -.085, .33), c, g, .008); block(f"{n}_dt{q}", (w + .05, .165, .03), (0, -.083, .33 + q * .222), c, g, .008)
        if worn: [E.cyl(f"{n}_rv{i}", .028, .03, (x, -.005, zz), pmat("kit_rust", "#7A4A2A", .8, 0), g, rot=(rad(90), 0, 0), seg=12) for i, (x, zz) in enumerate(((-r - .06, .10), (r + .06, .10), (-r - .06, 2 * r + .76), (r + .06, 2 * r + .76)))]
    _ylathe(f"{n}_rim", [(0, -.03), (r + .06, -.03), (r + .075, .0), (r + .07, .09), (r + .03, .125), (r - .02, .115), (r - .035, .05), (0, .045)], pmat("kit_clockrim" + col, col, .35, .2, metallic=.2), f); disc(f"{n}_f", r - .034, pic(dial("clock", worn=worn), glow, .5, .1), f, -.052)
    for nm, L, w, y, mt in (("hour", .46, .062, -.066, blk), ("minute", .70, .042, -.080, blk), ("second", .74, .016, -.096, red)):
        e = empty(f"{n}_{nm}", (0, y, 0), f); e["part"] = nm; q = r * L
        if nm == "second":
            FS.plate(f"{n}_s1", [(-w * r, -r * .16), (w * r, -r * .16), (w * r * .8, q * .5), (-w * r * .8, q * .5)], 0, .008, mt, e, .002); t = empty(f"{n}_tip", (0, 0, q * .5), e); t["part"] = "tip"; FS.plate(f"{n}_s2", [(-w * r * .8, -.004), (w * r * .8, -.004), (w * r * .4, q * .5), (-w * r * .4, q * .5)], .0005, .007, mt, t, .002)
        else: FS.plate(f"{n}_{nm}p", [(-w * r * .6, -r * .10), (w * r * .6, -r * .10), (w * r, q * .72), (0, q), (-w * r, q * .72)], 0, .009, mt, e, .003)
    _ylathe(f"{n}_cap", [(0, .05), (.045 * r / .5, .05), (.045 * r / .5, .11), (.03 * r / .5, .122), (0, .124)], blk, f, n=28); side_grips(g, 2 * r + .2, 2 * r); clock_set(g, h, m, s, bend, door)


def clock_set(g, h=None, m=None, s=None, bend=None, door=None):
    """hour and minute as numbers (the hour hand follows the minutes), s = seconds, bend = degrees the tip of the second hand is bent, door = battery hatch 0..1"""
    for o in g.children_recursive:
        p = o.get("part"); a = {"hour": None if h is None else (h % 12) * 30 + (m or 0) * .5, "minute": None if m is None else m * 6, "second": None if s is None else s * 6, "tip": bend}.get(p)
        if a is not None: o.rotation_euler = (0, rad(a), 0)
        if p == "door" and door is not None: o.rotation_euler = (0, 0, rad(-118 * door))


# ------------------------------------------------------------------ cards and small things
@prop
def marker(g, n, name="NIA", text="NEXT", col="#F2C94C", w=.66, h=.44, tape=True, **k):
    """hand-lettered paper place marker with a strip of tape; readable on a phone"""
    from PIL import Image, ImageDraw; fn = _file("marker", name, text, col, w, h)
    if not os.path.exists(fn):
        W, H = int(w * 1500), int(h * 1500); im = Image.new("RGB", (W, H), (250, 245, 230)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, H * .30], fill=_rgb(col))
        for t, y0, y1, c in ((text, .02, .28, (50, 34, 24)), (name, .33, .97, (32, 44, 92))): f, L = fit(d, t, "segoeprb.ttf", W * .84, H * (y1 - y0), 1.05); bx = d.textbbox((0, 0), L[0], font=f); d.text(((W - bx[0] - bx[2]) / 2, H * (y0 + y1) / 2 - (bx[1] + bx[3]) / 2), L[0], fill=c, font=f)
        im.save(fn)
    sheet(f"{n}_s", w, h, pic(fn, 0, .85), g, .008, .012, 0, .02); side_grips(g, w, h, .04)
    if tape: t = pmat("kit_masking", "#D9C08C", .6, 0); t.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .8; block(f"{n}_t", (.20, .006, .10), (.01, .006, h + .01), t, g, .001, rot=(0, rad(5), 0))


@prop
def punch_card(g, n, title="", punched=4, rows=2, cols=6, col="#E8C06A", strokes=(), labels=(), w=.86, h=.54, count=1, **k):
    """bus punch card with real holes. title = handwriting. strokes = pen lines [((x, y), ...)] and labels = [(x, y, text)] in 0..1 (route sketch, notes, dates); count = loose stack"""
    from PIL import Image, ImageDraw; fn = _file("punch", title, punched, rows, cols, col, strokes, labels, w, h)
    if not os.path.exists(fn):
        W, H = int(w * 1500), int(h * 1500); ink = (36, 48, 104); im = Image.new("RGBA", (W, H), _rgb(col) + (255,)); d = ImageDraw.Draw(im); m = H * .05; d.rounded_rectangle([m, m, W - m, H - m], H * .04, outline=(120, 74, 34), width=6); r = min(W / cols, H * .5 / max(1, rows)) * .30
        for i in range(rows * cols if not strokes else 0): x = W * .08 + (W * .84) * (i % cols + .5) / cols; y = H * (.54 if title else .1) + H * (.38 if title else .8) * (i // cols + .5) / rows; d.ellipse([x - r, y - r, x + r, y + r], fill=(0, 0, 0, 0) if i < punched else None, outline=(120, 74, 34), width=5)
        if title: f, L = fit(d, title, "segoeprb.ttf", W * .84, H * (.44 if not strokes else .24), 1.25, int(H * .4)); [d.text(((W - d.textlength(q, font=f)) / 2, H * .06 + i * f.size * 1.1), q, fill=ink, font=f) for i, q in enumerate(L)]
        for q in strokes: d.line([(x * W, y * H) for x, y in q], fill=ink, width=11, joint="curve")
        for x, y, t in labels: d.text((x * W, y * H), t, fill=ink, font=font("segoeprb.ttf", H * .115))
        im.save(fn)
    mt = FS.imgmat("kit_card_" + os.path.basename(fn), os.path.abspath(fn), .75, True, 0)
    for i in range(count): q = empty(f"{n}_{i}", (0, i * .016, 0), g); q.rotation_euler = (0, rad(((i * 37) % 11 - 5) * (1.2 if i else 0)), 0); sheet(f"{n}_s{i}", w, h, mt, q, .012, .01, n=6, back=mt)
    side_grips(g, w, h, .04)


def _coin(i): return pmat("kit_coin" + str(i % 3), ("#C79A45", "#B9BBC0", "#A8683A")[i % 3], .32, .2, metallic=.75)


@prop
def jar(g, n, coins=60, label="", h=.95, r=.36, lid=False, **k):
    """glass jar with coins"""
    lathe(f"{n}_g", [(0, 0), (r * .92, 0), (r, .05), (r, h * .74), (r * .80, h * .88), (r * .80, h), (r * .74, h), (r * .74, h * .88), (r * .94, h * .73), (r * .94, .07), (0, .05)], glassy(), g); rs = random.Random(3)
    for i in range(coins): a, q = rs.uniform(0, 6.28), r * .62 * math.sqrt(rs.random()); E.cyl(f"{n}_c{i}", rs.choice((.075, .09, .105)), .022, (q * math.cos(a), q * math.sin(a), .085 + (h * .52) * i / 75), _coin(i), g, rot=(rs.uniform(-.5, .5), rs.uniform(-.5, .5), 0), seg=20)
    if lid: E.cyl(f"{n}_ld", r * .86, .10, (0, 0, h + .04), pmat("kit_lid", "#B5342C", .35, .2), g, seg=40, bevel=.02)
    if label:
        o = sheet(f"{n}_l", r * 1.2, .24, pic(K.draw("page", r * 1.2, .24, text=label, lines=False, face="segoeprb.ttf", size=.6)), g, .004, n=16, z0=h * .28)
        for v in o.data.vertices: a = v.co.x / r; q = r + .006 - v.co.y; v.co.x, v.co.y = q * math.sin(a), -q * math.cos(a)
    body_grips(g, r, h * .45)


@prop
def coins(g, n, count=8, **k): rs = random.Random(5); [E.cyl(f"{n}_{i}", .09, .024, (rs.uniform(-.3, .3), rs.uniform(-.2, .2), .013 + .026 * (i // 6)), _coin(i), g, seg=24, bevel=.004) for i in range(count)]


@prop
def paper_cup(g, n, col="#E9E2D2", sleeve="#A8703F", lid=True, fill="cocoa", h=.66, **k):
    """takeaway cup; lay it down by rotating the root, it rolls on its side"""
    r0, r1 = .185, .255; lathe(f"{n}_b", [(0, .02), (r0 - .01, .02), (r0, 0), (r0 + .004, .01), (r1, h), (r1 + .012, h + .006), (r1 + .008, h + .018), (r1 - .012, h + .010), (r0 - .012, .035), (0, .03)], pmat("kit_pcup" + col, col, .7, .02), g); q = lambda z: r0 + (r1 - r0) * z / h
    if sleeve: a, b = .20, .47; lathe(f"{n}_s", [(q(a) + .003, a), (q(a) + .012, a), (q(b) + .012, b), (q(b) + .003, b), (q(a) + .003, a)], pmat("kit_sleeve" + sleeve, sleeve, .85, 0, bump=.1, bscale=9), g)
    if lid: lathe(f"{n}_l", [(r1 + .016, h - .02), (r1 + .024, h + .0), (r1 + .018, h + .035), (r1 - .02, h + .045), (r1 - .035, h + .095), (r1 - .06, h + .10), (r1 - .075, h + .075), (0, h + .072)], pmat("kit_cuplid", "#F0ECE4", .4, .15), g); block(f"{n}_sp", (.06, .025, .006), (0, -r1 + .055, h + .104), black(), g, .002)
    elif fill: K._liquid(g, n, r1 - .02, h - .07, fill)
    body_grips(g, .235, .33)


def _battery(name, g, r=.085, h=.42): lathe(f"{name}_a", [(0, 0), (r, 0), (r, h * .64), (0, h * .64)], pmat("kit_bat_b", "#22252B", .35, .3), g, n=32); lathe(f"{name}_c", [(0, h * .641), (r + .001, h * .641), (r + .001, h * .95), (r * .9, h * .97), (0, h * .97)], pmat("kit_bat_t", "#C88A3A", .3, .3, metallic=.6), g, n=32); E.cyl(f"{name}_p", r * .36, h * .06, (0, 0, h), pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, seg=20)


@prop
def battery(g, n, **k): _battery(n, g); body_grips(g, .085, .22); [grip(g, (0, 0, .22), (0, 0, 1), d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]


@prop
def ticket_punch(g, n, col="#8E9298", squeeze=0.0, **k):
    """conductor's hand punch: jaws towards -Y, handles towards +Y. squeeze 0..1"""
    m = pmat("kit_punch", col, .28, .2, metallic=.8); gr = pmat("kit_punchgrip", "#7A1F1E", .5, .1)
    for s in (-1, 1): e = empty(f"{n}_{s}", (0, 0, .16), g); e.rotation_euler = (rad(s * (10 - 7 * squeeze)), 0, 0); bar(f"{n}_h{s}", [(0, .02, s * .03), (0, .20, s * .07), (0, .48, s * .06), (0, .72, s * .035)], .034, m, e, 14, 30); bar(f"{n}_g{s}", [(0, .30, s * .072), (0, .48, s * .061), (0, .70, s * .038)], .046, gr, e, 14, 20); block(f"{n}_j{s}", (.10, .36, .055), (0, -.17, s * .034), m, e, .018)
    E.cyl(f"{n}_pv", .055, .13, (0, 0, .16), m, g, rot=(0, rad(90), 0), seg=24, bevel=.01); E.cyl(f"{n}_die", .032, .07, (0, -.29, .165), m, g, seg=16)
    for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)): grip(g, (0, .50, .16), (0, 1, 0), d)
