"""props_ep3.py - props of Episode 3 for props_kit: rangoon, old_teapot, soy_packet, puff, flames, floaters, bolts, doc_laptop, planet ring. Origin bottom centre, front -Y."""
import math, os, random, hashlib
import bpy, numpy as np
from mathutils import Vector, Matrix, noise
import brick_engine as E, figure_sculpt as FS, props_a as PA, props_kit as K
from brick_engine import empty, hexc, _link
from figure_sculpt import pmat, block, _finish
from props_kit import prop, grip, body_grips, sheet, pic, font, wrap, lathe, slab
rad = math.radians; WF = K.WF


def _mesh(name, V, F, mat, parent, cols=None, uv=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.update()
    if cols is not None: a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.concatenate([np.asarray(cols, np.float32), np.ones((len(V), 1), np.float32)], 1).ravel())
    if uv is not None:
        q = me.uv_layers.new(name="UVMap").data
        for l in me.loops: q[l.index].uv = uv[l.vertex_index]
    o = _finish(name, me, mat, parent)
    for p in me.polygons: p.use_smooth = smooth
    return o


def glow(name, col, strength, alpha=1.0, fade=None, core=None):
    """light-giving material; fade = (z0, z1) object height over which it dissolves, core = colour at the bottom"""
    if name in FS._M: return FS._M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); e = N.new("ShaderNodeEmission"); e.inputs[0].default_value = (*hexc(col), 1); e.inputs[1].default_value = strength
    if fade or alpha < 1:
        mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); mx.inputs[0].default_value = alpha
        if fade:
            tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value = fade; r.inputs[3].default_value, r.inputs[4].default_value = alpha, 0.0; r.interpolation_type = "SMOOTHSTEP"; L.new(sp.outputs[2], r.inputs[0])
            lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; iv = N.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1.0; L.new(lw.outputs["Facing"], iv.inputs[1]); L.new(r.outputs[0], mm.inputs[0]); L.new(iv.outputs[0], mm.inputs[1]); L.new(mm.outputs[0], mx.inputs[0])
            if core:
                c = N.new("ShaderNodeValToRGB"); c.color_ramp.elements[0].color = (*hexc(core), 1); c.color_ramp.elements[1].color = (*hexc(col), 1); c.color_ramp.elements[1].position = .55; r2 = N.new("ShaderNodeMapRange"); r2.inputs[1].default_value, r2.inputs[2].default_value = fade; L.new(sp.outputs[2], r2.inputs[0]); L.new(r2.outputs[0], c.inputs[0]); L.new(c.outputs[0], e.inputs[0])
    else: L.new(e.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"; FS._M[name] = m; return m


# ------------------------------------------------------------------ food
def crust():
    if "k3_crust" in FS._M: return FS._M["k3_crust"]
    m = pmat("k3_crust", "#D08A34", .42, .22, bump=.35, bscale=26, sss=.10, spec=.45); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; a = N.new("ShaderNodeAttribute"); a.attribute_name = "Col"
    for q in list(b.inputs["Base Color"].links): L.remove(q)
    L.new(a.outputs["Color"], b.inputs["Base Color"]); return m


@prop
def rangoon(g, n, seed=3, **k):
    """one Crab Rangoon: square wrapper, four corners pinched together over the filling, fried golden. About 1.2 wide, .55 high"""
    A_, R_ = 288, 130; rs = random.Random(seed); th = np.linspace(0, 2 * math.pi, A_, endpoint=False); t = np.linspace(0, 1, R_)[1:]; T, H = np.meshgrid(t, th, indexing="ij"); c = np.abs(np.cos(2 * H)); S = np.where(np.abs(np.cos(H)) > np.abs(np.sin(H)), 1, 1) * c
    q4 = np.minimum(np.abs(np.sin(H)), np.abs(np.cos(H))); q4 = np.arcsin(np.clip(q4, 0, 1)); rho = .345 + .285 * np.exp(-(q4 / .26) ** 1.5); X, Y = rho * T * np.cos(H), rho * T * np.sin(H); r = rho * T
    axd = np.minimum(np.abs(X), np.abs(Y)); base = .035 + .17 * T ** 3.2 * np.exp(-(q4 / .30) ** 2) + .05 * T ** 4
    pil = .30 * np.clip(1 - T ** 2.4, 0, 1) ** .62 * (1 - .55 * np.exp(-(q4 / .13) ** 2) * (T < 2)); rid = (.245 * (1 - T) ** .55 + .035) * np.exp(-(axd / .040) ** 2) * np.clip((1 - T) * 9, 0, 1); pk = .10 * np.exp(-(r / .13) ** 2)
    Z = base + np.maximum(pil, 0) + rid + pk; bub = np.zeros_like(Z)
    for _ in range(95):
        a, d = rs.uniform(0, 6.283), rs.uniform(.12, .5); bx, by, br = d * math.cos(a), d * math.sin(a), rs.uniform(.012, .040); e = 1 - ((X - bx) ** 2 + (Y - by) ** 2) / br ** 2; bub = np.maximum(bub, np.sqrt(np.clip(e, 0, 1)) * br * .55)
    Z = Z + bub * np.clip((1 - T) * 8, 0, 1); zb = base * .96 - .035 * np.clip(1 - T ** 3, 0, 1); zb = np.where(T > .999, base, zb)
    nz = np.array([[noise.fractal(Vector((X[i, j] * 7, Y[i, j] * 7, seed)), 1, 2, 3) for j in range(A_)] for i in range(R_ - 1)]); dark = np.clip(.95 * np.exp(-(axd / .030) ** 2) * np.clip(T * 1.6 - .1, 0, 1) + 1.0 * np.clip((T - .80) / .20, 0, 1) ** 1.4 + .28 * nz, 0, 1); lt = np.clip(bub * 26, 0, 1) * .5
    lin = lambda h: np.array(hexc(h)); C = lin("#D9963C") * (1 - dark[..., None]) + lin("#8A4312") * dark[..., None]; C = C * (1 - lt[..., None]) + lin("#EDBB66") * lt[..., None]
    V = [(0, 0, float(Z[0].mean()))] + list(zip(X.ravel(), Y.ravel(), Z.ravel())) + [(0, 0, 0.0)] + list(zip(X.ravel(), Y.ravel(), np.maximum(zb, 0).ravel())); M_ = R_ - 1; o1, o2 = 1, 2 + M_ * A_; ix = lambda o, i, j: o + i * A_ + j % A_; F = []
    for j in range(A_): F.append((0, ix(o1, 0, j), ix(o1, 0, j + 1))); F.append((o2 - 1, ix(o2, 0, j + 1), ix(o2, 0, j)))
    for i in range(M_ - 1):
        for j in range(A_): F.append((ix(o1, i, j), ix(o1, i + 1, j), ix(o1, i + 1, j + 1), ix(o1, i, j + 1))); F.append((ix(o2, i, j), ix(o2, i, j + 1), ix(o2, i + 1, j + 1), ix(o2, i + 1, j)))
    for j in range(A_): F.append((ix(o1, M_ - 1, j), ix(o2, M_ - 1, j), ix(o2, M_ - 1, j + 1), ix(o1, M_ - 1, j + 1)))
    cc = np.concatenate([C[0].mean(0)[None], C.reshape(-1, 3), C[0].mean(0)[None], C.reshape(-1, 3) * .72]); _mesh(f"{n}_b", V, F, crust(), g, cc)
    ch = pmat("k3_cheese", "#F1E3C4", .38, .2, sss=.25, bump=.2, bscale=9)      # the filling shows where two seams have opened
    for a, d, z, s in ((45, .085, .44, .075), (62, .15, .40, .055), (30, .14, .405, .05)): E_ = PA.lathe(f"{n}_c{a}", [(0, -.7), (.6, -.62), (.95, -.2), (1, .15), (.8, .6), (.4, .9), (0, 1)], ch, g, (d * math.cos(rad(a)), d * math.sin(rad(a)), z), 24); E_.scale = (s, s, s * .8)
    body_grips(g, .34, .2)


@prop
def small_plate(g, n, r=.80, band=True, **k):
    """the restaurant's round plate, empty"""
    m = PA.china(); lathe(f"{n}_p", [(0, .03), (r * .52, .03), (r * .56, 0), (r * .60, 0), (r * .62, .035), (r * .96, .115), (r, .135), (r * .985, .152), (r * .93, .140), (r * .60, .066), (0, .062)], m, g, n=96)
    if band: lathe(f"{n}_r", [(r * .905, .1375), (r * .93, .1425), (r * .945, .1455), (r * .945, .1485), (r * .905, .1410)], pmat("k3_band", "#2C4F8C", .4, .2), g, n=96)
    body_grips(g, r * .9, .1)


# ------------------------------------------------------------------ Grandpa's tea
LABEL = ("GRANDPA'S TEA.", "STEEPING SINCE", "1978.", "DO NOT DRINK.")
def label_pic(w, h):
    from PIL import Image, ImageDraw, ImageFilter
    fn = os.path.join(K.OUT, "k3_label.png"); os.makedirs(K.OUT, exist_ok=True); W = 2000; H = int(W * h / w); rs = random.Random(4); im = Image.new("RGB", (W, H), (232, 210, 160)); nz = Image.effect_noise((W // 8, H // 8), 60).resize((W, H), Image.BICUBIC); im = Image.composite(im, Image.new("RGB", (W, H), (196, 160, 104)), nz.point(lambda v: min(255, v + 80))); d = ImageDraw.Draw(im)
    for x, y, r in ((W * .93, H * .16, H * .26), (W * .05, H * .94, H * .22)): d.ellipse([x - r, y - r, x + r, y + r], outline=(168, 118, 66), width=16)      # tea rings
    im = im.filter(ImageFilter.GaussianBlur(3)); d = ImageDraw.Draw(im); lh = H * .86 / 4
    for i, q in enumerate(LABEL):
        z = 40
        while d.textlength(q, font=font("segoeprb.ttf", z + 4)) < W * .80 and (z + 4) * 1.12 < lh * 1.02: z += 4
        f = font("segoeprb.ttf", z); L = Image.new("RGBA", (W, int(lh * 1.6)), (0, 0, 0, 0)); e = ImageDraw.Draw(L); x = (W - d.textlength(q, font=f)) / 2; c = (150, 26, 20, 255) if i == 3 else (44, 26, 20, 255)
        [e.text((x + a, lh * .8 + b), q, font=f, fill=c, anchor="lm") for a in (-3, 0, 3) for b in (-3, 0, 3)]; L = L.rotate(rs.uniform(-1.0, 1.0), Image.BICUBIC); im.paste(L, (0, int(H * .055 + i * lh - lh * .30)), L)
    im.save(fn); return fn


@prop
def old_teapot(g, n, label=True, **k):
    """ancient dark clay teapot with a yellowed handwritten label. Spout -X, handle +X, label to -Y"""
    c = pmat("k3_clay", "#5A3527", .62, .10, bump=.55, bscale=9, mottle=.35); z = .60
    lathe(f"{n}_b", [(0, 0), (.44, 0), (.47, .02), (.50, .10), (.62, .17), (.70, .30), (.735, .48), (.735, .66), (.69, .84), (.585, .99), (.52, 1.03), (.46, 1.04), (0, 1.04)], c, g, n=96); lid = empty(f"{n}_lid", (0, 0, 0), g); lathe(f"{n}_l", [(.50, 1.04), (.505, 1.075), (.44, 1.13), (.28, 1.20), (.12, 1.235), (0, 1.24)], c, lid, n=96); lathe(f"{n}_k", [(0, 1.22), (.07, 1.23), (.075, 1.28), (.125, 1.32), (.13, 1.38), (.09, 1.43), (0, 1.445)], c, lid, n=40)
    PA.tube(f"{n}_sp", [(-.54, 0, .34), (-.80, 0, .38), (-.92, 0, .62), (-.97, 0, .86), (-1.16, 0, 1.06)], [.23, .19, .145, .115, .095], c, g, 28, 48); PA.tube(f"{n}_h", [(.56, 0, .92), (.82, 0, 1.03), (1.04, 0, .94), (1.10, 0, .66), (1.02, 0, .38), (.82, 0, .25), (.60, 0, .30)], [.078, .078, .078], c, g, 18, 60)
    gold = pmat("k3_gold", "#C99A3E", .35, .2, metallic=.7); R0 = lambda h: float(np.interp(h, (.10, .17, .30, .48, .66, .84, .99), (.50, .62, .70, .735, .735, .69, .585)))
    P = [(math.sin(rad(a)) * (R0(h) + .004), -math.cos(rad(a)) * (R0(h) + .004), h) for a, h in ((-64, .92), (-70, .80), (-62, .70), (-72, .58), (-66, .44), (-76, .30))]; PA.tube(f"{n}_mend", P, [.013, .009], gold, g, 8, 40)      # an old crack mended with gold
    if label:
        a1 = rad(54); h0, h1 = .20, .88; nu, nv = 64, 24; w, h = 2 * a1 * .73, (h1 - h0); V, U = [], []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; a = (u - .5) * 2 * a1; z = h0 + v * h; r = R0(z) + .010 + .012 * max(0, abs(u - .5) * 2 - .86) * 4; V.append((r * math.sin(a), -r * math.cos(a), z)); U.append((u, v))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; o = _mesh(f"{n}_label", V, F, pic(label_pic(w, h), 0, .85), g, None, U); sd = o.modifiers.new("t", "SOLIDIFY"); sd.thickness = .006
    for d in ((-1, 0, 0), (-1, .8, 0), (-1, -.8, 0), (0, 1, 0), (0, -1, 0)): grip(g, (1.10, 0, .66), (0, 0, 1), d)
    for d in ((0, 0, -1), (-.6, 0, -1), (0, .8, -1), (0, -.8, -1)): grip(g, (.86, 0, 1.03), (1, 0, 0), d)
    body_grips(g, .74, .56); g["spout"] = (-1.17, 0.0, 1.08)


@prop
def soy_packet(g, n, w=.34, h=.23, **k):
    """takeout soy sauce packet lying in the XZ plane, front -Y"""
    from PIL import Image, ImageDraw
    fn = os.path.join(K.OUT, "k3_soy.png"); W, H = 1200, int(1200 * h / w); im = Image.new("RGB", (W, H), (52, 24, 14)); d = ImageDraw.Draw(im); [d.line([(x, 0), (x, H)], fill=(226, 214, 190), width=10) for x in [*range(0, 110, 22), *range(W - 110, W + 1, 22)]]; d.rectangle([110, 0, W - 110, int(H * .10)], fill=(226, 214, 190)); d.rectangle([110, int(H * .90), W - 110, H], fill=(226, 214, 190)); d.rounded_rectangle([170, int(H * .20), W - 170, int(H * .80)], 60, fill=(188, 34, 26)); d.text((W / 2, H * .40), "SOY", font=font("arialbd.ttf", 210), fill=(252, 240, 214), anchor="mm"); d.text((W / 2, H * .64), "SAUCE", font=font("arialbd.ttf", 170), fill=(252, 240, 214), anchor="mm"); os.makedirs(K.OUT, exist_ok=True); im.save(fn)
    V, U, F = [], [], []; nu, nv = 40, 28
    for s in (0, 1):
        for j in range(nv + 1):
            for i in range(nu + 1): u, v = i / nu, j / nv; q = max(0, min(1, (u - .07) / .20, (.93 - u) / .20)) ; p = max(0, min(1, (v - .05) / .3, (.95 - v) / .3)); f = (math.sin(q * math.pi / 2) * math.sin(p * math.pi / 2)) ** .8; V.append(((u - .5) * w, (-1 if s == 0 else 1) * (.004 + .030 * f) - .034, (v - .5) * h)); U.append((u, v))
    M_ = (nu + 1) * (nv + 1); ix = lambda s, i, j: s * M_ + j * (nu + 1) + i
    for j in range(nv):
        for i in range(nu): F.append((ix(0, i, j), ix(0, i + 1, j), ix(0, i + 1, j + 1), ix(0, i, j + 1))); F.append((ix(1, i, j), ix(1, i, j + 1), ix(1, i + 1, j + 1), ix(1, i + 1, j)))
    rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]): F.append((ix(0, *a), ix(1, *a), ix(1, *b), ix(0, *b)))
    m = pic(fn, 0, .25, .5); _mesh(f"{n}_b", V, F, m, g, None, U)


# ------------------------------------------------------------------ effects
@prop
def puff(g, n, w=1.5, h=1.0, d=.6, count=30, seed=5, tail=0, **k):
    """giant cartoon puff of steam made of soft white blocks; origin = its middle. tail > 0: smaller blocks trail away towards +X"""
    m = pmat("k3_puff", "#B4BAC2", .75, 0, sss=.35, spec=.2); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.95, .97, 1, 1); b.inputs["Emission Strength"].default_value = .03; m.cycles.emission_sampling = "NONE"; rs = random.Random(seed)
    for i in range(count):
        a, q = rs.uniform(0, 6.283), rs.random() ** .6; x, z = q * math.cos(a) * w / 2, q * math.sin(a) * h / 2; s = (.46 - .26 * q) * h * rs.uniform(.75, 1.15); block(f"{n}_{i}", (s, s * .95, s * .92), (x, rs.uniform(-.5, .5) * d * (1 - q * .5), z), m, g, s * .30, rot=(rs.uniform(-.10, .10), rs.uniform(-.12, .12), rs.uniform(-.2, .2)))
    for i in range(tail): s = .20 * h * (1 - .75 * i / tail); block(f"{n}_t{i}", (s,) * 3, (w * .52 + i * .17 * w, rs.uniform(-.1, .1), -.10 * i * h + rs.uniform(-.06, .06)), m, g, s * .2, rot=(rs.random(), rs.random(), 0))


