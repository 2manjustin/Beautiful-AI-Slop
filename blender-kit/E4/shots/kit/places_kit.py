"""places_kit.py - more rooms for the brick studio, same interface and light recipe as set_kit.restaurant. Any story, any camera.

    S = laundry_room(mood="evening"|"day"|"night", focus=None, rule="ONE DRYER EACH IF SOMEONE'S WAITING", queue=("NIA", None, None, None),
                     running=("dryer_3",), signs={}, dressed=True)

World: floor z 0, ceiling 6.6, room x -5.4..5.4, y -6.2..4.0. North wall (+y): three dryers under a high window. East wall: folding table, rule sign, queue strip.
West wall: two washers. South wall: bench, cork board, hall door.
S["marks"][name] = dict(pos, rot, seated) as in set_kit (rot 0 faces -Y, 90 faces +X). S["spots"][name] = (x, y, z) places for props (baskets, timer, shirt).
S["doors"]: dryer_1..3, hall (hinge empties: rotation_euler.z negative = open); S["lids"]: washer_1..2. S["dryers"][name]: door, drum, laundry, lamp...
S["queue"][0..3]: paper markers. S["signs"] / S["screens"]: rule, queue, notice, hall, timer_1..3 (text on each dryer's display).
Helpers: open_door(S, name, deg), key_door(...), run(S, name, on), spin(S, name, f0, f1), set_marker(S, i, text), set_sign(S, slot, text), clear_view(S, cams, faces), basket(...)."""
import math, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (H, os.path.join(H, "skill", "scripts")) if p not in sys.path]
import bpy
from mathutils import Vector, noise
import set_kit as K, places_tex as PT
from set_kit import E, FS, R, P, X, empty, hexc, _link, pmat, block, _finish, TEX, rad, _mesh, _smooth, _blot, clone, set_sign, spotlight
SEAT = 1.3; TABLE_Z = 1.95
WALL = ((78, 40, 18), (126, 70, 34), (166, 102, 54), (204, 144, 86), (240, 194, 134)); CEILC = ((62, 32, 15), (98, 54, 27), (134, 82, 45), (166, 110, 66), (200, 144, 94))
MORE = {"evening": dict(lamp=1.0, winpool=0.0, tile=.10), "day": dict(lamp=.55, winpool=.42, tile=.16), "night": dict(lamp=.62, winpool=0.0, tile=.04)}


# ---------------------------------------------------------------- materials
def texm(name, img, tiles, rough=.5, coat=.1, bump=0.0, tint=(1, 1, 1), emit=0.0, spec=.4, metal=0.0, dist=.02):
    """picture on world-unit UVs with an optional height map (img_h)"""
    if name in FS._M: return FS._M[name]
    m, N, L, b = R._nt(name); uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (tiles, tiles, 1); L.new(uv.outputs[0], mp.inputs[0])
    def pic(f, data=False):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f + ".png"), check_existing=True); L.new(mp.outputs[0], t.inputs[0])
        if data: t.image.colorspace_settings.name = "Non-Color"
        return t
    v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; v.inputs[1].default_value = tint; L.new(pic(img).outputs[0], v.inputs[0]); L.new(v.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .25; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Metallic"].default_value = metal
    if emit: L.new(v.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if bump: q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value = bump; q.inputs["Distance"].default_value = dist; L.new(pic(img + "_h", True).outputs[0], q.inputs["Height"]); L.new(q.outputs[0], b.inputs["Normal"])
    FS._M[name] = m; return m


def glow(name, col, k):
    m = pmat(name, col, .5, 0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = hexc(col) + (1,); b.inputs["Emission Strength"].default_value = k; m.cycles.emission_sampling = "NONE"; return m
def enamel(col="#E2D3B8", n="cream"): return texm("m_enamel_" + n, PT.worn(), 1 / 3.1, .30, .30, tint=tuple(c * 1.16 for c in hexc(col)), spec=.45)
def chrome(): return pmat("m_chrome", "#B9AFA2", .20, .1, metallic=.85)
def steel(): return pmat("steel_dark", "#4A4744", .35, .2, metallic=.7)
def fabric(col): return texm("m_fab_" + col, PT.terry(), 1 / .9, .92, 0, .55, tuple(c * 1.35 for c in hexc(col)), spec=.15)
def plastic(col): return pmat("m_pl_" + col, col, .42, .12, bump=.03, bscale=7, sss=.08)
CLOTH = ("#3F6F8C", "#C9573A", "#E3D6BC", "#D9A03C", "#6D8C62", "#8C4A5A")


# ---------------------------------------------------------------- shapes
def turned(name, prof, mat, parent, loc=(0, 0, 0), rot=(90, 0, 0), n=64, cap=False):
    """lathe; prof = [(radius, height)]; the default rotation points its height at local -y"""
    V, F, m = [], [], len(prof)
    for i in range(n): a = 2 * math.pi * i / n; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(n):
        for j in range(m - 1): k = (i + 1) % n; F.append((i * m + j, k * m + j, k * m + j + 1, i * m + j + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); FS._uvbox(me); o = _finish(name, me, mat, parent, loc, tuple(rad(a) for a in rot)); me.set_sharp_from_angle(angle=rad(50)); return o


def rrect(w, h, r, k=8, s=10):
    """rounded rectangle outline, centred, with points along the straight sides"""
    out = []; c = ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270))
    for i, (x, y, a) in enumerate(c):
        arc = [(x + r * math.cos(rad(a + 90 * j / k)), y + r * math.sin(rad(a + 90 * j / k))) for j in range(k + 1)]; out += arc; x2, y2, a2 = c[(i + 1) % 4]; e = (x2 + r * math.cos(rad(a2)), y2 + r * math.sin(rad(a2))); p = arc[-1]; out += [(p[0] + (e[0] - p[0]) * j / s, p[1] + (e[1] - p[1]) * j / s) for j in range(1, s)]
    return out


def cabinet(name, w, h, d, port, mat, parent, inner, r=.16, bev=.09, deep=.16):
    """one-piece enamel case, front at y 0 looking to -y, base at z 0, with a round opening port = (z, radius)"""
    pz, pr = port; rings = [[(x, d, z + h / 2) for x, z in rrect(w, h, r)]]
    for i in range(6): a = rad(90 * i / 5); q = bev * (1 - math.cos(a)); rings.append([(x, bev * (1 - math.sin(a)), z + h / 2) for x, z in rrect(w - 2 * q, h - 2 * q, max(.02, r - q))])
    A = [math.atan2(z - pz, x) for x, y, z in rings[-1]]
    for rr, y in ((pr + .05, 0), (pr + .015, .012), (pr, .05), (pr, deep)): rings.append([(rr * math.cos(a), y, pz + rr * math.sin(a)) for a in A])
    n = len(A); V = [p for q in rings for p in q]; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(rings) - 1) for i in range(n)] + [tuple(range(n))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); FS._uvbox(me); o = _finish(name, me, mat, parent); me.set_sharp_from_angle(angle=rad(38)); return o


