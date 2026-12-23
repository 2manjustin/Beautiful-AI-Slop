"""props_ep2.py - washing-up, laptop pages and trash for any video; import it after props_kit:  import props_kit as K, props_ep2 as K2 ;  K.get("sponge") ...
names: sponge  plate_stack  wok  wok_stack  bubbles  foam  water  trash_bag  essay_laptop"""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix
import props_kit as K, figure_sculpt as FS, brick_engine as E
from props_kit import prop, grip, lathe, bar, pmat, empty, sheet, pic, draw, _link, _finish, block, rim_grips
rad = math.radians


def _joined(name, balls, mat, parent, sub=2):
    """many small balls (x, y, z, r) as one mesh"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V0 = [v.co.copy() for v in bm.verts]; F0 = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); V, F = [], []
    for x, y, z, r in balls: b = len(V); V += [(x + v.x * r, y + v.y * r, z + v.z * r) for v in V0]; F += [tuple(i + b for i in f) for f in F0]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = _finish(name, me, mat, parent); [setattr(p, "use_smooth", True) for p in me.polygons]; return o


def _foam(): return pmat("kit_foam", "#F4F7F8", .35, .2, sss=.25, spec=.45)


def _wet(name="kit_water", col=(.80, .92, .97), a=.30):
    """clear water without refraction: cheap and free of noise"""
    if name in FS._M: return FS._M[name]
    m = pmat(name, col, .04, .6, spec=.8); b = m.node_tree.nodes["Principled BSDF"]; nt = m.node_tree; lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[3].default_value = a; mr.inputs[4].default_value = .92; nt.links.new(lw.outputs["Facing"], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Alpha"]); return m


def _soap():
    """thin soap film: nearly clear in the middle, bright rim with rainbow bands"""
    if "kit_soap" in FS._M: return FS._M["kit_soap"]
    m = bpy.data.materials.new("kit_soap"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader"); gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .05; em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = .16
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .30; r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = 0; r.color_ramp.elements[0].color = (.75, .88, 1, 1); r.color_ramp.elements[1].position = 1; r.color_ramp.elements[1].color = (1, .97, .92, 1)
    for p, c in ((.35, (.55, .85, 1, 1)), (.55, (1, .62, .86, 1)), (.72, (1, .92, .55, 1)), (.86, (.60, 1, .85, 1))): r.color_ramp.elements.new(p).color = c
    pw = N.new("ShaderNodeMapRange"); pw.inputs[1].default_value = 0; pw.inputs[3].default_value = .07; pw.inputs[4].default_value = .80; L.new(lw.outputs["Facing"], r.inputs[0]); L.new(lw.outputs["Facing"], pw.inputs[0]); L.new(r.outputs[0], gl.inputs[0]); L.new(r.outputs[0], em.inputs[0]); L.new(gl.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(pw.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); FS._M["kit_soap"] = m; return m


# ------------------------------------------------------------------ washing up
def _pores(col):
    """yellow foam with open dark pores"""
    if "kit_pores" + col in FS._M: return FS._M["kit_pores" + col]
    m = pmat("kit_pores" + col, col, .88, 0, spec=.2); nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); F = []
    for sc, w in ((13, .30), (27, .34)):
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = sc; v.inputs["Randomness"].default_value = 1; L.new(tc.outputs["Object"], v.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = w * .55; r.inputs[2].default_value = w; L.new(v.outputs["Distance"], r.inputs[0]); F.append(r)
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; [L.new(r.outputs[0], mu.inputs[q]) for q, r in enumerate(F)]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; I = [q for q in mx.inputs if q.type == "RGBA"]; c = E.hexc(col); I[0].default_value = (c[0] * .66, c[1] * .55, c[2] * .40, 1); I[1].default_value = (*c[:3], 1); L.new(mu.outputs[0], mx.inputs[0]); L.new([q for q in mx.outputs if q.type == "RGBA"][0], b.inputs["Base Color"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .8; bu.inputs["Distance"].default_value = .03; L.new(mu.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"]); return m


@prop
def sponge(g, n, w=.56, d=.36, h=.25, drops=3, suds=0, col="#F2C22E", scour=None, **k):
    """thick yellow sponge with visible pores, dripping wet. scour = colour of a thin scrub pad on the bottom face (None = plain), suds = number of foam blobs. Grips: long edges, ends, and the top (use="scrub")"""
    t = .035 if scour else 0; block(f"{n}_y", (w, d, h - t), (0, 0, (h + t) / 2), _pores(col), g, .055, 5)
    if scour: block(f"{n}_g", (w * .985, d * .98, t + .01), (0, 0, (t + .01) / 2), pmat("kit_scour" + scour, scour, .95, 0, bump=.6, bscale=40), g, .010, 2)
    r = random.Random(3)
    if suds: _joined(f"{n}_suds", [(r.uniform(-.44, .44) * w, r.choice((-1, 1)) * d * .47, h * r.uniform(.35, 1.0), r.uniform(.014, .034)) for _ in range(suds)], _foam(), g)
    dr = [(0, 0), (.016, .004), (.026, .018), (.029, .034), (.024, .052), (.012, .078), (.004, .098), (0, .104)]; e = empty(f"{n}_drip", (0, 0, 0), g)      # keep it upright with drip_level()
    for i, (x, z, q) in enumerate(((.17, -.085, 1.0), (.05, -.30, .8), (.20, -.52, .9))[:drops]): lathe(f"{n}_steam_dr{i}", [(a * q, b * q) for a, b in dr], _wet("kit_drop", (.72, .90, 1), .45), e, (x, 0, z), n=20)
    for s in (-1, 1): grip(g, (0, s * (d / 2 - .05), h / 2), (1, 0, 0), (0, -s, 0)); grip(g, (s * (w / 2 - .05), 0, h / 2), (0, 1, 0), (-s, 0, 0))
    e = grip(g, (0, 0, h), (1, 0, 0), (0, 0, -1), "palm"); e["use"] = "scrub"


def drip_level(g):
    """after the sponge is in a hand: drops hang straight down below its lowest corner"""
    bpy.context.view_layer.update(); e = next(o for o in g.children if o.name.endswith("_drip")); y = next(o for o in g.children if o.name.endswith("_y")); P = [y.matrix_world @ v.co for v in y.data.vertices]; q = min(P, key=lambda v: v.z); c = sum(P, Vector()) / len(P); sc = g.matrix_world.to_scale().x; M = Matrix.Translation(q.lerp(c, .16) * 1.0) @ Matrix.Scale(sc, 4); M.translation.z = q.z + .02; M = M @ Matrix.Translation((-.14, 0, 0)); e.matrix_parent_inverse = Matrix(); e.matrix_basis = g.matrix_world.inverted() @ M; bpy.context.view_layer.update()


@prop
def plate_stack(g, n, count=20, r=.62, step=.072, lean=.6, seed=1, dirty=0.0, first=0, **k):
    """tower of white plates, one shared mesh; lean = how wobbly. Every plate is an object <name>_p<i>: hide or key them to count plates down. top height in g["top"]"""
    rs = random.Random(seed); m = pmat("plate", "#F6F3EC", .30, .25, spec=.45); src = None; x = y = 0
    for i in range(count):
        x += rs.uniform(-1, 1) * .014 * lean; y += rs.uniform(-1, 1) * .014 * lean; x *= .93; y *= .93
        if src is None: o = src = lathe(f"{n}_p{i}", [(0, .0), (r * .60, .0), (r * .64, .0), (r * .70, .015), (r * .96, .070), (r, .095), (r * .995, .125), (r * .965, .135), (r * .92, .125), (r * .70, .070), (0, .060)], m, g, n=72)
        else:
            o = src.copy(); o.name = f"{n}_p{i}"; _link(o, g)
        o.location = (x, y, i * step); o.rotation_euler = (rad(rs.uniform(-.5, .5) * lean), rad(rs.uniform(-.5, .5) * lean), rs.uniform(0, 6))
    g["top"] = (count - 1) * step + .135; rim_grips(g, r, g["top"] - .03)


@prop
def wok(g, n, r=.80, h=.34, handle="long", col="#26272A", **k):
    """round-bottomed steel wok, open side up; handle = long (wood, towards +X, helper loop opposite) | loops"""
    m = pmat("kit_wok" + col, col, .38, .10, metallic=.55, bump=.10, bscale=7); R = (r * r + h * h) / (2 * h); A = math.asin(min(1, r / R)); O = [(R * math.sin(A * i / 14), R - R * math.cos(A * i / 14)) for i in range(15)]; t = .030
    lathe(f"{n}_b", O + [(r + .018, h + .012), (r + .010, h + .028), (r - .012, h + .022)] + [(max(0, a - t * a / r), b + t) for a, b in O[::-1]], m, g, n=80); z = h - .03
    loop = lambda s, q: bar(f"{n}_l{q}", [(s * (r - .03), -.15, z), (s * (r + .10), -.13, z + .04), (s * (r + .15), 0, z + .05), (s * (r + .10), .13, z + .04), (s * (r - .03), .15, z)], .022, m, g, 10, 24); loop(-1, 0)
    if handle == "loops": loop(1, 1)
    else: bar(f"{n}_s", [(r - .03, 0, z), (r + .12, 0, z + .04), (r + .26, 0, z + .08)], .030, m, g, 12, 12); bar(f"{n}_h", [(r + .24, 0, z + .075), (r + .52, 0, z + .16), (r + .84, 0, z + .25)], .056, pmat("kit_wokwood", "#7A4A28", .5, .15, bump=.1, bscale=8), g, 16, 16)
    grip(g, (r + .55, 0, z + .165) if handle == "long" else (r + .13, 0, z + .05), (1, 0, .3) if handle == "long" else (0, 1, 0), (0, 0, -1)); grip(g, (-(r + .13), 0, z + .05), (0, 1, 0), (1, 0, 0)); g["top"] = h


@prop
def wok_stack(g, n, count=3, r=.80, step=.15, seed=2, **k):
    """nested woks, handles pointing different ways"""
    rs = random.Random(seed)
    for i in range(count): e = empty(f"{n}_e{i}", (rs.uniform(-.015, .015), rs.uniform(-.015, .015), i * step), g); e.rotation_euler = (0, 0, rad(rs.uniform(-40, 40) + 70 * i)); K.REG["wok"](e, f"{n}_w{i}", r=r, handle="loops" if i % 2 else "long")
    g["top"] = (count - 1) * step + .34


@prop
def bubbles(g, n, count=26, box=(2.2, 1.0, 1.8), size=(.03, .13), seed=4, **k):
    """soap bubbles in a box above the origin; move them with bubbles_key()"""
    rs = random.Random(seed); src = None
    for i in range(count):
        r = size[0] + (size[1] - size[0]) * rs.random() ** 2.2; p = [rs.uniform(-.5, .5) * box[0], rs.uniform(-.5, .5) * box[1], rs.uniform(.05, 1) * box[2]]
        if src is None: o = src = E.sphere(f"{n}_steam{i}", 1, p, _soap(), g, seg=48)
        else: o = src.copy(); o.name = f"{n}_steam{i}"; _link(o, g); o.location = p
        for q in o.data.polygons: q.use_smooth = True
        o.scale = (r,) * 3; o.visible_shadow = False; o["r"] = r; o["p"] = p; o["seed"] = rs.random()
    g["box"] = box


def bubbles_key(g, f0, f1, fps=24, rise=.55, sway=.10, every=3):
    """plain keyframes: each bubble rises, sways, pops at the top and starts again at the bottom. Loops need no handler"""
    bx = g["box"]; L = bx[2]
    for o in g.children:
        if "p" not in o: continue
        p, r, s = o["p"], o["r"], o["seed"]; v = rise * (1.25 - 3 * r) * (.8 + .4 * s); last = None
        for f in range(f0, f1 + 1, every):
            t = (f - f0) / fps; q = p[2] + v * t; c = int(q / L); u = q - c * L; o.location = (p[0] + sway * math.sin(2.1 * t + 9 * s) + .13 * bx[0] * math.sin(5 * s + 2.4 * c), p[1] + sway * .6 * math.cos(1.7 * t + 7 * s), u); b = min(1, u / .10) * (1 if u < L - v * every / fps else 0); o.scale = (max(.001, r * b),) * 3
            if last is not None and c != last:      # the jump back happens while it is invisible
                keep = o.location.copy(); o.location.z = L; o.scale = (.001,) * 3; o.keyframe_insert("location", frame=f - 1); o.keyframe_insert("scale", frame=f - 1); o.location = keep; o.scale = (.001,) * 3
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f); last = c


@prop
def foam(g, n, w=1.3, d=.8, h=.22, count=900, seed=5, size=(.03, .105), **k):
    """heap of suds lying on water or in a basin (origin = water level)"""
    rs = random.Random(seed); B = []
    for i in range(count):
        a, q = rs.uniform(0, 6.283), math.sqrt(rs.random()); x, y = q * math.cos(a), q * math.sin(a); top = h * (1 - q * q) * (.65 + .35 * math.sin(5 * x + seed) * math.cos(4 * y)); r = (size[0] + (size[1] - size[0]) * rs.random() ** 1.8) * (1 - .35 * q); B.append((x * w / 2, y * d / 2, max(0, top) * rs.uniform(.55, 1), r))
    _joined(f"{n}_f", B, _foam(), g)


@prop
def water(g, n, h=1.0, r=.050, splash=True, **k):
    """clear stream falling from (0,0,h) to the origin, with a ring of splashes"""
    P = [(0, h)] + [(r * (1 - .35 * (i / 10) ** .6) * (1 + .07 * math.sin(i * 2.2)), h * (1 - i / 10)) for i in range(11)] + [(0, 0)]; lathe(f"{n}_steam_w", P[::-1], _wet("kit_waterfall", a=.16), g, n=28)
    if splash: rs = random.Random(6); _joined(f"{n}_steam_s", [(math.cos(a) * q, math.sin(a) * q, rs.uniform(.01, .16) * (1.3 - q * 3), rs.uniform(.008, .022)) for a, q in ((rs.uniform(0, 6.28), rs.uniform(.06, .30)) for _ in range(34))], _wet(), g)


# ------------------------------------------------------------------ trash
@prop
def trash_bag(g, n, r=.52, h=.92, neck=.46, tuft=.20, col="#17181B", seed=7, **k):
    """full black trash bag with a gathered neck to hold it by (g["neck"] = its middle) and a loose frill on top. h = height of the full part"""
    N, Z = 192, 90; rs = random.Random(seed); fo = [(rs.randint(7, 19), rs.uniform(0, 6.28), rs.uniform(.6, 1)) for _ in range(5)]; lu = [(rs.randint(2, 4), rs.uniform(1.5, 4), rs.uniform(0, 6.28)) for _ in range(5)]; V = []; H = h + neck + tuft; rn = .080
    for j in range(Z + 1):
        z = H * j / Z; t = z / h
        if t <= 1: q = max(math.sin(math.pi * min(1, t ** .72 * .93)) ** .62 * r if t > 0 else 0, .02); cr = .12 + 1.0 * max(0, (t - .22) / .78) ** 1.3
        if t <= 1: u = max(0, (t - .80) / .20); u = u * u * (3 - 2 * u); q = q * (1 - u) + (rn + .035) * u; cr = cr * (1 - u) + .75 * u
        elif z < h + neck: q = rn + .035 * (1 - min(1, (z - h) / .12)); cr = .75
        else: u = (z - h - neck) / tuft; q = rn + .16 * u ** .7; cr = .75 + .5 * u
        for i in range(N): a = 2 * math.pi * i / N; f = sum(w * abs(math.sin(k_ * a / 2 + p)) for k_, p, w in fo) / 5 - .45; b = sum(math.sin(k_ * a + p + v * min(t, 1) * 3) for k_, v, p in lu) / 5; R = q * (1 + cr * .55 * f + .20 * b * (t < .8)); V.append((R * math.cos(a), R * math.sin(a) * .94, max(0, z + (.02 * b if t < 1 else .10 * f * max(0, (z - h - neck) / tuft)))))
    F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(Z) for i in range(N)] + [tuple(range(N))[::-1]]; me = bpy.data.meshes.new(f"{n}_b"); me.from_pydata(V, [], F); me.update(); m = pmat("kit_trash" + col, col, .28, .35, spec=.55, bump=.45, bscale=7); o = _finish(f"{n}_b", me, m, g); sd = o.modifiers.new("t", "SOLIDIFY"); sd.thickness = .008
    g["hang"] = 1; g["neck"] = (0, 0, h + neck * .5); g["knot"] = (0, 0, h + neck * .5)
    for a in range(0, 360, 45): grip(g, (0, 0, h + neck * .5), (0, 0, 1), (math.cos(rad(a)), math.sin(rad(a)), 0))


# ------------------------------------------------------------------ laptop with an essay that grows
ESSAY = "My family owns a small restaurant. I grew up in Booth Four, between the wall phone and the kitchen door. I learned fractions from recipes and patience from my grandmother. Every night we close at ten, and that is when my homework begins. Nobody in my family has gone to college yet. I want to be the first,"
MORE = (" and not", " the last.")


@prop
def essay_laptop(g, n, title="Why Yale?", text=ESSAY, pages=(), size=.066, light=0, **k):
    """the kit's laptop with readable text; pages = further texts for later moments, shown with page_set / page_key"""
    a = dict(app="doc", size=size); K.REG["laptop"](g, n, title=title, text=text, light=light, **a); s0 = next(o for o in g.children_recursive if o.name.startswith(f"{n}_screen")); s0["page"] = 0
    for i, t in enumerate(pages): o = s0.copy(); o.data = s0.data.copy(); o.name = f"{n}_screen_p{i + 1}"; _link(o, s0.parent); o["page"] = i + 1; o.data.materials.clear(); o.data.materials.append(pic(draw("screen", 1.55, .91, title=title, text=t, **a), .80))
    page_set(g, 0)