def _flame(name, h, r, bend, mat, parent, loc, seed):
    P = [(0, 0), (.55, .01), (.92, .10), (1, .22), (.90, .38), (.66, .56), (.38, .74), (.16, .90), (0, 1.0)]; n = 20; V, F = [], []; rs = random.Random(seed); ph = rs.uniform(0, 6)
    zs = np.linspace(0, 1, 26)
    for z in zs:
        q = float(np.interp(z, [p[1] for p in P], [p[0] for p in P])) * r; cx = bend * r * 1.6 * z ** 1.6 * math.sin(3.6 * z + ph); cy = bend * r * z ** 1.6 * math.cos(3.1 * z + ph)
        for i in range(n): a = 6.2832 * i / n; V.append((cx + q * math.cos(a), cy + q * .8 * math.sin(a), z * h))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(zs) - 1) for i in range(n)]; o = _mesh(name, V, F, mat, parent); o.location = loc; o.visible_shadow = False; return o


@prop
def flames(g, n, w=1.9, d=1.35, count=26, seed=2, size=(.30, .72), light=60, front=.35, **k):
    """ring of blue fire round a keyboard of w x d on z = 0; front = height factor of the flames nearest to -Y. Every flame is an object: scale.z and rotation can be keyed"""
    rs = random.Random(seed)
    for i in range(count):
        t = i / count * 4; s = int(t); u = t - s; x, y = [(-w / 2 + u * w, -d / 2), (w / 2, -d / 2 + u * d), (w / 2 - u * w, d / 2), (-w / 2, d / 2 - u * d)][s]; k_ = front if s == 0 else .55 + .45 * (y + d / 2) / d; h = rs.uniform(*size) * k_; r = .085 + .085 * h
        H = round(h * 20) / 20; _flame(f"{n}_o{i}", H, r * 1.25, .9, glow(f"k3_fire_o{H}", "#1D5BFF", 1.5, .85, (H * .15, H * 1.02), "#59C8FF"), g, (x + rs.uniform(-.05, .05), y + rs.uniform(-.05, .05), 0), i); _flame(f"{n}_i{i}", H * .62, r * .62, .8, glow(f"k3_fire_i{H}", "#6FD4FF", 1.9, .95, (H * .10, H * .64), "#EFFCFF"), g, (x, y, .005), i)
    if light:
        for sx in (-1, 1): l = bpy.data.lights.new(f"{n}_l", "POINT"); l.energy = light; l.color = (.18, .45, 1); l.shadow_soft_size = .35; o = bpy.data.objects.new(f"{n}_l{sx}", l); o.location = (sx * w * .42, 0, .55); _link(o, g); o.visible_camera = o.visible_glossy = False


