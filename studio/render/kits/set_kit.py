"""set_kit.py - the whole restaurant as one real room. Looks right from any camera, for any story.

    Light the actors with set_kit.light(S, cam, head) and nothing else strong.
S = restaurant(mood="evening"|"day"|"rush"|"closed"|"night", focus=None|mark name|(x, y), pennant="YALE", signs={}, layout="booth4"|"hero", ceil=7.0, dressed=True, chairs="auto"|"down"|"up")

layout "booth4": Booth Four under the pennant, open on its right so that somebody can walk up to the wall. "hero": the closed U booth of F1-F3 (use ceil=5.8 for that 16:9 look).
S["spots"][name] = (x, y, z): places for props (sign = on the wall under the pennant, printer, counter_phone, bag, register on the counter; phone = the wall phone).
S["phone"] = dict(obj, handset), S["doors"]["street"]: + degrees swings out to the street, at most 85.

Soft light on walls and ceiling is computed once from lamp positions in the ROOM (never from the camera) and stored in vertex colours.
World: floor z 0, ceiling 7.0 or as asked, room x -14..14, y -13..11. North (+y) is behind the pennant column, kitchen on the west wall, street door in the south wall.
S["marks"][name] = dict(pos=(x, y, z), rot=deg, seated=bool). z is 0 when standing, the seat's height when seated; pos is the hips' x, y. rot 0 faces -Y.
S["tables"][name] = dict(pos, size, rot, z). S["lanterns"][name], S["screens"][name], S["signs"][slot], S["doors"][name] (turn .rotation_euler.z), S["walls"][n|e|s|w].
REUSE for other rooms (all sizes, lamps and colours are arguments): MOOD, woods(M), wall_light(...), Wall(...), ceiling(...), can_lights(...), window_light(...),
seal(S) , signboard(...), clone(...), clear_view(...). lamps = [(x, y, z, radius)] glowing things, downs = [(x, y)] ceiling spots. Palettes are 5 graded 8-bit colours,
dark to light, exactly as they should look in the finished frame.
clear_view(S, cams, targets) hides walls, lanterns and furniture that stand between camera and actors. set_sign(S, slot, text) changes any text later."""
import math, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (H, os.path.join(H, "skill", "scripts")) if p not in sys.path]
import bpy
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, room as R, props_a as P, set_tex as X
from brick_engine import empty, hexc, _link
from figure_sculpt import pmat, imgmat, block, plate, _finish, TEX
rad = math.radians
CEIL = 5.8; X0, X1, Y0, Y1 = -14.0, 14.0, -13.0, 11.0; RAIL = 2.62; COL = (.9, 4.15); TABLE_Z = 1.84; SEAT = 1.3
MOOD = {   # paint gain + tint, level offset, ceiling spots, lantern glow, world, window glow, wood self-light; rig = key, fill, rim, tint of the light on people
    "evening": dict(gain=1.0, tint=(1, 1, 1), lvl=0.0, down=1.0, lan=1.0, world=(.62, .42, .28), amb=.36, win=.95, wood=.10, kit=1.0, rig=(500, 640, 280, (1, 1, 1))),
    "day": dict(gain=1.18, tint=(.96, 1.06, 1.20), lvl=.12, down=.55, lan=.82, world=(.74, .64, .52), amb=.40, win=1.2, wood=.12, kit=1.05, rig=(570, 680, 250, (.98, 1.0, 1.07))),
    "rush": dict(gain=1.10, tint=(1.03, 1.0, .94), lvl=.05, down=1.0, lan=1.05, world=(.66, .42, .26), amb=.38, win=.95, wood=.12, kit=1.0, rig=(530, 670, 300, (1, .985, .95))),
    "closed": dict(gain=.50, tint=(1.05, .93, .82), lvl=-.02, down=.16, lan=.16, world=(.60, .36, .22), amb=.30, win=.60, wood=.05, kit=.30, rig=(560, 640, 300, (1, .94, .84))),
    "night": dict(gain=.40, tint=(.95, .92, 1.0), lvl=-.08, down=.28, lan=.92, world=(.50, .36, .30), amb=.30, win=.60, wood=.035, kit=.7, rig=(480, 520, 320, (1, .95, .90)))}
WALL = ((88, 36, 12), (130, 60, 24), (158, 82, 37), (193, 115, 62), (230, 160, 100)); CEILC = ((70, 30, 11), (100, 48, 19), (124, 66, 31), (145, 83, 45), (172, 108, 64))
HIGH = ((1.95, -.7, 6.32, .27), (2.75, 1.55, 6.18, .24), (-.55, -1.9, 6.42, .22), (-3.1, -.4, 6.25, .25), (-5.3, -8.6, 6.30, .27), (-8.0, -7.4, 6.42, .23), (-9.3, 2.7, 6.30, .26), (-9.1, -1.2, 6.42, .23), (-7.7, -5.5, 6.28, .24), (-4.6, -5.0, 6.45, .22), (5.2, -5.0, 6.35, .25), (8.6, 4.6, 6.35, .25))      # small ones under a tall ceiling
STREET = {"rush": "day", "closed": "night"}
FOCUS = {"booth4": (.15, 0), "hero": (.9, 0), "table3": (-6.2, -3.9), "counter": (-10.9, 1.7), "door": (-6.7, -9.5), "wall": (-3.6, -11)}
LANTERNS = ((-1.75, .9, 5.12, .58), (3.75, 1.2, 5.10, .50), (-3.9, 5.5, 4.40, .45), (5.0, 5.7, 4.92, .45), (-6.5, 9.2, 4.40, .42), (5.3, 9.3, 4.40, .42), (12.2, 6.2, 4.40, .44), (12.2, .8, 4.40, .44), (12.2, -4.6, 4.40, .44), (12.2, -10, 4.40, .44),
            (-8.6, 6.3, 5.0, .50), (-8.6, .3, 5.0, .50), (-6.2, -3.7, 5.05, .52), (-2.6, -10.4, 4.40, .45), (5.3, -10.2, 4.40, .45), (-11.2, -10.6, 4.40, .42), (7.9, -1.6, 5.12, .48))
DOWNS = ((-4.2, -1.6), (4.6, -3.2), (.6, -7.6), (-9.0, -6.4), (9.0, 3.4), (9.2, -8.2), (-3.4, 7.2), (3.0, 7.2), (-9.4, 3.6))


# ---------------------------------------------------------------- painted light (room space only)
_RAMP = {}
def _ramp(tab, t):
    t = max(0, min(.9999, t)) * (len(tab) - 1); i = int(t); k = t - i
    if tab not in _RAMP: _RAMP[tab] = [R.ungrade(c, 960, 540) for c in tab]
    return [a + (b - a) * k for a, b in zip(_RAMP[tab][i], _RAMP[tab][i + 1])]