def tube(name, pts, r, mat, parent, ribs=0.0, step=.05, n=18, round_=.45):
    """pipe with rounded elbows; ribs = flexible duct"""
    P_ = [Vector(p) for p in pts]; path = [P_[0]]
    for a, b, c in zip(P_, P_[1:], P_[2:]):
        k = min(round_, (a - b).length * .49, (c - b).length * .49); p, q = b + (a - b).normalized() * k, b + (c - b).normalized() * k; path += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in [i / 8 for i in range(9)]]
    path.append(P_[-1])
    if ribs:
        D = [0]
        for a, b in zip(path, path[1:]): D.append(D[-1] + (b - a).length)
        m = max(4, int(D[-1] / step)); out = []; i = 0
        for j in range(m + 1):
            s = D[-1] * j / m
            while i < len(path) - 2 and D[i + 1] < s: i += 1
            out.append(path[i].lerp(path[i + 1], (s - D[i]) / max(1e-6, D[i + 1] - D[i])))
        path = out
    V, F = [], []; up = None
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); up = (up - t * up.dot(t)).normalized() if up else (Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).cross(t).normalized(); s = t.cross(up); q = r * (1 + ribs * (1 if i % 2 else -1)); V += [tuple(p + (up * math.cos(a) + s * math.sin(a)) * q) for a in [2 * math.pi * j / n for j in range(n)]]
    for i in range(len(path) - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    return _mesh(name, V, F, mat, parent)


def crumple(name, r, col, parent, loc=(0, 0, 0), seed=0, flat=.72, rot=0):
    """a crumpled piece of laundry"""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); o = Vector((seed * 3.7, seed * 1.3, 0))
    for v in bm.verts: p = v.co.copy(); q = p * 1.15 + o; q += Vector((noise.noise(q * 1.3), noise.noise(q * 1.3 + Vector((9, 0, 0))), 0)) * .8; a = 1 - abs(noise.noise(q * 1.7)) * 2; b = 1 - abs(noise.noise(q * 3.9)) * 2; v.co = p * r * (.74 + .26 * a * a + .07 * b + .16 * noise.noise(p * .9 + o)); v.co.z *= flat
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); FS._uvbox(me); return _finish(name, me, fabric(col), parent, loc, (0, 0, rad(rot)))


def towels(name, cols, parent, loc, w=.95, d=.70, rot=0):
    """folded stack"""
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, rad(rot)); z = 0; r = random.Random(name)
    for i, c in enumerate(cols):
        h = r.uniform(.13, .17); x = r.uniform(-.02, .02)
        for j in (0, 1): block(f"{name}_{i}{j}", (w - .03 * j, d, h / 2 + .012), (x, r.uniform(-.015, .015), z + h * (.25 + .5 * j)), fabric(c), g, .05, 3, rot=(0, 0, rad(r.uniform(-2, 2))))
        z += h
    return g


def bottle(name, kind, parent, loc, rot=0, s=1.0):
    """detergent jug / softener / powder box with invented labels"""
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, rad(rot)); g.scale = (s,) * 3
    t, sub, bg, fg, col = {"jug": ("Suds Up", "FRESH LINEN", (246, 236, 214), (38, 92, 120), "#2F6F8E"), "soft": ("Fluffy", "SOFTENER", (246, 236, 214), (178, 74, 60), "#CC6A4C"), "box": ("Whoosh", "POWDER", (240, 196, 88), (150, 44, 30), "#D79A32")}[kind]
    m = R.framed; lab = PT.label(t, sub, bg, fg); lm = FS.imgmat("im_" + lab, os.path.join(TEX, lab + ".png"), .5, False, .1, .06)
    if kind == "box": block(f"{name}_b", (.58, .30, .78), (0, 0, .39), plastic(col), g, .02); w, h, y, z = .46, .50, -.156, .38
    else:
        W = .60 if kind == "jug" else .44; hh = .62 if kind == "jug" else .66; block(f"{name}_b", (W, .34, hh), (0, 0, hh / 2), plastic(col), g, .10, 5); block(f"{name}_n", (W * .62, .26, .20), (-.04, 0, hh + .05), plastic(col), g, .08, 4); E.cyl(f"{name}_c", .105, .16, (-.06, 0, hh + .20), plastic("#E9DFCB"), g, seg=20, bevel=.02); w, h, y, z = W * .66, .36, -.176, hh * .48
    _mesh(f"{name}_l", [(-w / 2, y, z - h / 2), (w / 2, y, z - h / 2), (w / 2, y, z + h / 2), (-w / 2, y, z + h / 2)], [(0, 1, 2, 3)], lm, g, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); return g


def basket(name, col="#4F8A86", parent=None, loc=(0, 0, 0), rot=0, fill=0, w=1.45, d=1.05, h=.82, seed=0):
    """slatted laundry basket; fill 0..1 = how full. Origin on the floor under it"""
    g = empty(name, loc, parent); g.rotation_euler = (0, 0, rad(rot)); m = plastic(col); k = .84
    def loop(t, o=0.0): f = k + (1 - k) * t; return [(x, y, h * t) for x, y in rrect(w * f + o, d * f + o, .24 * f, 6, 6)]
    for i, (t, r) in enumerate(((.05, .035), (.30, .022), (.55, .022), (.80, .03), (.98, .055))): FS.stroke(f"{name}_r{i}", loop(t), r, m, g, True)
    a, b = loop(.03, .0), loop(.97, .0); n = len(a)
    for i in range(0, n, 2): FS.stroke(f"{name}_s{i}", [a[i], b[i]], .026, m, g)
    q = [(x * .97, y * .97) for x, y, _ in a]; _mesh(f"{name}_base", [(x, y, .035) for x, y in q], [tuple(range(n))], m, g)
    for s in (-1, 1): FS.stroke(f"{name}_h{s}", [(s * (w / 2 + .02 + .09 * math.sin(math.pi * t)), -.22 + .44 * t, h * .97 + .02) for t in [j / 10 for j in range(11)]], .04, m, g)
    if fill:
        rs = random.Random(seed + len(name)); cs = rs.sample(CLOTH, 5)
        for i in range(5): crumple(f"{name}_c{i}", rs.uniform(.33, .40), cs[i], g, ((-.36, .34, -.05, .30, -.32)[i] * w / 1.45, (-.14, -.18, .20, .2, .22)[i], h * (.30 + .62 * fill) + rs.uniform(-.05, .08)), seed + i, .62, rs.uniform(0, 360))
    return g