TEXTS = (("E = mc²", "cambriab.ttf", .30), ("“To be, or not to be”", "georgiaz.ttf", .215), ("a² + b² = c²", "cambriab.ttf", .27), ("F = ma", "cambriab.ttf", .32), ("“All the world’s a stage”", "georgiaz.ttf", .20), ("∫ eˣ dx = eˣ + C", "cambriab.ttf", .25), ("π ≈ 3.14159", "cambriab.ttf", .25), ("“This above all”", "georgiaz.ttf", .22), ("Σ 1/2ⁿ = 1", "cambriab.ttf", .26), ("√2", "cambriab.ttf", .36))


def words3d(name, text, face, size, mat, parent):
    c = bpy.data.curves.new(name, "FONT"); c.body = text; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .018; c.bevel_depth = .004; c.resolution_u = 4; fp = WF + face; c.font = bpy.data.fonts.load(fp if os.path.exists(fp) else WF + "georgiab.ttf", check_existing=True)
    o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = bpy.data.objects.new(name, me); me.materials.clear(); me.materials.append(mat); _link(q, parent); q.visible_shadow = False; return q


def bolt(name, a, b, mat, parent=None, w=.10, seed=1, jag=.16, branches=2, facing=(0, -1, 0)):
    """blocky lightning from a to b (world points), flat towards `facing`"""
    rs = random.Random(seed); a, b = Vector(a), Vector(b); d = b - a; f = Vector(facing).normalized(); s = d.cross(f).normalized(); n = 8; P = [a + d * (i / n) + s * (0 if i in (0, n) else (1 if i % 2 else -1) * jag * d.length * rs.uniform(.35, .75)) for i in range(n + 1)]
    V, F = [], []; dl = d.normalized()
    for i in range(n):
        p, q = P[i], P[i + 1]; w0, w1 = w * (1 - i / n) + .012, w * (1 - (i + 1) / n) + .012; t = (q - p).normalized(); u = t.cross(f).normalized(); p2, q2 = p - t * w0 * .35, q + t * w1 * .35; k = len(V)
        for y in (-.03, .03): V += [p2 + u * w0 + f * y, p2 - u * w0 + f * y, q2 - u * w1 + f * y, q2 + u * w1 + f * y]
        F += [(k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4), (k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 6, k + 2), (k + 2, k + 6, k + 7, k + 3), (k + 3, k + 7, k + 4, k)]
    o = _mesh(name, V, F, mat, parent, smooth=False); o.visible_shadow = False
    for j in range(branches): i = 2 + 2 * j; e = P[i] + (dl * .62 + s * (.75 if j % 2 else -.75)) * d.length * .30; bolt(f"{name}_b{j}", P[i], e, mat, parent, w * .5, seed * 7 + j, jag, 0, facing)
    return o