def _blot(x, y, s=0): return (math.sin(x * 1.31 + 2.1 * math.sin(y * .83 + s)) + math.sin(y * 1.72 + 1.7 * math.sin(x * .91 + 2 * s)) + .6 * math.sin(3.1 * x + 1.3 * y + s) * math.sin(2.3 * y - x)) / 2.6
def _lamps(mood, layout="booth4"): L = [(-2.02, 1.0, 5.55, .58)] + list(LANTERNS[1:]) if layout == "booth4" else list(LANTERNS); L = L[:1] + [(a, b, c + .42, q) for a, b, c, q in L[1:]] if CEIL > 6.6 else L; L += list(HIGH) if CEIL > 6.6 else []; return L[:1] if mood == "closed" else L
def _smooth(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def wall_light(u, z, length, ceil, spots, near, seed=0, base=.24):
    """light level 0..1 at a point of a wall: soft bounce from below, one scallop per washer lamp in `spots`, the glow of `near` lamps [(u, distance, z, radius)], dark corners"""
    dz = ceil + .25 - z; t = base + .20 * (1 - z / ceil) + .055 * _blot(u * .9, z * .9, seed)
    for q in spots: t += .46 * math.exp(-((u - q) / (.42 + .36 * dz)) ** 2) * _smooth(.25, 1.0, dz) * math.exp(-max(0, dz - 1) / 3.4)
    for q, dd, lz, r in near: t += .26 * r / .45 * math.exp(-((u - q) ** 2 + (z - lz) ** 2 + dd * dd) / 5.5)
    return t - .16 * math.exp(-min(u, length - u) / .7) - .10 * _smooth(ceil - .9, ceil, z)


def _shade(tab, t, M): return [c * M["gain"] * k for c, k in zip(_ramp(tab, t + M["lvl"]), M["tint"])] + [1]


def _mesh(name, V, F, mat, parent, cols=None, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    if uv:
        q = me.uv_layers.new(name="UVMap").data
        for l in me.loops: q[l.index].uv = uv[l.vertex_index]
    else: FS._uvbox(me)
    if cols: me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", [v for c in cols for v in c])
    return _finish(name, me, mat, parent)


def lit(name, img, tiles, rough=.5, coat=.1, rot=0, tint=1.0, emit=.1): return R.baked(name, img, tiles, rough, coat, rot, .35, emit, tint)
def woods(M):
    e = M["wood"]; w = lambda n, rot, t, k=1.0: lit("k_" + n, "wood_col", 1 / 3.2, .55, .07, rot, t, e * k)
    return dict(col=w("col", 0, 1.0), dark=w("dark", 90, (.40, .33, .28), 1.6), darkz=w("darkz", 0, (.40, .33, .28), 1.6), crown=w("crown", 90, (.27, .20, .16), 1.6), post=w("post", 0, (.62, .50, .42), 1.2), panel=w("panel", 0, (.56, .46, .39), 1.4))


# ---------------------------------------------------------------- walls
class Wall:
    """a painted wall from floor point a to b (go clockwise round the room). local x runs along it, local -y points into the room.
    holes = [(u0, u1, z0, z1)], lamps = [(x, y, z, r)] that glow on it, palette = 5 colours, rail = height of the wood panelling (0 = none), washers = metres between ceiling washers (0 = none)"""
    def __init__(s, name, a, b, M, W, holes=(), lamps=(), ceil=CEIL, rail=RAIL, palette=WALL, washers=3.1, base=.24):
        s.name, s.M, s.W, s.lamps, s.ceil, s.rail, s.pal, s.wash, s.base = name, M, W, lamps, ceil, rail, palette, washers, base; d = Vector((b[0] - a[0], b[1] - a[1], 0)); s.len = d.length; s.ang = math.atan2(d.y, d.x); s.g = empty(f"wall_{name}", (a[0], a[1], -.006 if abs(d.y) > abs(d.x) else 0)); s.g.rotation_euler = (0, 0, s.ang); s.a = Vector((a[0], a[1], 0)); s.d = d.normalized(); s.inn = Vector((s.d.y, -s.d.x, 0)); s.holes = holes
        s.build()

    def world(s, u, y=0, z=0): return s.a + s.d * u - s.inn * y + Vector((0, 0, z))

    def build(s):
        def cuts(lo, hi, step, extra):
            q = sorted({lo, hi, *[e for e in extra if lo < e < hi]}); out = []
            for a, b in zip(q, q[1:]): n = max(1, round((b - a) / step)); out += [a + (b - a) * i / n for i in range(n)]
            return out + [hi]
        CEIL, RAIL = s.ceil, s.rail; U = cuts(0, s.len, .24, [h[i] for h in s.holes for i in (0, 1)]); Z = cuts(0, CEIL + .05, .24, [h[i] for h in s.holes for i in (2, 3)]); nu = len(U); near = []
        n = max(2, round((s.len - 1.6) / s.wash)) if s.wash else 0; spots = [.8 + (s.len - 1.6) * (i + .5) / n for i in range(n)]      # the wall washers' scallops
        for x, y, z, r in s.lamps:
            v = Vector((x, y, 0)) - s.a; dd = v.dot(s.inn)
            if dd < 6: near.append((v.dot(s.d), dd, z, r))
        V = [(u, 0, z) for z in Z for u in U]; K = [_shade(s.pal, wall_light(u, z, s.len, CEIL, spots, near, ord(s.name[0]), s.base), s.M) for u, _, z in V]
        F = []
        for j in range(len(Z) - 1):
            for i in range(nu - 1):
                cu, cz = (U[i] + U[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
                if not any(a < cu < b and c < cz < d for a, b, c, d in s.holes): F.append((j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i))
        _mesh(f"wall_{s.name}_paint", V, F, R.painted("paint_wall"), s.g, K); W = s.W; low = sorted((h[0] - .14, h[1] + .14) for h in s.holes if h[2] < 1); e = 0; runs = []
        for a, b in low + [(s.len, 0)]: runs.append((e, a)); e = b
        for i, (a, b) in enumerate(runs if RAIL else ()):      # panelled wainscot, rail, skirting
            if b - a < .1: continue
            m, w = (a + b) / 2, b - a; nm = f"wall_{s.name}_"; block(f"{nm}wain{i}", (w, .10, RAIL - .1), (m, -.05, (RAIL - .1) / 2), W["panel"], s.g, 0); block(f"{nm}rail{i}", (w, .22, .17), (m, -.12, RAIL), W["dark"], s.g, .03); block(f"{nm}railb{i}", (w, .15, .07), (m, -.085, RAIL - .20), W["dark"], s.g, .015); block(f"{nm}skirt{i}", (w, .16, .30), (m, -.09, .15), W["dark"], s.g, .02)
            k = max(1, round(w / 1.55))
            for j in range(k + 1): block(f"{nm}st{i}_{j}", (.13, .05, RAIL - .62), (a + .08 + (w - .16) * j / k, -.12, .30 + (RAIL - .62) / 2 + .02), W["darkz"], s.g, .012)
        block(f"wall_{s.name}_crown", (s.len, .30, .26), (s.len / 2, -.15, CEIL - .12), W["crown"], s.g, .05); block(f"wall_{s.name}_crownb", (s.len, .17, .12), (s.len / 2, -.085, CEIL - .31), W["crown"], s.g, .03)

    def post(s, u, w=.55): block(f"wall_{s.name}_post", (w, .42, s.ceil - .02), (u, -.21, s.ceil / 2 - .01), s.W["post"], s.g, .04); block(f"wall_{s.name}_cap", (w + .14, .52, .22), (u, -.26, s.ceil - .42), s.W["crown"], s.g, .03)

    def pic(s, kind, u, z, h, frame=0, tilt=0):
        n = X.poster(kind); im = bpy.data.images.load(os.path.join(TEX, n + ".png"), check_existing=True); w = h * im.size[0] / im.size[1]
        g = R.framed(f"wall_{s.name}_{kind}_{u:.1f}", n, (u, 0, z), w, h, s.g, 0, bool(frame), 0, frame, R.paper_mat(n, round(.52 * s.M["gain"] ** .8, 3)))
        for o in g.children:      # sheets lie close to the wall
            if "_img" in o.name: o.location.y = -.03 if frame else -.018
        g.rotation_euler = (0, rad(tilt), 0); return g

    def round_pic(s, kind, u, z, r):
        n = X.poster(kind); V = [(0, 0, 0)] + [(r * math.cos(a), 0, r * math.sin(a)) for a in [i * math.pi / 24 for i in range(48)]]; o = _mesh(f"wall_{s.name}_{kind}", V, [(0, i + 1, (i + 1) % 48 + 1) for i in range(48)], R.paper_mat(n, round(.52 * s.M["gain"] ** .8, 3)), s.g, None, [(.5 + v[0] / r * .487, .5 + v[2] / r * .487) for v in V]); o.location = (u, -.05, z)
        FS.ring(f"wall_{s.name}_{kind}_rim", r, .035, pmat("fu_rim", "#6E1410", .5, .1), s.g, (u, -.045, z), "Y")

    def frame(s, a, b, c, d, t=.17, deep=.34, sill=True):
        W = s.W
        for u in (a - t / 2, b + t / 2): block(f"wall_{s.name}_jamb", (t, deep, d - c), (u, .02, (c + d) / 2), W["darkz"], s.g, .02)
        block(f"wall_{s.name}_head", (b - a + 2 * t + .06, deep + .05, t), ((a + b) / 2, .02, d + t / 2), W["dark"], s.g, .02)
        if sill: block(f"wall_{s.name}_sill", (b - a + 2 * t + .10, deep + .22, t * .8), ((a + b) / 2, -.04, c - t * .4), W["dark"], s.g, .025)

    def window(s, a, b, c, d, mood):
        """timber lattice window on to the street"""
        s.frame(a, b, c, d); m = s.W["darkz"]; w = b - a
        def bar(x0, x1, z0, z1, t=.06, y=.05): block(f"wall_{s.name}_bar", (x1 - x0 if x1 > x0 else t, .055, z1 - z0 if z1 > z0 else t), ((x0 + x1) / 2, y, (z0 + z1) / 2), m, s.g, .008)
        n = max(2, round(w / 1.5))
        for i in range(1, n): bar(a + w * i / n, a + w * i / n, c, d, .10)
        bar(a, b, d - .62, d - .62, .08, .052)
        for i in range(n):         # a little fret on top of each pane
            x0, x1 = a + w * i / n, a + w * (i + 1) / n; q = (x1 - x0) / 3; bar(x0 + q, x0 + q, d - .62, d, .045, .054); bar(x1 - q, x1 - q, d - .62, d, .045, .054); bar(x0, x0 + q, d - .31, d - .31, .045, .056); bar(x1 - q, x1, d - .31, d - .31, .045, .056)
        s.street(a - 1.6, b + 1.6, c - 1.2, d + .8, mood, 1.3)

    def street(s, a, b, c, d, mood, y):
        k = 9.0; uv = [(u / k + s.len * .1, z / 6.2) for u, z in ((a, c), (b, c), (b, d), (a, d))]; nm = "paint_street"
        if nm not in FS._M:
            m = bpy.data.materials.new(nm); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, X.street(STREET.get(mood, mood)) + ".png"), check_existing=True); t.extension = "MIRROR"; e = N.new("ShaderNodeEmission"); e.inputs[1].default_value = s.M["win"]; L.new(t.outputs[0], e.inputs[0]); L.new(e.outputs[0], N["Material Output"].inputs[0]); FS._M[nm] = m
        o = _mesh(f"wall_{s.name}_street", [(a, y, c), (b, y, c), (b, y, d), (a, y, d)], [(0, 1, 2, 3)], FS._M[nm], s.g, None, uv); o.visible_shadow = False; return o


def ceiling(M, W, rect=(X0, X1, Y0, Y1), z=CEIL, lamps=LANTERNS, downs=DOWNS, beams=(6.55, -5.6), palette=CEILC, tile=4.4):
    """tiled ceiling with the lamps' glow painted in. rect = room, tile = size of one 2x2 tile group, beams = y positions"""
    x0, x1, y0, y1 = rect; V, K, U = [], [], []; nx, ny = max(8, round((x1 - x0) * 2)), max(8, round((y1 - y0) * 2))
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 - .02 + (x1 - x0 + .04) * i / nx, y0 - .02 + (y1 - y0 + .04) * j / ny; t = .38 + .07 * _blot(x * .45, y * .45, 3)
            for a, b, _, r in lamps: t += .40 * r / .5 * math.exp(-((x - a) ** 2 + (y - b) ** 2) / 3.6)
            for a, b in downs: t += .10 * math.exp(-((x - a) ** 2 + (y - b) ** 2) / 7)
            t -= .20 * math.exp(-min(abs(x - x0), abs(x1 - x), abs(y - y0), abs(y1 - y)) / 1.2); V.append((x, y, z)); K.append(_shade(palette, t, M)); U.append((x / tile + .013, y / tile + .21))
    F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)]
    return [_mesh("ceiling", V, F, R.painted("paint_ceil", "ceil_tile", .92, k=.75), None, K, U)] + [block("beam", (x1 - x0 - .3, .46, .34), ((x0 + x1) / 2, y, z - .14), W["dark"], None, .04) for y in beams]