def panel(S, slot, parent, loc, w, h, text, style, k, rim=None, border=.05, img=None, px=1000, thick=.05):
    """settable text plate facing local -y; works with set_sign"""
    q = (px, int(px * h / w)); n = img or X.sign(text, *q, style); m = FS.imgmat(f"paper_{slot}", os.path.join(TEX, n + ".png"), .55, False, .08, k); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .15; g = empty(f"sign_{slot}", loc, parent)
    o = _mesh(f"sign_{slot}_img", [(-w / 2, -thick - .012, -h / 2), (w / 2, -thick - .012, -h / 2), (w / 2, -thick - .012, h / 2), (-w / 2, -thick - .012, h / 2)], [(0, 1, 2, 3)], m, g, None, [(0, 0), (1, 0), (1, 1), (0, 1)])
    if rim: block(f"sign_{slot}_box", (w + 2 * border, thick, h + 2 * border), (0, -thick / 2, 0), rim, g, .02)
    S["signs"][slot] = dict(obj=o, px=q, style=style); return g


# ---------------------------------------------------------------- shell
class Side(K.Wall):
    """set_kit's wall frame with this room's skin: glazed tiles below, painted plaster above. shade(p, u, z) gives the soft light"""
    def __init__(s, name, a, b, M, W, holes, top, rail, tile, light, posts=()): s.top, s.rail, s.tile, s.light = top, rail, tile, light; super().__init__(name, a, b, M, W, holes)
    def build(s):
        def cuts(lo, hi, step, extra):
            q = sorted({lo, hi, *[e for e in extra if lo < e < hi]}); out = []
            for a, b in zip(q, q[1:]): n = max(1, round((b - a) / step)); out += [a + (b - a) * i / n for i in range(n)]
            return out + [hi]
        U = cuts(0, s.len, .2, [h[i] for h in s.holes for i in (0, 1)]); Z = cuts(0, s.top + .05, .2, [h[i] for h in s.holes for i in (2, 3)]); nu = len(U); V, C, UV = [], [], []
        for z in Z:
            for u in U: p = s.a + s.d * u; V.append((u, 0, z)); C.append(K._shade(WALL, s.light(Vector((p.x, p.y, z))) - .16 * math.exp(-min(u, s.len - u) / .6) - .12 * _smooth(s.top - .8, s.top, z), s.M)); UV.append((u / 5.3 + ord(s.name[0]) * .37, z / 5.3))
        F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(len(Z) - 1) for i in range(nu - 1) if not any(a < (U[i] + U[i + 1]) / 2 < b and c < (Z[j] + Z[j + 1]) / 2 < d for a, b, c, d in s.holes)]
        _mesh(f"wall_{s.name}_paint", V, F, R.painted("paint_room", PT.worn(), k=1.0), s.g, C, UV); e = 0; runs = []; nm = f"wall_{s.name}_"
        for a, b in sorted((h[0] - .14, h[1] + .14) for h in s.holes if h[2] < 1) + [(s.len, 0)]: runs.append((e, a)); e = b
        for i, (a, b) in enumerate(runs):
            if b - a < .1: continue
            m, w = (a + b) / 2, b - a; block(f"{nm}tile{i}", (w, .08, s.rail - .1), (m, -.04, (s.rail - .1) / 2), s.tile, s.g, 0); block(f"{nm}rail{i}", (w, .15, .15), (m, -.075, s.rail - .02), s.W["dark"], s.g, .03); block(f"{nm}skirt{i}", (w, .13, .24), (m, -.067, .12), s.W["dark"], s.g, .02)
        block(f"{nm}crown", (s.len, .22, .24), (s.len / 2, -.11, s.top - .11), s.W["crown"], s.g, .04)


def pendant(S, name, x, y, z, top, M, r=.62, col="#A8261A", energy=620, light=True):
    """red enamel shade on a cord: this room's lantern. S["lanterns"][name] can be hidden by clear_view like the paper ones"""
    g = empty(name, (x, y, z)); turned(f"{name}_out", [(.09, .52), (.13, .50), (.17, .40), (.34, .28), (.80 * 1.0, .10), (1.0, -.06), (1.02, -.10)], pmat("m_shade_" + col, col, .28, .35), g, rot=(0, 0, 0)).scale = (r, r, r / .62)
    turned(f"{name}_in", [(1.0, -.10), (.97, -.06), (.77, .07), (.32, .24), (.10, .34)], glow("m_shade_in", "#FFC27C", .95 * M["lan"]), g, rot=(0, 0, 0)).scale = (r, r, r / .62); FS.ring(f"{name}_lip", r * 1.01, .018, pmat("m_brass", "#B98A4A", .3, .1, metallic=.7), g, (0, 0, -.10), "Z")
    b = E.sphere(f"{name}_bulb", .17, (0, 0, .02), glow("m_bulb", "#FFE3B0", 1.9 * M["lan"]), g, seg=20); E.cyl(f"{name}_cap", .08, .16, (0, 0, .58), pmat("m_brass", "#B98A4A", .3, .1, metallic=.7), g, seg=20, bevel=.02); E.cyl(f"{name}_cord", .018, top - z - .62, (0, 0, (top - z + .62) / 2), pmat("m_cord", "#241812", .6, .05), g, seg=8)
    if light: l = bpy.data.lights.new(f"{name}_light", "SPOT"); l.energy = energy * M["lamp"]; l.spot_size = rad(150); l.spot_blend = 1; l.color = (1, .72, .47); l.shadow_soft_size = .32; o = bpy.data.objects.new(f"{name}_light", l); o.location = (0, 0, -.14); _link(o, g)
    for o in g.children: o.visible_shadow = False
    S["lanterns"][name] = g; return g


def ceiling(S, x0, x1, y0, y1, top, M, W, light, beams=()):
    V, C, U = [], [], []; nx, ny = 40, 40
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; V.append((x, y, top)); C.append(K._shade(CEILC, light(x, y) - .2 * math.exp(-min(x - x0, x1 - x, y - y0, y1 - y) / .9), M)); U.append((x / 5.3, y / 5.3))
    out = [_mesh("ceiling", V, [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)], R.painted("paint_ceil", PT.worn(), .92, k=1.0), None, C, U)]
    for i, y in enumerate(beams): out.append(block(f"beam{i}", (x1 - x0 - .25, .40, .34), ((x0 + x1) / 2, y, top - .15), W["dark"], None, .04))
    return out