def _pages(g): return [o for o in g.children_recursive if "page" in o]
def page_set(g, i):
    for o in _pages(g): o.hide_render = o.hide_viewport = o["page"] != i
def page_key(g, i, frame): page_set(g, i); [o.keyframe_insert("hide_render", frame=frame) for o in _pages(g)]


# ------------------------------------------------------------------ menu board above the kitchen
def menu_dish(obj, out=None):
    """the lit menu board of set_kit (S["screens"]["menu"]) gets a steamer of soup dumplings instead of the burger. Works on a copy of the picture, so other scenes keep theirs"""
    import os; from PIL import Image, ImageDraw, ImageFilter
    nd = next(n for n in obj.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"); src = bpy.path.abspath(nd.image.filepath); fn = out or os.path.join(K.OUT, "menu_xiaolongbao.png")
    im = Image.open(src).convert("RGB"); q = im.width / 2800; S = 3; P = Image.new("RGB", (374 * S, 296 * S), (246, 232, 216)); d = ImageDraw.Draw(P); s = lambda *v: [x * S for x in v]; d.text((187 * S, 32 * S), "招牌 小笼包", font=K.font("msyhbd.ttc", 34 * S), fill=(120, 92, 84), anchor="mm")
    d.ellipse(s(38, 196, 336, 286), fill=(150, 98, 50)); d.rectangle(s(38, 176, 336, 241), fill=(178, 122, 66)); [d.line(s(38, y, 336, y), fill=(140, 90, 46), width=2 * S) for y in (196, 216)]; d.ellipse(s(38, 130, 336, 222), fill=(196, 140, 78)); d.ellipse(s(54, 140, 320, 212), fill=(196, 164, 112))
    for x, y in ((130, 142), (187, 134), (244, 142), (98, 166), (158, 168), (216, 168), (276, 166), (128, 190), (187, 194), (246, 190)):
        d.ellipse(s(x - 33, y - 25, x + 33, y + 17), fill=(150, 116, 78)); d.ellipse(s(x - 32, y - 28, x + 32, y + 12), fill=(236, 218, 184)); [d.line(s(x, y - 25, x + 27 * math.cos(a), y - 9 + 15 * math.sin(a)), fill=(172, 138, 98), width=2 * S) for a in (.3, .9, 1.57, 2.2, 2.85)]; d.ellipse(s(x - 6, y - 32, x + 6, y - 21), fill=(190, 156, 112))
    for x in (150, 187, 224): d.line([(S * (x + 7 * math.sin(t / 5)), S * (108 - t * 1.1)) for t in range(34)], fill=(226, 208, 190), width=5 * S)
    P = P.filter(ImageFilter.GaussianBlur(1.4 * S)).resize((int(374 * q), int(296 * q)), Image.LANCZOS); im.paste(P, (int(1613 * q), int(20 * q))); os.makedirs(os.path.dirname(fn), exist_ok=True); im.save(fn); nd.image = bpy.data.images.load(fn, check_existing=False); return fn