def can_lights(M, downs=DOWNS, z=CEIL, energy=450, col=(1, .70, .47), focus=None):
    """recessed ceiling lamps: a glowing disc each, and one wide soft spot each. Those near `focus` (x, y), over the action, are turned down further"""
    hot = pmat("paper_can", "#FFE2B4", .8, 0); b = hot.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = hexc("#FFE2B4") + (1,); b.inputs["Emission Strength"].default_value = 1.25; rim = pmat("can_rim", "#B9AFA2", .4, .1); out = []
    for i, (x, y) in enumerate(downs):
        out += [E.cyl(f"can{i}", .17, .03, (x, y, z - .016), hot, None, seg=28), FS.ring(f"canr{i}", .19, .028, rim, None, (x, y, z - .012), "Z")]
        l = bpy.data.lights.new(f"down{i}", "SPOT"); l.energy = energy * M["down"] * (.56 if focus and math.hypot(x - focus[0], y - focus[1]) < 6 else 1); l.spot_size = rad(150); l.spot_blend = 1; l.color = col; l.shadow_soft_size = .35; o = bpy.data.objects.new(f"down{i}", l); o.location = (x, y, z - .08); _link(o)
    return out


def window_light(wall, u, z, w, h, energy=420, col=(.93, .97, 1.0)):
    """daylight falling in through a window of `wall` centred at (u, z)"""
    l = bpy.data.lights.new("sun", "AREA"); l.energy = energy; l.shape = "RECTANGLE"; l.size = w; l.size_y = h; l.color = col; o = bpy.data.objects.new(f"sun_{wall.name}", l); o.location = (u, -.3, z); o.rotation_euler = (rad(-62), 0, 0); _link(o, wall.g); o.visible_camera = o.visible_glossy = False; return o


def lit_wood(name, x0, x1, z1, y, M, lamps, washers, tint=1.0):
    """upright wooden wall (facing -Y) with the light of ceiling washers [x] and nearby lamps painted into its grain"""
    V, K = [], []; nu, nv = max(4, round((x1 - x0) / .16)), max(4, round(z1 / .16)); nm = "k_" + name
    for j in range(nv + 1):
        for i in range(nu + 1):
            x, z = x0 + (x1 - x0) * i / nu, z1 * j / nv; dz = z1 - z; t = .80 + .05 * _blot(x * 1.1, z * .8, 5)
            for q in washers: t += .62 * math.exp(-((x - q) / (.35 + .30 * dz)) ** 2) * _smooth(.1, .8, dz) * math.exp(-max(0, dz - .8) / 2.6)
            for a, b, c, r in lamps:
                if y - b < 4: t += .55 * r / .5 * math.exp(-((x - a) ** 2 + (z - c) ** 2 + (y - b) ** 2 * .4) / 3.2)
            V.append((x, y, z)); t *= .84; K.append((t, t * .95, t * .84, 1))
    if nm not in FS._M:
        m = R.baked(nm, "wood_col", 1 / 3.2, .55, .07, 0, .35, 0, tint); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; src = b.inputs["Base Color"].links[0].from_socket; a = N.new("ShaderNodeAttribute"); a.attribute_name = "Col"; v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; L.new(src, v.inputs[0]); L.new(a.outputs["Color"], v.inputs[1]); L.new(v.outputs[0], b.inputs["Base Color"]); L.new(v.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = M["wood"] * 1.6
    o = _mesh(name, V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], FS._M[nm], None, K); o.visible_shadow = False; return o