# ---------------------------------------------------------------- machines
def dryer(S, name, parent, loc, M, cloth=3, on=False, text="0:00", seed=0, w=2.14, h=2.84, d=1.80):
    """front-loading dryer on a plinth, front at local y 0 looking to -y. Door hinge on its left"""
    g = empty(name, loc, parent); pl = .24; pz = 1.36; pr = .66; b = empty(f"{name}_case", (0, 0, pl), g); ch = chrome(); dk = pmat("m_gasket", "#1D1917", .55, .1)
    block(f"{name}_plinth", (w - .06, d - .10, pl), (0, d / 2 + .06, pl / 2), pmat("m_plinth", "#3A2A20", .7, .05), g, .02); cabinet(f"{name}_body", w, h, d, (pz, pr), enamel(), b, None)
    # drum
    dr = empty(f"{name}_drum", (0, .16, pz), b); st = texm("m_drum", PT.drum(), 1 / 1.1, .34, .05, .5, (1, .93, .82), metal=.35, spec=.4, dist=.01); turned(f"{name}_cyl", [(.70, 0), (.70, -1.34), (.64, -1.42), (0.001, -1.44)], st, dr)
    for i in range(3): a = rad(90 + 120 * i); block(f"{name}_vane{i}", (.13, 1.30, .17), (.63 * math.cos(a), .70, .63 * math.sin(a)), st, dr, .05, rot=(0, -a + rad(90), 0))
    turned(f"{name}_lip", [(.60, -.06), (.60, .0), (pr + .01, .0)], dk, b, (0, .15, pz)); back = turned(f"{name}_glow", [(.40, 0), (.001, .02)], glow(f"m_drumglow_{name}", "#FFB868", 0.0), b, (0, 1.50, pz))
    l = bpy.data.lights.new(f"{name}_light", "POINT"); l.energy = 26; l.color = (1, .70, .40); l.shadow_soft_size = .14; lo = bpy.data.objects.new(f"{name}_light", l); lo.location = (0, .55, pz + .44); _link(lo, b)
    rs = random.Random(seed + 5); cs = rs.sample(CLOTH, min(cloth, 6)); L = []
    for i in range(cloth): a = (-28, 30, 2, -12, 16)[i % 5]; q = .40 if i < 2 else .12; L.append(crumple(f"{name}_cloth{i}", rs.uniform(.29, .34), cs[i], b, (q * math.sin(rad(a)), .55 + .28 * (i % 3), pz - q * math.cos(rad(a))), seed * 5 + i, .75, rs.uniform(0, 360)))
    # door
    ro = .86; dg = empty(f"door_{name}", (-ro + .02, -.02, pz), b); turned(f"{name}_ring", [(.58, -.05), (.58, .03), (.61, .10), (.67, .145), (.74, .15), (.80, .12), (.845, .05), (.85, -.005), (.58, -.05)], ch, dg, (ro - .02, 0, 0)); turned(f"{name}_ringin", [(.585, -.03), (.545, .02), (.55, .055), (.60, .075)], dk, dg, (ro - .02, 0, 0))
    gl = pmat("glass_port", "#2A1C14", .06, .5, spec=.5); gl.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .16; o = turned(f"{name}_glass", [(.57, .04), (.50, .085), (.36, .125), (.18, .145), (.001, .15)], gl, dg, (ro - .02, 0, 0)); o.visible_shadow = False
    block(f"{name}_handle", (.20, .13, .46), (ro + .70, -.17, 0), ch, dg, .05); block(f"{name}_hinge", (.12, .12, .42), (.0, -.03, 0), steel(), dg, .03)
    # controls
    block(f"{name}_panel", (w - .24, .06, .40), (0, -.012, h - .335), pmat("m_panel", "#5B2A1E", .42, .2, bump=.03), b, .025); z = h - .335
    turned(f"{name}_dial", [(.155, 0), (.155, .03), (.125, .05), (.115, .13), (.0, .14)], plastic("#EFE3CB"), b, (.60, -.04, z), n=40); block(f"{name}_dialm", (.03, .012, .10), (.60, -.186, z + .05), pmat("m_red", "#B2301E", .4, .2), b, .004)
    panel(S, f"timer_{name[-1]}", b, (-.50, -.044, z), .58, .25, text, "screen", .95, pmat("m_black", "#17120F", .4, .2), .025, px=580, thick=.03); lamp = turned(f"{name}_lamp", [(.055, 0), (.055, .02), (.03, .045), (.001, .05)], glow(f"m_lamp_{name}", "#FF9A3C", .05), b, (.02, -.044, z + .05), n=24)
    for i in (0, 1): turned(f"{name}_btn{i}", [(.045, 0), (.045, .03), (.001, .035)], plastic("#EFE3CB"), b, (.20 + .13 * i, -.044, z - .02), n=20)
    block(f"{name}_kick", (w - .44, .02, .26), (0, -.004, .25), enamel("#CFC0A4", "kick"), b, .008)
    for i in range(6): block(f"{name}_slot{i}", (.16, .02, .035), (-.52 + .208 * i, -.012, .25), dk, b, .008)
    S["doors"][name] = dg; S["dryers"][name] = dict(door=dg, drum=dr, case=b, laundry=L, light=lo, lamp=lamp, glow=back, port=(0, pz + pl), root=g, on=False); run(S, name, on); return g