@prop
def ring(g, n, r=1.6, col="#FF9A5A", **k):
    """Saturn ring: two thin flat bands"""
    for i, (a, b, s) in enumerate(((1.0, 1.16, 1.5), (1.20, 1.30, .8))): o = lathe(f"{n}_{i}", [(r * a, 0), (r * b, 0), (r * b, .012), (r * a, .012), (r * a, 0)], glow(f"k3_ring{i}{col}", col, s, .75), g, n=128); o.visible_shadow = False


# ------------------------------------------------------------------ the essay screen
def doc_pic(tag, title, head="", text="", zoom=1.0, cursor=False, W=3100):
    """a plain word processor of our own (no brand). -> (path, (u, v) of the writing position in 0..1)"""
    from PIL import Image, ImageDraw
    H = int(W * .91 / 1.55); im = Image.new("RGB", (W, H), (226, 230, 237)); d = ImageDraw.Draw(im); u = H / 100; ink = (30, 32, 40)
    d.rectangle([0, 0, W, 15 * u], fill=(247, 248, 250)); d.rounded_rectangle([3 * u, 2.6 * u, 10.6 * u, 12.6 * u], u, fill=(63, 104, 176)); [d.rectangle([4.7 * u, y * u, x * u, (y + 1.1) * u], fill=(255, 255, 255)) for y, x in ((5, 8.9), (7.3, 8.9), (9.6, 7.4))]; f = font("segoeuib.ttf", 8.0 * u); d.text((14 * u, 7.5 * u), title, font=f, fill=ink, anchor="lm")
    d.rectangle([0, 15 * u, W, 22.5 * u], fill=(238, 241, 246)); f = font("segoeui.ttf", 4.3 * u); x = 14 * u
    for q, fn_ in (("100%", "segoeui.ttf"), ("Georgia", "georgia.ttf"), ("12", "segoeui.ttf"), ("B", "georgiab.ttf"), ("I", "georgiai.ttf"), ("U", "georgia.ttf")): f = font(fn_, 4.3 * u); d.text((x, 18.8 * u), q, font=f, fill=(84, 90, 104), anchor="lm"); x += d.textlength(q, font=f) + 5.5 * u; d.line([(x - 2.7 * u, 16.8 * u), (x - 2.7 * u, 20.9 * u)], fill=(203, 208, 218), width=int(.25 * u))
    x0, x1 = W * .10, W * .90; d.rectangle([x0 + u * .5, 26.6 * u, x1 + u * .5, H], fill=(205, 210, 220)); d.rectangle([x0, 26 * u, x1, H], fill=(255, 255, 255)); m = 6.5 * u; y = 32 * u; cw = x1 - x0 - 2 * m
    if head: z = 9.5 * u; f = font("georgiab.ttf", z); L = wrap(d, head, f, cw); [d.text((x0 + m, y + i * z * 1.15), q, font=f, fill=ink) for i, q in enumerate(L)]; y += len(L) * z * 1.15 + 3 * u
    f = font("georgia.ttf", 7.6 * u * zoom); lh = f.size * 1.28; L = wrap(d, text, f, cw) if text else [""]; [d.text((x0 + m, y + i * lh), q, font=f, fill=ink) for i, q in enumerate(L)]; cx, cy = x0 + m + d.textlength(L[-1], font=f) + .8 * u, y + (len(L) - 1) * lh
    fn = os.path.join(K.OUT, f"k3_doc_{tag}.png"); os.makedirs(K.OUT, exist_ok=True); im.save(fn); print("DOC", tag, "last line ends at", round((cy + lh) / H, 2)); return fn, (cx / W, 1 - cy / H, f.size * 1.2 / H)