def light(S, cam, head, key=None, fill=None, rim=None, key_off=3.5, side=-1, tint=None):
    """the approved light on people (room.light_rig) in the colour and level of the room's mood. cam, head = points in the room. The only strong light a shot needs."""
    k, f, r_, t = MOOD[S["mood"]]["rig"]; t = tint or t; L = R.light_rig(Vector(cam), Vector(head) + Vector((0, 0, -.6)), key=key or k, fill=fill or f, rim=rim or r_, key_off=key_off, side=side)
    for o in L: o.data.color = [a * b for a, b in zip(o.data.color, t)]; o.visible_camera = False
    return L


def seal(S):
    """last step of every room: painted light is never sampled as lamps, and the shell throws no shadow (so face lights may stand outside the room)"""
    for k, m in FS._M.items():
        if k.startswith(("paint_", "paper_", "lantern", "kit_", "k_", "pass_", "door_", "im_")): m.cycles.emission_sampling = "NONE"
    for o in [q for W_ in S["walls"].values() for q in W_.g.children_recursive] + S["shell"]: o.visible_shadow = False
    for g in S["lanterns"].values():      # nor do the lanterns, they hang between face lights and faces
        for o in g.children_recursive: o.visible_shadow = False
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.visible_camera = False
    bg = bpy.context.scene.world.node_tree.nodes["Background"]; M = MOOD[S["mood"]]; bg.inputs[0].default_value = (*M["world"], 1); bg.inputs[1].default_value = M["amb"]


# ---------------------------------------------------------------- furniture
def clone(root, loc, rot, name):
    """a second copy that shares the first one's meshes"""
    def go(o, par):
        c = o.copy(); c.name = name if par is None else f"{name}_{o.name.split('_', 1)[-1]}"; _link(c, None); c.parent = par; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for k in o.children: go(k, c)
        return c
    c = go(root, None); c.location = loc; c.rotation_euler = (0, 0, rad(rot)); return c


def dining(name, W):
    """one wall booth: two facing benches (3.8 deep) with panelled ends; origin on the wall line, benches run towards -y"""
    g = empty(name)
    R.booth(f"{name}_A", [(-2.36, -.16), (-2.36, -3.85)], g, 2.42, SEAT, 1.845, None, 0); R.booth(f"{name}_B", [(2.36, -3.85), (2.36, -.16)], g, 2.42, SEAT, 1.845, None, 0)
    for s in (-1, 1): block(f"{name}_end{s}", (.17, 3.86, 2.42), (s * 2.46, -2.01, 1.21), W["darkz"], g, .02); block(f"{name}_cap{s}", (.30, 3.96, .14), (s * 2.45, -2.02, 2.49), W["dark"], g, .035)
    return g


def set_table(name):
    """what stands on a laid table: pot, two cups, sauce, napkins; origin on the table top"""
    g = empty(name); t = P.teapot(f"{name}_pot", g, .52); t.location = (.30, .1, .315); t.rotation_euler = (0, 0, 2.2)
    for i, (x, y) in enumerate(((-.28, .72), (.30, -.86))): c = P.cup(f"{name}_cup{i}", g, .58); c.location = (x, y, .001)
    E.cyl(f"{name}_soy", .075, .26, (-.22, -.05, .131), pmat("soy", "#2A120A", .25, .4), g, seg=18, bevel=.02); E.cone(f"{name}_soyc", .06, .03, .11, (-.22, -.05, .312), pmat("botred", "#B4281A", .4, .2), g, seg=14)
    block(f"{name}_nap", (.20, .30, .26), (-.36, -.32, .132), pmat("steel_dark", "#4A4744", .35, .2, metallic=.7), g, .03); block(f"{name}_napw", (.13, .24, .06), (-.36, -.32, .285), pmat("napkin", "#E8E2D6", .8, 0), g, .01); return g


def stool(name, h=SEAT):
    g = empty(name); st = pmat("steel_dark", "#4A4744", .35, .2, metallic=.7); E.cyl(f"{name}_seat", .46, .22, (0, 0, h - .11), R.leather(), g, seg=40, bevel=.07); E.cyl(f"{name}_band", .465, .07, (0, 0, h - .23), pmat("steel", "#9A9B9C", .3, .1, metallic=.8), g, seg=40, bevel=.01); E.cyl(f"{name}_leg", .085, h - .3, (0, 0, (h - .3) / 2 + .05), st, g, seg=18); E.cyl(f"{name}_foot", .36, .06, (0, 0, .032), st, g, seg=32, bevel=.02); return g


def chair(name):
    """wooden dining chair with a red pad; origin on the floor under the seat, faces -Y"""
    g = empty(name); w = lit("k_chair", "wood_col", 1 / 3.2, .5, .12, 0, (.62, .50, .42), .04); z = SEAT
    for sx in (-1, 1): block(f"{name}_lf{sx}", (.13, .13, z - .16), (sx * .44, -.42, (z - .16) / 2), w, g, .02); block(f"{name}_lb{sx}", (.13, .13, z + 1.35), (sx * .44, .44, (z + 1.35) / 2), w, g, .02); block(f"{name}_sr{sx}", (.08, .74, .09), (sx * .44, .01, .52), w, g, .015)
    block(f"{name}_seat", (1.08, 1.06, .13), (0, 0, z - .105), w, g, .03); block(f"{name}_pad", (.94, .84, .10), (0, -.05, z - .045), R.leather(), g, .045)
    for i, h in enumerate((.42, .80, 1.18)): block(f"{name}_sl{i}", (.77, .07, .20), (0, .45, z + h), w, g, .02)
    return g