def run(S, name, on=True, text=None):
    """light the drum and the start lamp (still picture); spin() makes it turn"""
    D = S["dryers"][name]; D["on"] = on; e = lambda o, k: setattr(o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", k); e(D["lamp"], 2.2 if on else .05); e(D["glow"], 1.0 if on else .0); D["light"].hide_render = D["light"].hide_viewport = not on
    if text is not None: set_sign(S, "timer_" + name[-1], text)


def _linear(o):
    a = o.animation_data.action if o.animation_data else None
    if a:
        for ly in a.layers:
            for st in ly.strips:
                for bag in st.channelbags:
                    for f in bag.fcurves:
                        for k in f.keyframe_points: k.interpolation = "LINEAR"


def spin(S, name, f0, f1, fps=24, rpm=42):
    """bake a turning drum with tumbling laundry on frames f0..f1"""
    D = S["dryers"][name]; run(S, name, True); w = rpm / 60 * 2 * math.pi / fps; dr = D["drum"]; dr.rotation_euler.y = 0; dr.keyframe_insert("rotation_euler", index=1, frame=f0); dr.rotation_euler.y = w * (f1 - f0); dr.keyframe_insert("rotation_euler", index=1, frame=f1); _linear(dr); pz = D["port"][1] - .24; up = rad(128); T1 = up / w; T2 = .34 * fps
    for i, c in enumerate(D["laundry"]):
        y = c.location.y; r = .36 - .05 * (i % 3); ph = i * (T1 + T2) / len(D["laundry"]); r0 = c.rotation_euler.copy(); top = (r * math.sin(up), pz - r * math.cos(up))
        for f in range(f0, f1 + 1):
            t = (f - f0 + ph) % (T1 + T2)
            if t < T1: a = w * t; x, z = r * math.sin(a), pz - r * math.cos(a)
            else: k = (t - T1) / T2; x = top[0] * (1 - k); z = top[1] + (pz - r - top[1]) * k * k
            c.location = (x, y, z); c.rotation_euler = (r0.x, r0.y - w * (f - f0) * .8, r0.z); c.keyframe_insert("location", frame=f); c.keyframe_insert("rotation_euler", frame=f)


def open_door(S, name, deg=105): S["doors"][name].rotation_euler.z = -rad(deg)
def key_door(S, name, keys):
    """keys = [(frame, degrees open)]"""
    o = S["doors"][name]
    for f, d in keys: o.rotation_euler.z = -rad(d); o.keyframe_insert("rotation_euler", index=2, frame=f)


def washer(S, name, parent, loc, M, w=2.14, h=2.30, d=1.90, seed=0):
    """top-loading washer with a lid on a back hinge, front at local y 0"""
    g = empty(name, loc, parent); en = enamel("#C9CDBB", "sage"); t = empty(f"{name}_t", (0, 0, h), g); t.rotation_euler = (rad(-90), 0, 0); dk = pmat("m_gasket", "#1D1917", .55, .1)
    c = cabinet(f"{name}_body", w, d, h - .05, (d / 2, .66), en, t, None, deep=.10); st = texm("m_drum", PT.drum(), 1 / 1.1, .34, .05, .5, (1, .93, .82), metal=.35, spec=.4, dist=.01); turned(f"{name}_tub", [(.67, -.08), (.67, -1.3), (.001, -1.32)], st, t, (0, 0, d / 2)); turned(f"{name}_agit", [(.30, -1.28), (.16, -1.1), (.12, -.45), (.001, -.42)], plastic("#D9D2C0"), t, (0, 0, d / 2))
    li = empty(f"lid_{name}", (0, d - .28, h + .012), g); block(f"{name}_lid", (w - .40, d - .52, .07), (0, -(d - .52) / 2, .035), en, li, .03); block(f"{name}_grip", (.42, .10, .05), (0, -(d - .55), .055), chrome(), li, .02); S["lids"][name] = li
    block(f"{name}_con", (w - .04, .34, .62), (0, d - .16, h + .28), en, g, .07, taper=(1, .7)); z = h + .32; y = d - .315
    block(f"{name}_pan", (w - .34, .04, .34), (0, y - .02, z), pmat("m_panel", "#5B2A1E", .42, .2, bump=.03), g, .015, rot=(rad(-5), 0, 0))
    for i, x in enumerate((-.62, .0, .62)): turned(f"{name}_dial{i}", [(.115, 0), (.115, .03), (.09, .05), (.085, .11), (.0, .12)], plastic("#EFE3CB"), g, (x, y - .035, z), n=36); block(f"{name}_dm{i}", (.025, .012, .08), (x, y - .16, z + .035), pmat("m_red", "#B2301E", .4, .2), g, .004)
    block(f"{name}_base", (w - .12, d - .2, .06), (0, d / 2, .028), dk, g, .01); block(f"{name}_badge", (.46, .02, .13), (-.62, -.008, h - .34), chrome(), g, .008); return g


def set_marker(S, i, text=None, color=(244, 226, 150)):
    """write a name on the paper marker in place i (0 = first in the queue); None takes it down"""
    q = S["queue"][i]
    if text:
        for n in q["obj"].data.materials[0].node_tree.nodes:
            if n.type == "TEX_IMAGE": n.image = bpy.data.images.load(os.path.join(TEX, PT.marker(text, color) + ".png"), check_existing=True)
    for o in q["root"].children: o.hide_render = o.hide_viewport = not text
    q["text"] = text


def finish(S, M, extra=()):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*M["world"], 1); bg.inputs[1].default_value = M["amb"]
    for k, m in FS._M.items():
        if k.startswith(("paint_", "paper_", "k_", "im_", "m_", "door_")): m.cycles.emission_sampling = "NONE"
    for W_ in S["walls"].values():
        for o in W_.g.children_recursive: o.visible_shadow = False
    for o in list(S["shell"]) + list(extra): o.visible_shadow = False
    return S


def blank(mood): return dict(mood=mood, marks={}, spots={}, tables={}, lanterns={}, screens={}, signs={}, doors={}, lids={}, dryers={}, queue=[], walls={}, hide=[], shell=[], column=[])
def marker_fn(S):
    def mk(name, x, y, rot, z=0.0, **k): S["marks"][name] = dict(pos=(x, y, z), rot=(rot + 180) % 360 - 180, seated=z > 0, **({"seat": z} if z else {}), **k)
    return mk


# ---------------------------------------------------------------- the laundry room
LX0, LX1, LY0, LY1, LTOP, LRAIL = -5.4, 5.4, -6.2, 4.0, 6.6, 3.0
LAMPS = {"lamp_table": (3.7, .2, 5.0), "lamp_dryers": (-.6, .1, 5.35), "lamp_washers": (-3.6, -2.3, 5.1), "lamp_bench": (1.6, -4.1, 5.1)}
DX = (-2.78, -.55, 1.68)