@prop
def doc_laptop(g, n, pages=(), glow_=.62, light=0, open=108, **k):
    """laptop with readable documents: pages = [dict(tag, title, head, text)], shown with page_set; the cursor of page i is an object with ["page"] = i, blink it with hide_render"""
    P = [doc_pic(**p) for p in pages]; K.REG["laptop"](g, n, picture=P[0][0], glow=glow_, light=light, open=open); s0 = next(o for o in g.children_recursive if o.name.startswith(f"{n}_screen")); s0["page"] = 0; sw, sh = 1.55, .91; g["cursors"] = 1
    for i, (fn, (u, v, h)) in enumerate(P):
        if i: o = s0.copy(); o.data = s0.data.copy(); o.name = f"{n}_screen_p{i}"; _link(o, s0.parent); o["page"] = i; o.data.materials.clear(); o.data.materials.append(pic(fn, glow_))
        c = block(f"{n}_cursor{i}", (.0085, .002, h * sh), ((u - .5) * sw + .004, -.0165, .115 + (v - h * .56) * sh), pmat("k3_cursor", "#101218", .5, 0), s0.parent, 0); c["page"] = i
    page_set(g, 0)


def page_set(g, i):
    for o in g.children_recursive:
        if "page" in o: o.hide_render = o.hide_viewport = o["page"] != i