def wall_phone(wall, u, z):
    """red wall telephone. move or shake S["phone"]["obj"]; the handset is a separate child"""
    g = empty("phone", (u, 0, z), wall.g); red = pmat("phone_red", "#A3201A", .32, .35); dk = pmat("phone_dk", "#1C1614", .4, .2); st = pmat("steel", "#9A9B9C", .3, .1, metallic=.8)
    block("phone_plate", (.86, .06, 1.22), (0, -.032, 0), pmat("phone_plate", "#D9CDB8", .5, .1), g, .02); block("phone_body", (.72, .26, 1.06), (0, -.19, 0), red, g, .07); block("phone_face", (.36, .04, .46), (.13, -.325, -.18), dk, g, .015)
    for i in range(12): block(f"phone_k{i}", (.085, .03, .075), (.13 + (i % 3 - 1) * .108, -.352, -.02 - (i // 3) * .102), pmat("phone_key", "#E6DDCB", .4, .1), g, .012)
    h = empty("phone_handset", (-.20, -.40, .06), g); block("phone_hg", (.15, .13, .72), (0, -.05, 0), red, h, .055)
    for q in (-1, 1): E.cyl(f"phone_he{q}", .135, .17, (0, .01, q * .36), red, h, rot=(rad(90), 0, 0), seg=28, bevel=.03); E.cyl(f"phone_hc{q}", .035, .12, (-.20, -.36, .06 + q * .16), st, g, rot=(rad(90), 0, 0), seg=14)
    P_ = [(-.20 + .05 * math.cos(i * 1.05) + .16 * math.sin(math.pi * i / 72), -.30 + .05 * math.sin(i * 1.05), -.44 - .55 * math.sin(math.pi * i / 72)) for i in range(73)]; FS.stroke("phone_cord", P_, .017, dk, g); return dict(obj=g, handset=h)


def door(name, wall, a, b, h, glass=True):
    """a leaf on a hinge at local u = a; turn S["doors"][name].rotation_euler.z to open it (+ = away from the room, - = into it)"""
    wall.frame(a, b, 0, h, .2, .40, False); g = empty(f"door_{name}", (a + .02, .04, 0), wall.g); w = b - a - .04; H_ = h - .03; fm = pmat("door_dk", "#2A1D17", .45, .15) if glass else pmat("door_red", "#7A1A14", .5, .12); st = pmat("steel", "#9A9B9C", .3, .1, metallic=.8)
    if glass:
        for x, z, p, q in ((.13, H_ / 2, .26, H_), (w - .13, H_ / 2, .26, H_), (w / 2, H_ - .14, w - .5, .28), (w / 2, .34, w - .5, .68), (w / 2, 2.05, w - .5, .16)): block(f"door_{name}_f", (p, .13, q - .02), (x, 0, z + .01), fm, g, .012)
        gl = pmat("glass", "#22303E", .08, .3); gl.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .22; o = block(f"door_{name}_g", (w - .5, .03, H_ - .9), (w / 2, .01, H_ / 2 + .2), gl, g, 0); o.visible_shadow = False
        block(f"door_{name}_kick", (w - .62, .02, .46), (w / 2, -.078, .36), st, g, .004); E.cyl(f"door_{name}_bar", .045, w - .5, (w / 2, -.19, 2.05), st, g, rot=(0, rad(90), 0), seg=16)
        for x in (.36, w - .36): E.cyl(f"door_{name}_brk", .03, .16, (x, -.12, 2.05), st, g, rot=(rad(90), 0, 0), seg=12)
    else:
        block(f"door_{name}_leaf", (w, .12, H_), (w / 2, 0, H_ / 2 + .01), fm, g, .02); block(f"door_{name}_kick", (w - .2, .02, .8), (w / 2, -.072, .55), st, g, .004); block(f"door_{name}_push", (.34, .02, .8), (w - .32, -.072, 2.2), st, g, .01)
        gl = pmat("paper_port", "#C9D6DA", .3, 0); gb = gl.node_tree.nodes["Principled BSDF"]; gb.inputs["Emission Color"].default_value = hexc("#C9D6DA") + (1,); gb.inputs["Emission Strength"].default_value = .75; E.cyl(f"door_{name}_port", .36, .03, (w / 2, -.055, 3.75), gl, g, rot=(rad(90), 0, 0), seg=36); FS.ring(f"door_{name}_portr", .37, .045, st, g, (w / 2, -.07, 3.75), "Y")
    return g


def service_window(wall, a, b, c, d, M):
    """pass-through to a bright steel kitchen; a cook can stand behind it"""
    wall.frame(a, b, c, d, .17, .42, False); g = wall.g; m = (a + b) / 2; w = b - a; block("pass_ledge", (w + .5, .95, .14), (m, -.12, c - .07), wall.W["dark"], g, .04)
    grid = lambda n, ca, cb, ax, e: R.grid_mat(n, ca, cb, (.62, .31), .016, cb, "brick", .35, .2, ax, e * M["kit"]); tile = grid("pass_tile", "#A9B2B6", "#8E979B", (0, 2), .34); side = grid("pass_tileb", "#98A1A5", "#828B8F", (1, 2), .26); steel = pmat("steel", "#9A9B9C", .3, .1, metallic=.8); pl = pmat("kit_white", "#8C9396", .8); pb = pl.node_tree.nodes["Principled BSDF"]; pb.inputs["Emission Color"].default_value = hexc("#8C9396") + (1,); pb.inputs["Emission Strength"].default_value = .32 * M["kit"]
    L = [block("pass_back", (w + 5, .12, 6), (m, 4.2, 3), tile, g, 0), block("pass_s1", (.12, 4, 6), (m - w / 2 - 2.2, 2.2, 3), side, g, 0), block("pass_s2", (.12, 4, 6), (m + w / 2 + 2.2, 2.2, 3), side, g, 0), block("pass_top", (w + 5, 4.2, .1), (m, 2.25, 5.95), pl, g, 0), block("pass_floor", (w + 5, 4.0, .1), (m, 2.2, -.045), pmat("pass_fl", "#6E6660", .5, .1), g, 0)]
    L += [block("pass_hood", (2.6, 1.3, .8), (m - .7, 3.45, 4.9), steel, g, .08), block("pass_shelf", (w + 1.6, .5, .06), (m + .3, 3.85, 3.5), steel, g, .015), block("pass_range", (w + 2.6, .95, 2.2), (m, 3.6, 1.1), steel, g, .04)]
    for i in range(9): x = m - 1.6 + i * .43; col = ("#C8CCCE", "#B8322A", "#D8C9A8", "#5E8A62")[i * 7 % 4]; h = .30 + .06 * (i % 3); L.append(E.cyl(f"pass_jar{i}", .13, h, (x, 3.85, 3.535 + h / 2), pmat("jar" + col, col, .35, .3), g, seg=18, bevel=.03))
    for i in range(3): L.append(E.cyl(f"pass_pan{i}", .32, .24, (m - 1.1 + i * 1.0, 3.55, 2.33), pmat("steel_dark", "#4A4744", .35, .2, metallic=.7), g, seg=28, bevel=.03))
    l = bpy.data.lights.new("pass_light", "AREA"); l.energy = 150 * M["kit"]; l.size = 2.4; l.color = (.90, .96, 1.0); o = bpy.data.objects.new("pass_light", l); o.location = (m, 1.9, 5.7); _link(o, g)


def set_sign(S, slot, text=None, image=None, style=None):
    """new words or picture for any slot in S["signs"]: pennant, name, door, tv, board"""
    s = S["signs"][slot]; img = X.picture(image) if image else X.pennant(text) if slot == "pennant" else X.sign(text, *s["px"], style or s["style"])
    for n in s["obj"].data.materials[0].node_tree.nodes:
        if n.type == "TEX_IMAGE": n.image = bpy.data.images.load(os.path.join(TEX, img + ".png"), check_existing=True)


def signboard(S, slot, parent, loc, w, h, text, style, glow, rim, px=1000):
    q = (px, int(px * h / w)); n = X.sign(text, *q, style); m = imgmat(f"paper_{slot}", os.path.join(TEX, n + ".png"), .5, False, .1, glow); m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .15; g = empty(f"sign_{slot}", loc, parent)
    o = _mesh(f"sign_{slot}_img", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, g, None, [(0, 0), (1, 0), (1, 1), (0, 1)]); o.location.y = -.075; block(f"sign_{slot}_box", (w + .14, .12, h + .14), (0, 0, 0), rim, g, .03); S["signs"][slot] = dict(obj=o, px=q, style=style); return g


# ---------------------------------------------------------------- the room
def restaurant(mood="evening", focus=None, pennant="YALE", signs=None, hero_table=True, dressed=True, lantern_lights=4, layout="booth4", ceil=7.0, chairs="auto"):
    """build it all. focus = where the scene plays (mark name or (x, y)): the nearest lanterns get real light. Texts: signs = dict(name=, door=, tv=, board=)"""
    global CEIL; CEIL = ceil; b4 = layout == "booth4"; LL = _lamps(mood, layout); up = chairs == "up" or chairs == "auto" and mood == "closed"; dn = [] if mood == "closed" else DOWNS
    M = MOOD[mood]; W = woods(M); T = dict(name="Golden Lantern", door="OPEN", tv="Today's Special\nPork Buns", board="Soup of the day"); T.update(signs or {}); S = dict(mood=mood, marks={}, tables={}, lanterns={}, screens={}, signs={}, doors={}, walls={}, hide=[], shell=[], spots={}, layout=layout)
    norm = lambda r: (r + 180) % 360 - 180
    def mk(name, x, y, rot, z=0.0):
        S["marks"][name] = dict(pos=(x, y, z), rot=norm(rot), seated=z > 0)
        if z: S["marks"][name].update(seat=z, table=2.18 if name.startswith("counter") else None if name.startswith("hero") and not hero_table else TABLE_Z)
    fl = block("floor", (46, 46, .2), (0, 0, -.1), lit("k_floor", "floor", 1 / 15.2, .34, .22, 0, 1.0, .02 * M["gain"]), None, 0); fl.rotation_euler = (0, 0, rad(45)); S["shell"] += ceiling(M, W, z=CEIL, lamps=LL, downs=dn, beams=(6.55, -5.6) + ((1.55, -2.1) if CEIL > 6.6 else ())) + can_lights(M, z=CEIL, focus=tuple(focus) if isinstance(focus, (tuple, list)) else FOCUS.get((focus or "booth4").split("_")[0], (0, 0))); D = S["walls"]
    n = D["n"] = Wall("n", (X0, Y1), (X1, Y1), M, W, [], LL, CEIL); e = D["e"] = Wall("e", (X1, Y1), (X1, Y0), M, W, [(8.4, 12.0, 3.0, 5.1), (19.2, 22.8, 3.0, 5.1)], LL, CEIL)
    s = D["s"] = Wall("s", (X1, Y0), (X0, Y0), M, W, [(9.6, 14.6, 2.9, 5.1), (19.4, 22.0, 0, 5.0)], LL, CEIL); w = D["w"] = Wall("w", (X0, Y0), (X0, Y1), M, W, [(4.8, 8.4, 2.70, 5.05), (21.2, 23.4, 0, 4.9)], LL, CEIL)
    # wall art: (kind, along the wall, height, size, frame, tilt)
    for W_, L in ((n, (("landscape", 4.4, 3.95, 1.25, .12), ("red", 2.75, 4.05, 1.5), ("text", 6.35, 4.15, .72, 0, 2), ("flower", 6.95, 3.70, .74, 0, -2), ("landscape2", 10.6, 3.95, 1.25, .12), ("cream", 12.35, 4.15, 1.25, 0, 1), ("circ", 16.3, 4.0, .82, 0, -1), ("landscape", 18.3, 3.95, 1.25, .12), ("red", 20.9, 4.1, 1.5), ("flower", 22.2, 3.85, .8, 0, 2), ("cream", 22.95, 4.1, 1.2))),
                  (e, (("landscape2", 4.8, 3.95, 1.25, .12), ("red", 6.9, 4.0, 1.45), ("red", 13.6, 4.0, 1.45), ("landscape", 15.6, 3.95, 1.25, .12), ("text", 17.45, 4.1, .72, 0, 2), ("circ", 18.1, 3.75, .70, 0, -1.5), ("cream", 2.4, 4.0, 1.25))),
                  (s, (("landscape", 5.2, 3.95, 1.25, .12), ("cream", 7.4, 4.0, 1.3, 0, 1), ("flower", 2.6, 4.0, .8, 0, -2), ("red", 16.6, 4.05, 1.5), ("landscape2", 25.4, 3.95, 1.25, .12))), (w, (("red", 1.9, 4.05, 1.5), ("flower", 3.2, 4.1, .8, 0, 2), ("text", 3.85, 3.72, .74, 0, -2), ("cream", 9.8, 4.05, 1.3), ("circ", 10.6, 3.95, .74, 0, 2)))):
        for a in L: W_.pic(*a)
    n.round_pic("fu", 14.6, 4.05, .62); s.round_pic("fu", 23.3, 4.1, .55)
    for W_, U in ((n, (.28, 8.7, 20.05, 27.72)), (e, (7.6, 12.75, 18.70)), (s, (.28, 8.6, 15.6, 18.6, 27.72)), (w, (9.05,))):
        for u in U: W_.post(u)
    e.window(8.4, 12.0, 3.0, 5.1, mood); e.window(19.2, 22.8, 3.0, 5.1, mood); s.window(9.6, 14.6, 2.9, 5.1, mood); s.street(18.4, 23.0, -.2, 5.6, mood, 3.3); S["doors"]["street"] = door("street", s, 19.4, 22.0, 5.0); S["doors"]["kitchen"] = door("kitchen", w, 21.2, 23.4, 4.9, False); service_window(w, 4.8, 8.4, 2.70, 5.05, M)
    # hero booth with the pennant column
    block("div", (11.0, .3, 2.5), (COL[0], 3.2, 1.25), W["darkz"], None, .02); block("div_rail", (11.1, .56, .34), (COL[0], 3.12, 2.62), W["dark"], None, .04)
    for q in (-1, 1): block("div_end", (.52, .66, 2.86), (COL[0] + q * 5.62, 3.15, 1.43), W["post"], None, .04)
    col = block("column", (4.3 if b4 else 3.1, 1.5, CEIL + .2), (COL[0], COL[1], CEIL / 2 + .1), W["col"], None, .04); cp = block("column_cap", (4.5 if b4 else 3.3, 1.7, .3), (COL[0], COL[1], CEIL - .13), W["crown"], None, .04); col.visible_shadow = cp.visible_shadow = False; S["column"] = [col, cp]
    hw = 2.15 if b4 else 1.55; S["column"].append(lit_wood("column_front", COL[0] - hw + .05, COL[0] + hw - .05, CEIL - .29, 3.396, M, LL, (-.35, 2.25) if b4 else (.9,)))
    if b4:      # two small frames, clear of the pennant and of the space for a sign
        for kind, x, z, h in (("landscape2", 2.52, 5.50, .56), ("flower", -.86, 3.72, .50)): g = R.framed(f"column_{kind}", X.poster(kind), (x, 3.38, z), h * (1200 / 860 if kind[0] == "l" else 300 / 460), h, None, 0, True, 0, .07, R.paper_mat(X.poster(kind), round(.40 * M["gain"] ** .8, 3))); S["column"].append(g)
    g = S["pennant"] = R.pennant("pennant", (-.92, 3.394, 4.66) if b4 else (.07, 3.394, 3.40), 2.62, 1.40); S["signs"]["pennant"] = dict(obj=next(o for o in g.children if "felt" in o.name), px=None, style=None)
    if pennant != "YALE": set_sign(S, "pennant", pennant)
    signboard(S, "board", None, (COL[0], COL[1] + .815, 4.0), 1.5, 1.9, T["board"], "chalk", .22 * M["gain"] ** .5, W["dark"], 700).rotation_euler = (0, 0, rad(180))
    if b4:
        xc = .15; bx = 1.72; yb, q0 = 3.10, 1.3; arc = [(-3.0 + q0 - q0 * math.sin(t), yb - q0 + q0 * math.cos(t)) for t in [math.pi / 2 * i / 12 for i in range(1, 13)]]
        R.booth("hero", [(bx, yb), (-3.0 + q0, yb)] + arc + [(-3.0, -1.3)], phase=.10); arms = ((1, -3.0),); S["hide"] += [block("hero_endc", (.13, .58, 2.52), (bx + .06, 2.86, 1.26), W["darkz"], None, .03), block("hero_endd", (.11, 1.00, SEAT + .04), (bx + .055, 2.10, SEAT / 2 + .02), W["darkz"], None, .03)]
        for nm, x, y, q in (("booth4_leo", xc, 2.12, 0), ("booth4_opposite", xc, -2.05, 180), ("booth4_left", -2.02, .1, 90), ("hero_back", xc, 2.12, 0), ("hero_left", -2.02, .1, 90)): mk(nm, x, y, q, SEAT)
        for nm, x, y, q in (("booth4_side", 2.75, .15, -90), ("booth4_wall", 2.55, 2.12, -152), ("hero_stand", xc, -2.75, 180), ("hero_stand_right", 2.95, -1.6, -130), ("hero_stand_left", -2.0, -2.35, 150)): mk(nm, x, y, q)
        S["spots"]["sign"] = (.86, 3.385, 3.90); tables = [("hero", (xc, -.10), (3.1, 2.75), 0, "tan", .22)]
    else:
        xc = .875; R.booth("hero", [(4.75, -1.3)] + R.upath(-3.0, 4.75, 3.10, -1.3)[1:], phase=-(1.82 + 1.3 + 2.04 + 3.45 - 2.24) / 2.86); arms = ((1, -3.0), (-1, 4.75)); S["spots"]["sign"] = (1.75, 3.385, 3.25)
        for nm, x, y, q in (("hero_back_left", -.55, 2.12, 0), ("hero_back", xc, 2.12, 0), ("hero_back_right", 2.3, 2.12, 0), ("hero_left", -2.02, .1, 90), ("hero_left_front", -2.02, -.85, 90), ("hero_right", 3.77, .1, -90), ("hero_right_front", 3.77, -.85, -90)): mk(nm, x, y, q, SEAT)
        for nm, x, y, q in (("hero_stand_left", -2.0, -2.35, 150), ("hero_stand", xc, -2.75, 180), ("hero_stand_right", 3.75, -2.35, -150)): mk(nm, x, y, q)
        tables = [("hero", (xc, -.10), (3.3, 2.75), 0, "tan", .22)]
    if not hero_table: tables = []
    mk("pennant_left", -.85, 1.0, 0); mk("pennant_right", 2.6, 1.0, 0)
    for q, x in arms:      # wooden ends of the arms
        S["hide"] += [block("hero_enda", (.56, .13, 2.50), (x + q * .25, -1.36, 1.25), W["darkz"], None, .03), block("hero_endb", (.98, .11, SEAT + .04), (x + q * 1.00, -1.355, SEAT / 2 + .02), W["darkz"], None, .03)]
    # wall booths: marks <booth>_a_in, _a_out, _b_in, _b_out, _stand
    first = dining("booth_n1", W)
    for i, (nm, wl, u) in enumerate((("n1", n, 7.5), ("n2", n, 13.4), ("n3", n, 19.3), ("e1", e, 4.8), ("e2", e, 10.2), ("e3", e, 15.6), ("e4", e, 21.0))):
        a = math.degrees(wl.ang); o = first if i == 0 else clone(first, (0, 0, 0), 0, f"booth_{nm}"); o.location = wl.world(u); o.rotation_euler = (0, 0, rad(a)); S["hide"].append(o)
        for sd, sx, r in (("a", -1, 90), ("b", 1, -90)):
            for k, y in (("in", -1.18), ("out", -2.86)): q = wl.world(u + sx * 1.40, y); mk(f"{nm}_{sd}_{k}", q.x, q.y, a + r, SEAT)
        q = wl.world(u, -4.9); mk(f"{nm}_stand", q.x, q.y, a + 180); q = wl.world(u, -1.98); tables.append((nm, (q.x, q.y), (1.55, 3.3), a, "brown", .15))
    # window bench with two small tables, a free table with stools, the kitchen counter's stools
    p, q = s.world(10.0, -.16), s.world(14.2, -.16); R.booth("bench", [(q.x, q.y), (p.x, p.y)], None, 2.42, SEAT, 2.1); S["hide"] += [o for o in bpy.data.objects if o.name.startswith("bench_")]
    for i, u in enumerate((11.0, 13.2)): q = s.world(u, -1.12); mk(f"window_{i + 1}", q.x, q.y, 180, SEAT); q = s.world(u, -2.55); tables.append((f"w{i + 1}", (q.x, q.y), (1.45, 1.35), 0, "brown", .15))
    fx, fy = -6.2, -3.9; tables.append(("table3", (fx, fy), (2.5, 2.5), 0, "brown", .2)); ch0 = None
    def put_chair(nm, x, y, q, z=0, flip=False):
        nonlocal ch0
        if ch0 is None: ch0 = o = chair("chair")
        else: o = clone(ch0, (0, 0, 0), 0, f"chair_{nm}")
        o.location = (x, y, z); o.rotation_euler = (rad(180) if flip else 0, 0, rad(q)); S["hide"].append(o); S.setdefault("chairs", {})[nm] = o; return o
    for nm, dx, dy, q in (("w", -1.62, 0, 90), ("e", 1.62, 0, -90), ("s", 0, -1.62, 180)):
        mk(f"table3_{nm}", fx + dx, fy + dy, q, SEAT)
        if not up: put_chair(nm, fx + dx, fy + dy, q)
    mk("table3_grandpa", fx - 1.62, fy, 90, SEAT); mk("table3_side", fx - .35, fy + 2.0, 0)
    if b4: tables.append(("table4", (4.40, 1.25), (1.7, 1.7), 0, "brown", .2)); [put_chair(f"4{nm}", 4.40 + dx, 1.25 + dy, q) for nm, dx, dy, q in (("e", 1.32, 0, -90), ("s", 0, -1.32, 180)) if not up]
    if up and b4: [put_chair(f"t4{i}", 4.40 + dx, 1.25 + dy, q, TABLE_Z + SEAT + .012, True) for i, (dx, dy, q) in enumerate(((-.42, .40, 12), (.45, -.42, -80)))]
    if up:      # closing time: chairs stand upside down on the tables, seat on the table top
        for i, (dx, dy, q) in enumerate(((-.60, .55, 8), (.62, .50, -96), (.05, -.66, 172))): put_chair(f"t3{i}", fx + dx, fy + dy, q, TABLE_Z + SEAT + .012, True)
        for nm, loc, sz, q, _, _ in tables:
            if nm[0] in "new" and nm[1:].isdigit():
                for i, k in enumerate((-.78, .78) if nm[0] != "w" else (0,)): v = Matrix.Rotation(rad(q), 3, "Z") @ Vector((.02, k, 0)); put_chair(f"{nm}{i}", loc[0] + v.x, loc[1] + v.y, q + (88 if i else -94), TABLE_Z + SEAT + .012, True)
    # kitchen on the west wall, under a red awning
    ky = 3.1; up_ = .42 if CEIL > 6.6 else 0; k = R.kitchen((-10.95, ky, 0), 90); S["kitchen"] = k
    for o in k.children_recursive:
        if o.type == "LIGHT": o.data.energy *= 1.5 * M["kit"]; o.visible_glossy = False
        elif o.name.startswith("menu_img"): S["screens"]["menu"] = o
        elif o.name.startswith(("kit_rib", "kit_awn", "kit_lip")): o.location.z += .16 + up_
        if o.name.startswith("menu_img"):      # lit boards never brighter than a face
            o.visible_glossy = False      # nor a hard white patch in black hair
            m = o.data.materials[0]; b = m.node_tree.nodes["Principled BSDF"]; L = m.node_tree.links; src = b.inputs["Base Color"].links[0].from_socket; v = m.node_tree.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs[3].default_value = .52; L.new(src, v.inputs[0]); L.new(v.outputs[0], b.inputs["Base Color"]); b.inputs["Emission Strength"].default_value *= .62 * min(1, M["kit"])
    for o in k.children:      # boards sit high enough to leave the cook's face free
        if o.name == "menu": o.scale = (.86,) * 3; o.location.z = 4.76 + up_
        elif o.name.startswith("menu_fr"): o.scale = (.86, 1, .86); o.location.z = 4.76 + up_
    for o in k.children:      # clear the southern half of the counter for bags, printer and phone
        if o.name.startswith("slot"): o.location.x += 5.6
        elif o.name.startswith("kit_head"): o.location.z += up_
        elif o.name.startswith("screen"): o.location.x = .55 if o.name.startswith("screen2") else -.25
    if CEIL > 6: block("kit_soffit", (9.46, .60, CEIL - 5.90), (0, .02, (CEIL + 5.90) / 2 - .01), W["dark"], k, .03)
    for q in (-1, 1): block("kit_part", (.52, 3.35, CEIL - .02), (q * 4.47, 1.22, CEIL / 2 - .01), W["col"], k, .03)
    st1 = stool("cstool", 1.5)
    for i, y in enumerate((4.0, 5.4, 6.8)): o = st1 if i == 0 else clone(st1, (0, 0, 0), 0, f"cstool_{i}"); o.location = (-9.55, y, 0); S["hide"].append(o); mk(f"counter_{i + 1}", -9.55, y, -90, 1.5); mk(f"counter_staff_{i + 1}", -11.85, y, 90)
    mk("counter_staff", -11.85, 1.75, 90); mk("counter_customer", -9.62, 1.75, -90); mk("counter_phone", -11.85, -.15, 90); S["spots"].update(printer=(-10.95, .80, 2.16), counter_phone=(-10.95, -.95, 2.16), bag=(-10.95, 1.75, 2.16), register=(-10.8, 2.85, 2.16))
    black = pmat("sign_black", "#1A1210", .5, .1); signboard(S, "name", k, (0, -.72, 5.44 + up_), 4.4, .56, T["name"], "wood", .42 * M["gain"] ** .5, W["crown"], 1500)
    signboard(S, "door", S["doors"]["street"], (1.28, -.16, 3.55), 1.0, .46, T["door"], "neon", 1.25, black, 600); signboard(S, "tv", n.g, (25.2, -.16, 4.0), 2.0, 1.15, T["tv"], "screen", 1.0, black, 1200); S["screens"]["tv"] = S["signs"]["tv"]["obj"]; S["screens"]["board"] = S["signs"]["board"]["obj"]
    for nm, x, y, r in (("window_pass_staff", -15.0, -6.4, 90), ("window_pass_front", -12.6, -6.4, -90), ("door_street", -6.7, -11.6, 180), ("door_street_out", -6.7, -14.0, 180), ("door_in", -6.7, -11.0, 180), ("door_line_1", -6.7, -8.5, 180), ("door_line_2", -8.15, -9.6, 172), ("door_line_3", -5.25, -9.7, -172), ("door_line_4", -7.5, -11.2, 178), ("door_line_5", -5.85, -11.3, -178), ("wall_phone", -3.6, -11.75, 0), ("door_kitchen", -12.7, 9.3, 90), ("aisle_south", 1.0, -6.6, 0), ("aisle_mid", 7.3, -4.0, 0), ("aisle_east", 8.2, 1.6, 0), ("aisle_north", .9, 5.9, 0), ("aisle_west", -7.6, .6, 0), ("centre", -2.4, -5.0, 0)): mk(nm, x, y, r)
    S["phone"] = wall_phone(s, 17.6, 3.45); S["spots"]["phone"] = tuple(s.world(17.6, -.2, 3.45)); laid = None
    for nm, loc, sz, r, c, cr in tables:
        t = R.table(f"table_{nm}", loc, sz, r, c, TABLE_Z, .24, cr); t.children[0].data.materials[0] = R.baked(f"tabletop_{c}", X.table_wood(c), 1 / 3.2, .46, .08, 90); S["tables"][nm] = dict(pos=(*loc, TABLE_Z), size=sz, rot=r, z=TABLE_Z, obj=t); S["hide"].append(t)
        if dressed and nm != "hero" and not up:
            if laid is None: laid = o = set_table("laid")
            else: o = clone(laid, (0, 0, 0), 0, f"laid_{nm}")
            o.location = (*loc, TABLE_Z); o.rotation_euler = (0, 0, rad(r + (180 if nm[-1] in "24" else 0))); S["tables"][nm]["laid"] = o; S["hide"].append(o)
            if nm[0] == "w": o.scale = (.8,) * 3
    # lanterns: all glow, the nearest few light the actors
    f = S["marks"][focus]["pos"][:2] if isinstance(focus, str) else focus or (xc, -.5); S["focus"] = f; LA = _lamps("", layout); order = sorted(range(len(LA)), key=lambda i: (LA[i][0] - f[0]) ** 2 + (LA[i][1] - f[1]) ** 2 + (99 if LA[i][2] > 6 else 0))
    for i, (x, y, z, q) in enumerate(LA):      # after closing only the lantern at the booth is on
        on = mood != "closed" or i == 0; g = S["lanterns"][f"lan{i}"] = R.lantern(f"lan{i}", (x, y, z), q, glow=1.0 if mood == "closed" and on else M["lan"], detail=q > .3, light=(24 if i == 0 else 0) if mood == "closed" else 14 * M["lan"] if i in order[:lantern_lights] else 0)
        for o in g.children:
            if o.name.endswith("_wire"): o.scale.z = 1.6; o.location.z += 1.2
    S["shell"] += list(k.children); seal(S)
    for o in k.children: S["shell"].remove(o)
    S["hide"] += [q for q in bpy.data.objects if q.name.startswith(("div", "hero_back", "hero_seat", "kit_part"))]
    return S


# ---------------------------------------------------------------- camera help
def _tree(o): return [o, *o.children_recursive]
def _box(o):
    P_ = [q.matrix_world @ Vector(c) for q in _tree(o) if q.type == "MESH" for c in q.bound_box]; return [min(p[i] for p in P_) for i in range(3)], [max(p[i] for p in P_) for i in range(3)]


def clear_view(S, cams, targets, near=1.6, keep=(), head=.62):
    """hide what stands between the camera path and the actors. cams, targets = lists of points (targets = faces). Returns the names hidden.
    Hidden things keep lighting and shadowing the scene; walls vanish when the camera stands outside the room."""
    bpy.context.view_layer.update(); cams = [Vector(c) for c in cams]; targets = [Vector(t) for t in targets]; out = []; rays = [(c, t) for c in cams for t in targets]
    def off(o):
        for q in _tree(o):
            if q.type != "LIGHT": q.visible_camera = False
        out.append(o.name)
    def hits(lo, hi):
        for c, t in rays:
            for i in range(1, 60):
                p = c.lerp(t, i / 60)
                if (p - t).length < .9: break
                if all(lo[k] - .05 < p[k] < hi[k] + .05 for k in range(3)): return True
        return False
    for W_ in S["walls"].values():
        if any((c - W_.a).dot(W_.inn) < .35 for c in cams): off(W_.g)
    if any(c.z > CEIL - .1 for c in cams): [off(o) for o in S["shell"]]
    for n, g in S["lanterns"].items():
        if n in keep: continue
        p = g.location; r = g.scale.x
        for c, t in rays:
            d = t - c; k = (p - c).dot(d) / d.length_squared
            if (p - c).length < near + r or (0 < k < .97 and (p - Vector((0, 0, .5 * r)) - c - d * k).length < r * 1.15 + head * k): off(g); break
    for o in S["hide"] + S.get("column", [])[:1]:
        if o.name in keep or o.name in out: continue
        lo, hi = _box(o); d = min(math.sqrt(sum(max(lo[k] - c[k], 0, c[k] - hi[k]) ** 2 for k in range(3))) for c in cams)
        if d < .35 or hits(lo, hi): off(o)
    if "column" in out: [off(o) for o in S["column"][1:] + [S["pennant"], bpy.data.objects["sign_board"]]]
    return out


def spotlight(S, pos, energy=3200, size=40):
    """a pool of light on one actor for dramatic night scenes"""
    l = bpy.data.lights.new("spotlight", "SPOT"); l.energy = energy; l.spot_size = rad(size); l.spot_blend = .55; l.color = (1, .86, .70); l.shadow_soft_size = .25; o = bpy.data.objects.new("spotlight", l); o.location = (pos[0], pos[1], 9.0); _link(o); return o