def laundry_room(mood="evening", focus=None, rule="ONE DRYER EACH IF SOMEONE'S WAITING", queue=("NIA", None, None, None), running=("dryer_3",), signs=None, dressed=True):
    M = {**K.MOOD[mood], **MORE[mood]}; W = K.woods(M); S = blank(mood); mk = marker_fn(S); T = dict(notice="LOST SOCKS\nask at 2B", hall="LAUNDRY", timer_1="READY", timer_2="READY", timer_3="24:00"); T.update(signs or {}); S.update(size=(LX0, LX1, LY0, LY1, LTOP), focus=focus)
    def light(p):
        t = .30 + .10 * (1 - p.z / LTOP) + .05 * _blot((p.x + p.y) * .9, p.z * .9, 2)
        for x, y, z in LAMPS.values(): d = Vector((x, y, z)) - p; h = math.hypot(d.x, d.y); t += .62 * _smooth(-.7, 1.3, d.z) * math.exp(-(h / (1.7 + .55 * max(0, d.z))) ** 2) * math.exp(-max(0, d.z) / 6) + .10 * math.exp(-(h * h + d.z ** 2) / 6)
        return t + M["winpool"] * math.exp(-((p.x + .55) ** 2 + (p.y - 1) ** 2 * .3 + (p.z - 4.2) ** 2) / 14)
    tile = texm("m_walltile", PT.tiles("walltile", ((112, 142, 126),), 6, 12, (176, 158, 130), .07, brick=True, var=.10, wear=.10, seed=4), 1 / 3.0, .22, .35, .5, emit=M["tile"]); mkw = lambda n, a, b, holes: S["walls"].__setitem__(n, Side(n, a, b, M, W, holes, LTOP, LRAIL, tile, light)) or S["walls"][n]
    wu = (DX[0] - .75 - LX0, DX[2] + .75 - LX0, 4.62, 5.98); n = mkw("n", (LX0, LY1), (LX1, LY1), [wu]); e = mkw("e", (LX1, LY1), (LX1, LY0), []); s = mkw("s", (LX1, LY0), (LX0, LY0), [(7.5, 9.8, 0, 5.0)]); w = mkw("w", (LX0, LY0), (LX0, LY1), [])
    block("floor", (LX1 - LX0 + 14, LY1 - LY0 + 14, .2), (0, -1.1, -.1), texm("m_floor", PT.tiles("floor", ((206, 176, 134), (112, 60, 38)), 8, 8, (84, 58, 42), .035, checker=True, var=.09, wear=.16, seed=8, n=2048), 1 / 7.2, .30, .25, .35, emit=.02 * M["gain"]), None, 0)
    S["shell"] += ceiling(S, LX0, LX1, LY0, LY1, LTOP, M, W, lambda x, y: .34 + .06 * _blot(x * .5, y * .5, 3) + sum(.20 * math.exp(-((x - a) ** 2 + (y - b) ** 2) / 4) for a, b, z in LAMPS.values()), (1.9, -2.6))
    n.window(*wu, mood); s.street(6.9, 10.4, -.2, 5.6, mood, 2.2)
    # hall behind the door: warm painted wall instead of the street
    for o in list(s.g.children):
        if "street" in o.name: o.data.materials.clear(); o.data.materials.append(glow("m_hall", "#C98A52", .62 * M["gain"]))
    S["doors"]["hall"] = K.door("hall", s, 7.5, 9.8, 5.0); panel(S, "hall", S["doors"]["hall"], (1.13, -.02, 3.55), 1.25, .36, T["hall"], "red", .25, None)
    # dryers with silver ducts
    fr = LY1 - .30 - 1.80; st = pmat("m_duct", "#B4AAA0", .34, .05, metallic=.65, bump=.10, bscale=9)
    for i, x in enumerate(DX):
        nm = f"dryer_{i + 1}"; S["hide"].append(dryer(S, nm, None, (x, fr, 0), M, (2, 0, 4)[i], nm in running, T[f"timer_{i + 1}"], i + 1)); tube(f"duct{i}", [(x + .45, LY1 - .62, 3.02), (x + .45, LY1 - .62, 3.95), (x + .45, LY1 + .1, 3.95)], .27, st, None, .07, .055, 28, .40); FS.ring(f"ductr{i}", .31, .045, st, None, (x + .45, LY1 - .05, 3.95), "Y")
        mk(nm, x, fr - 1.35, 180); mk(nm + "_left", x - 1.0, fr - 1.45, 150); mk(nm + "_right", x + 1.0, fr - 1.45, -150); mk(nm + "_front", x, fr - 1.45, 0); S["spots"][f"basket_{i + 1}"] = (x, fr - .75, 0); S["spots"][nm + "_drum"] = (x, fr + .6, 1.60); S["spots"][nm + "_handle"] = (x + .72, fr - .2, 1.60); S["spots"][nm + "_top"] = (x, fr + .8, 3.08)
    # folding table, rule sign and queue strip on the east wall
    ty = .15; tx = LX1 - .92; t = R.table("table_folding", (tx, ty), (3.5, 1.55), 90, "brown", TABLE_Z, .2, .16); S["tables"]["folding"] = dict(pos=(tx, ty, TABLE_Z), size=(3.5, 1.55), rot=90, z=TABLE_Z, obj=t); S["hide"].append(t)
    for o in t.children:
        if "_leg" in o.name or "_foot" in o.name: bpy.data.objects.remove(o)
    for a in (-1, 1):
        for b in (-1, 1): E.cyl("table_leg", .055, TABLE_Z - .15, (a * 1.55, b * .58, (TABLE_Z - .15) / 2), steel(), t, seg=16)
        E.cyl("table_bar", .04, 1.16, (a * 1.55, 0, .5), steel(), t, rot=(rad(90), 0, 0), seg=12)
    u = LY1 - ty; panel(S, "rule", e.g, (u, -.02, 4.33), 2.55, 1.62, rule, "menu", .34 * M["gain"] ** .7, W["dark"], .10, px=1600); g = panel(S, "queue", e.g, (u, -.10, 2.92), 2.55, .91, "", "wood", .20 * M["gain"] ** .7, W["dark"], .06, PT.strip(), 1800)
    for i in range(4):
        q = empty(f"marker_{i + 1}", ((i - 1.5) * 2.55 / 4, -.085, -.06), g); im = PT.marker("NIA"); m = FS.imgmat(f"paper_mark{i}", os.path.join(TEX, im + ".png"), .8, False, 0, .30 * M["gain"] ** .7); a, b = .235, .29; o = _mesh(f"marker_{i + 1}_paper", [(-a, 0, -b), (a, -.01, -b), (a, 0, b), (-a, 0, b)], [(0, 1, 2, 3)], m, q, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); q.rotation_euler = (0, rad((2, -3, 1.5, -2)[i]), 0)
        E.cyl(f"marker_{i + 1}_pin", .035, .03, (0, -.02, b - .06), pmat("m_red", "#B2301E", .4, .2), q, rot=(rad(90), 0, 0), seg=16, bevel=.01); S["queue"].append(dict(root=q, obj=o, text=None)); p = e.world(u + (i - 1.5) * 2.55 / 4, -.20, 2.86); S["spots"][f"queue_{i + 1}"] = tuple(p); set_marker(S, i, queue[i] if i < len(queue) else None)
    S["spots"].update(timer=(tx - .15, ty + .55, TABLE_Z), timer_sign=(tx + .25, ty - 1.25, TABLE_Z), table=(tx, ty, TABLE_Z), floor_mid=(-.6, -1.2, 0))
    # washers on the west wall
    for i, y in enumerate((-.35, -2.62)):
        nm = f"washer_{i + 1}"; S["hide"].append(washer(S, nm, w.g, (y - LY0, -.26 - 1.90, 0), M)); mk(nm, LX0 + 2.16 + 1.3, y, -90); S["spots"][nm + "_top"] = (LX0 + 1.2, y, 2.4)
    # bench and cork board
    bu = 3.3; g = empty("bench", (bu, 0, 0), s.g); S["hide"].append(g)
    for i in range(4): block(f"bench_slat{i}", (4.3, .29, .11), (0, -.42 - .32 * i, SEAT - .20), W["panel"], g, .03)
    for a in (-1.8, 1.8): block(f"bench_leg{a}", (.13, 1.15, SEAT - .28), (a, -.90, (SEAT - .28) / 2), steel(), g, .02)
    block("bench_cushion", (4.1, 1.20, .16), (0, -.90, SEAT - .07), R.leather(), g, .07, 4)
    for i, q in enumerate((-1.25, .0, 1.25)): p = s.world(bu + q, -.95); mk(f"bench_{i + 1}", p.x, p.y, 180, SEAT)
    # walking marks
    for nm, x, y, r in (("table", tx - 1.75, ty, 90), ("table_left", tx - 1.75, ty + 1.0, 90), ("table_right", tx - 1.75, ty - 1.2, 90), ("table_front", tx - 1.2, ty - 2.6, 20), ("wait_left", -1.1, -1.9, 20), ("wait_right", 1.9, -1.9, -20), ("centre", .2, -2.0, 0), ("door_hall", -3.25, -4.7, 0), ("door_hall_out", -3.25, -7.4, 180), ("corner", 3.3, -3.0, -40), ("open_left", -2.2, .05, 25), ("open_right", 1.25, .05, -25)): mk(nm, x, y, r)
    pipes(S, n, w, e, M)
    if dressed: dress(S, n, e, s, w, M, W, fr, T)
    for nm, (x, y, z) in LAMPS.items(): pendant(S, nm, x, y, z, LTOP, M)
    if mood == "day": l = bpy.data.lights.new("sun_n", "AREA"); l.energy = 520; l.shape = "RECTANGLE"; l.size = 5; l.size_y = 1.3; l.color = (.95, .97, 1.0); o = bpy.data.objects.new("sun_n", l); o.location = ((wu[0] + wu[1]) / 2, -.3, 5.3); o.rotation_euler = (rad(-55), 0, 0); _link(o, n.g); o.visible_camera = False
    S["screens"].update({k: v["obj"] for k, v in S["signs"].items()}); return finish(S, M)