def shut(g, k=1.0, open=108):
    """lid angle: 0 = open, 1 = closed"""
    lid = next(o for o in g.children_recursive if o.name.endswith("_lid")); lid.rotation_euler.x = rad((90 - open) + open * k)


@prop
def steam_trail(g, n, path=(), size=(), seed=5, d=.10, **k):
    """steam that climbs from the cup: soft blocks along a path (points from the cup's foot), growing into the giant puff at its end"""
    REG = K.REG; REG["puff"](g, n + "_m", w=.01, h=.01, count=0); m = FS._M["k3_puff"]; rs = random.Random(seed); P = [Vector(p) for p in path]; L = [(b - a).length for a, b in zip(P, P[1:])]; T = sum(L); s = 0.; i = 0
    while s < T:
        a, q = 0, s
        while a < len(L) - 1 and q > L[a]: q -= L[a]; a += 1
        t = min(1, q / L[a]); c = P[a].lerp(P[a + 1], t); z = size[a] + (size[a + 1] - size[a]) * t; many = 1 if z < .25 else 2 if z < .42 else 4
        for j in range(many): b = z * rs.uniform(.62, .95) * (1 if j == 0 else .72); o = c + Vector((rs.uniform(-.5, .5), rs.uniform(-.25, .1), rs.uniform(-.4, .4))) * z * (0 if j == 0 else 1.0); block(f"{n}_{i}", (b, b * .8, b * .92), tuple(o), m, g, b * .30, rot=(rs.uniform(-.1, .1), rs.uniform(-.12, .12), rs.uniform(-.2, .2))); i += 1
        s += z * .52


def soft_glow(name, col, strength):
    """a small warm light without a hard edge: solid in the middle, dissolving towards the rim"""
    m = glow(name, col, strength); N, L = m.node_tree.nodes, m.node_tree.links; e = next(q for q in N if q.type == "EMISSION"); o = next(q for q in N if q.type == "OUTPUT_MATERIAL"); mx = N.new("ShaderNodeMixShader"); tr = N.new("ShaderNodeBsdfTransparent"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .15, .95, .9, 0.; r.interpolation_type = "SMOOTHSTEP"; L.new(lw.outputs["Facing"], r.inputs[0]); L.new(r.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