def pipes(S, n, w, e, M):
    """copper water lines to the washers, a big drain and the water heater in the corner"""
    cu = pmat("m_copper", "#B06A3E", .30, .15, metallic=.75, bump=.05, bscale=5); iron = pmat("m_iron", "#6B5A4A", .55, .08, metallic=.2, mottle=.12); g = empty("pipes")
    x = LX0 + .22; ct = [("hot", [(x, LY1 - .25, 5.72), (x, -4.9, 5.72)]), ("cold", [(x, LY1 - .25, 5.38), (x, -4.9, 5.38)]), ("main", [(LX0 + .2, 2.95, LTOP - .55), (LX1 - 1.0, 2.95, LTOP - .55), (LX1 - 1.0, 2.95, 4.5)]), ("drain", [(LX0 + .34, 3.55, 0), (LX0 + .34, 3.55, LTOP)])]
    for k, p in ct: tube(f"pipe_{k}", p, {"main": .10, "drain": .19}.get(k, .06), iron if k == "drain" else cu, g, round_=.35)
    for i, y in enumerate((-.35, -2.62)):
        for q, (dy, z, c) in enumerate(((-.22, 5.72, "#B2301E"), (.22, 5.38, "#2F6F8E"))): tube(f"pipe_d{i}{q}", [(x, y + dy, z), (x, y + dy, 3.55)], .045, cu, g); E.cyl(f"valve_{i}{q}", .075, .16, (x, y + dy, 3.55), pmat("m_brass", "#B98A4A", .3, .1, metallic=.7), g, seg=18, bevel=.02); FS.ring(f"valve_w{i}{q}", .10, .024, pmat("m_v" + c, c, .4, .2), g, (0, 0, 0), "Y").location = (x + .16, y + dy, 3.60); bpy.data.objects[f"valve_w{i}{q}"].rotation_euler = (0, 0, rad(90)); tube(f"hose_{i}{q}", [(x, y + dy, 3.48), (x + .02, y + dy * .9, 3.1), (x + .10, y + dy * .6, 2.6)], .05, pmat("m_h" + c, c, .55, .1), g, round_=.2)
    for y in (3.0, .9, -1.5, -3.9): 
        for z in (5.72, 5.38): block("pipe_clip", (.20, .07, .17), (LX0 + .12, y, z), iron, g, .01)
    for i, (y, z) in enumerate(((3.55, 1.1), (3.55, 4.6))): E.cyl(f"drain_c{i}", .235, .18, (LX0 + .34, y, z), iron, g, seg=28, bevel=.02)
    hx, hy = LX1 - 1.05, LY1 - .98; h = empty("heater", (hx, hy, 0)); en = enamel("#C7623F", "coral"); turned("heater_tank", [(.001, 0), (.70, 0), (.74, .05), (.74, 3.75), (.66, 3.90), (.30, 4.02), (.001, 4.04)], en, h, (0, 0, .22), (0, 0, 0))
    for z in (.75, 3.35): FS.ring(f"heater_b{z}", .745, .03, chrome(), h, (0, 0, z + .22), "Z")
    for a in (45, 135, 225, 315): E.cyl("heater_foot", .06, .26, (.5 * math.cos(rad(a)), .5 * math.sin(rad(a)), .13), steel(), h, seg=12)
    q = empty("heater_front", (0, 0, 0), h); q.rotation_euler = (0, 0, rad(-28)); turned("heater_gauge", [(.17, 0), (.17, .06), (.14, .075), (.13, .06), (.001, .06)], chrome(), q, (0, -.72, 2.75), n=36); turned("heater_face", [(.125, .066), (.001, .067)], plastic("#EFE3CB"), q, (0, -.72, 2.75), n=30); block("heater_needle", (.02, .01, .10), (.02, -.796, 2.79), pmat("m_red", "#B2301E", .4, .2), q, .003, rot=(0, rad(35), 0))
    block("heater_lab", (.50, .02, .62), (0, -.745, 1.9), plastic("#E9DFCB"), q, .008); S["hide"].append(h); S["pipes"] = g


def dress(S, n, e, s, w, M, W, fr, T):
    """lived-in things: soap, towels, a plant, a radio, notes, hooks, mop"""
    y = fr + .75; z = 3.085; g = empty("dress")
    bottle("soap1", "jug", g, (DX[0] - .55, y - .25, z), 8); bottle("soap2", "soft", g, (DX[0] + .05, y - .1, z), -10); towels("fold1", ("#E3D6BC", "#C9573A", "#3F6F8C", "#D9A03C"), g, (DX[1] - .48, y - .25, z), rot=6); basket("top_basket", "#D79A32", g, (DX[2] - .28, y - .12, z), 4, .5, 1.25, .85, .62, 3)
    # radio
    rx = DX[1] + .42 - .02; block("radio", (.86, .34, .52), (rx + .1, y - .45, z + .26), W["panel"], g, .07, 4); block("radio_g", (.40, .02, .34), (rx - .06, y - .625, z + .26), fabric("#D9A03C"), g, .01); turned("radio_k", [(.09, 0), (.08, .06), (.001, .065)], plastic("#EFE3CB"), g, (rx + .36, y - .62, z + .34), n=28); turned("radio_k2", [(.05, 0), (.045, .05), (.001, .055)], plastic("#EFE3CB"), g, (rx + .36, y - .62, z + .15), n=24)
    # plant on the window sill
    p = empty("plant", (LX0 + .85 + 3.0, LY1 - .26, 4.60), g); p.scale = (.78,) * 3; p.location.x = DX[0] - .35; turned("plant_pot", [(.001, 0), (.16, 0), (.22, .34), (.25, .34), (.25, .40), (.20, .40), (.19, .33), (.001, .33)], pmat("m_terra", "#B4623C", .8, 0, mottle=.1), p, rot=(0, 0, 0), n=36); r = random.Random(3); lf = pmat("m_leaf", "#5C7F45", .45, .1, mottle=.12, sss=.1)
    for i in range(22):
        a = r.uniform(0, 6.28); q = r.uniform(.12, .36); zz = .42 + r.uniform(0, .42) - q * .5; o = E.sphere(f"leaf{i}", .13, (q * math.cos(a), q * math.sin(a) * .6 - .05, zz), lf, p, scale=(1, .62, .16), seg=12); o.rotation_euler = (r.uniform(-.5, .5), r.uniform(-.7, .3), a)
    # table: folded shirts and soap
    tb = S["tables"]["folding"]; x, ty, tz = tb["pos"]; towels("fold2", ("#3F6F8C", "#E3D6BC", "#8C4A5A"), g, (x + .12, ty + 1.22, tz), .9, .8, 94); bottle("soap3", "box", g, (x + .42, ty + .52, tz), -84, .85)
    # notes on cork over the bench, coat hooks by the door
    c = empty("cork", (3.3, -.02, 4.35), s.g); block("cork_b", (2.7, .06, 1.7), (0, -.03, 0), texm("m_cork", PT.cork(), 1 / 2.2, .95, 0, emit=.12 * M["gain"]), c, 0)
    for a, b, q, r_ in ((2.86, .10, 0, .90), (2.86, .10, 0, -.90), (.10, 1.9, 1.38, 0), (.10, 1.9, -1.38, 0)): block("cork_f", (a, .10, b), (q, -.05, r_), W["dark"], c, .02)
    panel(S, "notice", c, (-.62, -.03, .12), 1.0, 1.15, T["notice"], "paper", .28 * M["gain"] ** .7, None, img=None, px=800)
    for i, (k, q, zz, h, tl) in enumerate((("flower", .28, .30, .74, 3), ("landscape", .82, -.38, .52, -3), ("circ", .98, .42, .62, 2))):
        a = X.poster(k); im = bpy.data.images.load(os.path.join(TEX, a + ".png"), check_existing=True); wd = h * im.size[0] / im.size[1]; f = R.framed(f"note{i}", a, (q, -.075 + .05 - .012 * i, zz), wd, h, c, 0, False, 0, .1, R.paper_mat(a, round(.42 * M["gain"] ** .8, 3))); f.rotation_euler = (0, rad(tl), 0)
    block("hook_rail", (1.5, .08, .22), (6.45, -.06, 3.9), W["dark"], s.g, .02)
    for i in range(3): tube(f"hook{i}", [(5.95 + .5 * i, -.08, 3.92), (5.95 + .5 * i, -.26, 3.86), (5.95 + .5 * i, -.28, 4.0)], .025, pmat("m_brass", "#B98A4A", .3, .1, metallic=.7), s.g, round_=.08)
    # wall shelf over the washers
    u = -1.45 - LY0; block("shelf", (3.6, .62, .10), (u, -.40, 4.35), W["dark"], w.g, .02)
    for a in (-1.4, 1.4): block("shelf_b", (.10, .50, .10), (u + a, -.33, 4.22), W["dark"], w.g, .02)
    bottle("soap4", "soft", w.g, (u - 1.35, -.42, 4.405), 6); bottle("soap5", "jug", w.g, (u - .70, -.42, 4.405), -6); towels("fold3", ("#6D8C62", "#E3D6BC", "#C9573A"), w.g, (u + .2, -.42, 4.405), .85, .5, 2); bottle("soap6", "box", w.g, (u + 1.15, -.42, 4.405), 5)
    # mop and bucket between dryers and washers
    b = empty("mop", (LX0 + .95, 2.75, 0), g); turned("bucket", [(.001, .03), (.34, .03), (.42, .66), (.45, .66), (.45, .70), (.40, .70), (.33, .08)], plastic("#D79A32"), b, rot=(0, 0, 0), n=40); tube("mop_stick", [(0, 0, .3), (-.30, .55, 4.1)], .045, W["post"], b); S["hide"].append(b)


# ---------------------------------------------------------------- camera help
def clear_view(S, cams, targets, near=1.5, keep=(), head=.7):
    """same job as set_kit.clear_view for these rooms: walls, lamps and furniture between camera and faces stop being visible to the camera"""
    bpy.context.view_layer.update(); cams = [Vector(c) for c in cams]; targets = [Vector(t) for t in targets]; out = []; rays = [(c, t) for c in cams for t in targets]; top = S["size"][4]
    def off(o):
        for q in K._tree(o):
            if q.type != "LIGHT": q.visible_camera = False
        out.append(o.name)
    for W_ in S["walls"].values():
        if any((c - W_.a).dot(W_.inn) < .35 for c in cams): off(W_.g)
    if any(c.z > top - .1 for c in cams): [off(o) for o in S["shell"]]
    for n, g in S["lanterns"].items():
        p = g.matrix_world.translation
        for c, t in rays:
            d = t - c; k = (p - c).dot(d) / d.length_squared
            if n not in keep and ((p - c).length < near + .7 or (0 < k < .97 and (p - c - d * k).length < .75 + head * k)): off(g); break
    for o in S["hide"]:
        if o.name in keep or o.name in out: continue
        lo, hi = K._box(o); d = min(math.sqrt(sum(max(lo[k] - c[k], 0, c[k] - hi[k]) ** 2 for k in range(3))) for c in cams); hit = any(all(lo[k] - .05 < p[k] < hi[k] + .05 for k in range(3)) for c, t in rays for p in [c.lerp(t, i / 60) for i in range(1, 60)] if (p - t).length > .9)
        if d < .3 or hit: off(o)
    return out
