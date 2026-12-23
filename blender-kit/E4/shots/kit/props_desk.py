"""props_desk.py - study, counter and phone props for props_kit (imported by it), with writing that can appear stroke by stroke and a receipt that grows.
  ink_set(notebook, 0..1) / ink_key / ink_pos(notebook, v) -> world point of the pencil tip      receipt_set(printer, length) / receipt_key      cord(name, a, b)
Formulas are written as token lists: "text", ("^", "sup"), ("_", "sub"), ("/", num, den), ("S", lower, upper) = integral, ("lim", "x→0")"""
import hashlib, math, os, random
import bpy, bmesh
import numpy as np
from mathutils import Vector
import props_kit as K
from props_kit import prop, grip, body_grips, side_grips, sheet, slab, bar, boxes, lathe, pic, font, fit, rrect, pmat, block, empty, _finish, rad, black
import brick_engine as E, figure_sculpt as FS
from props_day import _file, _rgb


# ------------------------------------------------------------------ writing mathematics
class Pen:
    """lays out formulas on a PIL page; hand=True adds the small unevenness of real writing. T = [(x0, y0, x1, y1)] of every written line, in order"""
    def __init__(s, im, face, ink, hand=True, seed=1): from PIL import ImageDraw; s.im = im; s.d = ImageDraw.Draw(im); s.face = face; s.ink = ink; s.hand = hand; s.r = random.Random(seed); s.T = []
    def f(s, z): return font(s.face, z)
    def width(s, t, z):
        if isinstance(t, str): return s.d.textlength(t.replace("→", "").replace("′", ""), font=s.f(z)) + t.count("→") * z * .95 + t.count("′") * z * .27
        if isinstance(t, list): return sum(s.width(q, z) for q in t)
        k = t[0]
        return max(s.width(t[1], z * .55), s.width(t[2], z * .55)) + z * .08 if k == "B" else s.width(t[1], z * .62) + z * .05 if k in "^_" else max(s.width(t[1], z * .78), s.width(t[2], z * .78)) + z * .30 if k == "/" else z * .62 + max(s.width(t[1], z * .5), s.width(t[2], z * .5)) * .9 if k == "S" else max(s.width("lim", z), s.width(t[1], z * .55)) + z * .18
    def put(s, x, y, t, z):
        """y = baseline"""
        if isinstance(t, list):
            for q in t: x = s.put(x, y, q, z)
            return x
        w = max(2, int(z * .065))
        if isinstance(t, str):
            for c in t:
                j = (s.r.uniform(-1, 1) * z * .022) if s.hand else 0
                if c == "→": X = [x + z * .10, x + z * .82]; Y = y - z * .28; s.d.line([(X[0], Y), (X[1], Y)], fill=s.ink, width=w); s.d.line([(X[1] - z * .18, Y - z * .13), (X[1], Y), (X[1] - z * .18, Y + z * .13)], fill=s.ink, width=w); x += z * .95
                elif c == "′": s.d.line([(x + z * .19, y - z * .92), (x + z * .11, y - z * .62)], fill=s.ink, width=w); x += z * .27
                else: s.d.text((x, y + j), c, fill=s.ink, font=s.f(z), anchor="ls"); x += s.d.textlength(c, font=s.f(z)) + (z * .05 if c == "f" and s.hand else 0)
            return x
        k = t[0]
        if k == "^": return s.put(x + z * .03, y - z * .42, t[1], z * .62) + z * .02
        if k == "_": return s.put(x + z * .03, y + z * .16, t[1], z * .62) + z * .02
        if k == "/":
            W = s.width(t, z); a, b = s.width(t[1], z * .78), s.width(t[2], z * .78); m = y - z * .30; s.d.line([(x + z * .06, m + (z * .02 if s.hand else 0)), (x + W - z * .06, m - (z * .02 if s.hand else 0))], fill=s.ink, width=w); s.put(x + (W - a) / 2, m - z * .20, t[1], z * .78); s.put(x + (W - b) / 2, m + z * .72, t[2], z * .78); return x + W
        if k == "S":
            P = [(x + z * (.30 + .19 * (1 - 2 * u) + .16 * math.copysign(abs(math.sin(math.pi * 2 * u)) ** 1.0, .5 - u) * (1 if abs(u - .5) > .25 else .35)), y + z * .42 - (1 - u) * z * 1.55) for u in np.linspace(0, 1, 30)]
            P = [(x + z * .56, y - z * 1.00), (x + z * .50, y - z * 1.10), (x + z * .40, y - z * 1.08), (x + z * .335, y - z * .90), (x + z * .30, y - z * .30), (x + z * .265, y + z * .22), (x + z * .20, y + z * .38), (x + z * .10, y + z * .40), (x + z * .04, y + z * .30)]; s.d.line(P, fill=s.ink, width=w, joint="curve"); a = s.put(x + z * .60, y - z * .86, t[2], z * .5); b = s.put(x + z * .36, y + z * .46, t[1], z * .5); return x + s.width(t, z)
        if k == "B": s.put(x + z * .04, y - z * .55, t[2], z * .55); s.put(x + z * .04, y + z * .22, t[1], z * .55); return x + s.width(t, z)
        if k == "lim": W = s.width(t, z); s.put(x + (W - s.width("lim", z)) / 2 - z * .05, y, "lim", z); s.put(x + (W - s.width(t[1], z * .55)) / 2 - z * .05, y + z * .50, t[1], z * .55); return x + W
    def line(s, x, y, t, z, maxw=None):
        w = s.width(t, z)
        if maxw and w > maxw: z *= maxw / w
        e = s.put(x, y, t, z); s.T.append((x - z * .2, y - z * 1.25, e + z * .2, y + z * .85)); return e
    def curve(s, x, y, w, h, fn, xr, yr, dots=(), names=()):
        """axes and a graph; dots = [(x, y, label)]"""
        X = lambda v: x + (v - xr[0]) / (xr[1] - xr[0]) * w; Y = lambda v: y + h - (v - yr[0]) / (yr[1] - yr[0]) * h; k = max(3, int(h * .012)); s.d.line([(x, Y(0)), (x + w, Y(0))], fill=s.ink, width=k); s.d.line([(X(0), y), (X(0), y + h)], fill=s.ink, width=k); a = h * .035
        s.d.line([(x + w - a, Y(0) - a), (x + w, Y(0)), (x + w - a, Y(0) + a)], fill=s.ink, width=k); s.d.line([(X(0) - a, y + a), (X(0), y), (X(0) + a, y + a)], fill=s.ink, width=k); P = [(X(v), Y(fn(v))) for v in np.linspace(xr[0], xr[1], 200) if yr[0] <= fn(v) <= yr[1]]; s.d.line(P, fill=s.ink, width=k + 2, joint="curve")
        for u, v, t in dots: r = h * .022; s.d.ellipse([X(u) - r, Y(v) - r, X(u) + r, Y(v) + r], fill=(176, 48, 40)); s.d.text((X(u) + (-r * 1.6 if u < 0 else r * 1.4), Y(v) - (h * .02 if v > 0 else -h * .11)), t, fill=s.ink, font=s.f(h * .085), anchor="rs" if u < 0 else "ls")
        s.T.append((x, y, x + w, y + h))


HOMEWORK = (      # every line is checked by verify_math() below
    [("1)  f(x) = x", ("^", "2"), "e", ("^", "3x")), ("f′(x) = 2xe", ("^", "3x"), " + 3x", ("^", "2"), "e", ("^", "3x")), ("       = xe", ("^", "3x"), "(2 + 3x)"),
     ("2) ", ("S", "0", "2"), "(3x", ("^", "2"), " + 2x) dx"), ("    = [x", ("^", "3"), " + x", ("^", "2"), "]", ("B", "0", "2")), ("    = 8 + 4 = 12"),
     ("3) ", ("lim", "x→0"), ("/", ["sin 5x"], ["x"]), " = 5")],
    [("4)  y = ln(x", ("^", "2"), " + 1)"), ("y′ = ", ("/", ["2x"], ["x", ("^", "2"), " + 1"])), ("5) ", ("S", "", ""), "2x cos(x", ("^", "2"), ") dx"), ("    = sin(x", ("^", "2"), ") + C"),
     ("6)  f(x) = x", ("^", "3"), " – 3x"), ("f′(x) = 3x", ("^", "2"), " – 3 = 0"), ("x = –1 (max),  x = 1 (min)"), "GRAPH"])


def verify_math():
    """numeric proof that the homework is right"""
    dv = lambda f, x: (f(x + 1e-5) - f(x - 1e-5)) / 2e-5; X = (.3, .8, 1.4); e = math.exp; ok = [all(abs(dv(lambda t: t * t * e(3 * t), x) - x * e(3 * x) * (2 + 3 * x)) < 1e-3 for x in X), all(abs(x * e(3 * x) * (2 + 3 * x) - 2 * x * e(3 * x) - 3 * x * x * e(3 * x)) < 1e-6 for x in X)]
    n = 20000; ok += [abs(sum((3 * x * x + 2 * x) for x in ((i + .5) * 2 / n for i in range(n))) * 2 / n - 12) < 1e-5, abs(math.sin(5e-6) / 1e-6 - 5) < 1e-6, all(abs(dv(lambda t: math.log(t * t + 1), x) - 2 * x / (x * x + 1)) < 1e-5 for x in X), all(abs(dv(lambda t: math.sin(t * t), x) - 2 * x * math.cos(x * x)) < 1e-5 for x in X)]
    g = lambda x: x ** 3 - 3 * x; return ok + [abs(dv(g, -1)) < 1e-6 and abs(dv(g, 1)) < 1e-6 and g(-1) == 2 and g(1) == -2 and g(-.9) < 2 and g(-1.1) < 2 and g(.9) > -2 and g(1.1) > -2]


def _tok(q): return list(q) if isinstance(q, (tuple, list)) else [q]


def note_pages(lines=HOMEWORK, w=.95, h=1.22, page=13, face="segoepr.ttf", ink=(40, 44, 58), P=1300):
    """two ruled pages of handwriting -> per side (written picture, empty picture, picture of the writing order, [(v0, v1, line box in 0..1)])"""
    from PIL import Image, ImageDraw; key = (repr(lines), w, h, page, face, ink, P, 9); W, H = int(w * P), int(h * P); out = []; tot = sum(len(q) for q in lines); cnt = 0
    for s, L in enumerate(lines):
        fa, fb, fo = _file("nb_ink", key, s), _file("nb_blank", key, s), _file("nb_order", key, s); im = Image.new("RGB", (W, H), (248, 246, 236)); d = ImageDraw.Draw(im); m = W * .11; n = 13; top = H * .115; st = (H * .985 - top) / n
        for i in range(n): d.line([(0, top + i * st), (W, top + i * st)], fill=(176, 200, 222), width=3)
        d.line([(m, 0), (m, H)], fill=(222, 140, 136), width=4); d.text((W * .93, H * .06), str(page + s), fill=(120, 120, 130), font=font("georgia.ttf", H * .035), anchor="mm"); blank = im.copy(); pen = Pen(im, face, ink, True, 3 + s); y = 1.55 if any("lim" in str(q) for q in L[:1]) else 1
        G = 2 if "GRAPH" not in L else 1; tall = lambda q: any(isinstance(t, tuple) and t[0] in ("S", "/", "lim") for t in q); need = [2.0 if tall(q) else 1.45 for q in L if q != "GRAPH"]; room = n - 1 - (4.4 if "GRAPH" in L else 0); k = room / sum(need); y = top
        SN = []
        for q in L:
            before = im.copy(); n0 = len(pen.T)
            if q == "GRAPH": pen.curve(m + W * .16, y + st * .35, W * .60, H * .975 - y - st * .4, lambda v: v ** 3 - 3 * v, (-2.25, 2.25), (-3, 3), ((-1, 2, "(–1, 2)"), (1, -2, "(1, –2)"))); continue
            u = (2.0 if tall(q) else 1.45) * k * st; pen.line(m + W * .035, y + u * (.60 if tall(q) else .80), _tok(q), st * .98 * min(1.05, k * 1.05), W * .97 - m - W * .035); y += u; SN.append((n0, len(pen.T), np.abs(np.asarray(im).astype(int) - np.asarray(before)).max(2) > 2))
        O = np.full((H, W), 65535, np.uint16); T = []
        for i, (x0, y0, x1, y1) in enumerate(pen.T):
            v0, v1 = (cnt + i) / tot, (cnt + i + .92) / tot; a, b, c, e = [int(max(0, v)) for v in (x0, x1, y0, y1)]; b = min(b, W); O[c:e, a:b] = np.minimum(O[c:e, a:b], ((v0 + (v1 - v0) * np.linspace(0, 1, b - a)) * 65000)[None, :].astype(np.uint16)); T.append((v0, v1, (x0 / W, 1 - y0 / H, x1 / W, 1 - y1 / H)))
        for n0, n1, mk in SN:      # each line owns its own strokes, also where tall signs of two lines overlap
            X_ = np.full(W, 65535, np.uint16)
            for i in range(n0, n1): a, b = int(max(0, pen.T[i][0])), min(W, int(pen.T[i][2])); v0 = (cnt + i) / tot; X_[a:b] = np.minimum(X_[a:b], ((v0 + .92 / tot * np.linspace(0, 1, max(0, b - a))) * 65000).astype(np.uint16))
            ok = X_ < 65535; X_ = np.interp(np.arange(W), np.flatnonzero(ok), X_[ok]).astype(np.uint16) if ok.any() else X_
            O[mk] = np.broadcast_to(X_, (H, W))[mk]
        cnt += len(pen.T)
        if not os.path.exists(fo): os.makedirs(K.OUT, exist_ok=True); im.save(fa); blank.save(fb); Image.fromarray(O).save(fo)
        out.append((fa, fb, fo, T))
    return out


def _inkmat(name, fa, fb, fo):
    """paper on which the writing appears where order < value of the node `ink` (one plain keyable number)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .85; b.inputs["Specular IOR Level"].default_value = .25; T = []
    for p, cs, ip in ((fa, "sRGB", "Cubic"), (fb, "sRGB", "Cubic"), (fo, "Non-Color", "Closest")): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(p), check_existing=True); t.image.colorspace_settings.name = cs; t.interpolation = ip; t.extension = "EXTEND"; T.append(t)
    v = nt.nodes.new("ShaderNodeValue"); v.name = "ink"; c = nt.nodes.new("ShaderNodeMath"); c.operation = "LESS_THAN"; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; I = [i for i in x.inputs if i.type == "RGBA"]; nt.links.new(T[2].outputs["Color"], c.inputs[0]); nt.links.new(v.outputs[0], c.inputs[1]); nt.links.new(c.outputs[0], x.inputs[0]); nt.links.new(T[1].outputs["Color"], I[0]); nt.links.new(T[0].outputs["Color"], I[1]); nt.links.new([o for o in x.outputs if o.type == "RGBA"][0], b.inputs["Base Color"]); return m


def ink_set(g, v):
    """how much of the homework is written, 0..1"""
    for m in {s.material for o in g.children_recursive if o.type == "MESH" for s in o.material_slots if s.material and s.material.use_nodes and "ink" in s.material.node_tree.nodes}: m.node_tree.nodes["ink"].outputs[0].default_value = v * .9925
def ink_key(g, frame):
    for m in {s.material for o in g.children_recursive if o.type == "MESH" for s in o.material_slots if s.material and s.material.use_nodes and "ink" in s.material.node_tree.nodes}: m.node_tree.nodes["ink"].outputs[0].keyframe_insert("default_value", frame=frame)


def ink_pos(g, v):
    """world point where the writing stands at v: put the pencil tip here"""
    T = [tuple(q) for q in g["track"]]; q = next((t for t in T if v <= t[1]), T[-1]); u = max(0, min(1, (v - q[0]) / (q[1] - q[0]))); s, x0, y0, x1, y1 = q[2:]; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * .68; bpy.context.view_layer.update(); return g.matrix_world @ Vector(_leaf_at(g, s, x, y))


def _prof(u, th, hump): return th * (.55 + .45 * min(1, (1 - u) * 6)) * 1.0 + hump * math.sin(math.pi * min(1, u * 1.15 + .0)) * (1 - u) ** .5 if u < 1 else th * .55
def _leaf_at(g, s, x, y): w, h, th, hu, gp = g["leaf"]; u = x if s > 0 else 1 - x; return (s * (gp + u * w), (y - .5) * h, _prof(u, th, hu))


def _leaves(g, n, mats, w, h, th, hump, gp, edge):
    """two lying page blocks with a soft swell towards the spine; text upright for a reader on the -Y side"""
    g["leaf"] = (w, h, th, hump, gp); N = 24
    for s, mt in zip((-1, 1), mats):
        V, U = [], []; m = N + 1
        for j in (0, 1):
            for i in range(m): x = i / N; V.append(_leaf_at(g, s, x, j)); U.append((x, j))
        V += [(x, y, .012) for x, y, z in V]; F = [(i, i + 1, i + 1 + m, i + m) for i in range(N)]; b = 2 * m; F += [(i + b, i + 1 + b, i + 1, i) for i in range(N)] + [(i + m, i + 1 + m, i + 1 + m + b, i + m + b) for i in range(N)] + [(0, m, m + b, b), (N + m, N, N + b, N + m + b)] + [(i + m + b, i + 1 + m + b, i + 1 + b, i + b) for i in range(N)]
        me = bpy.data.meshes.new(f"{n}_lf{s}"); me.from_pydata(V, [], F); q = me.uv_layers.new(name="UVMap").data
        for l in me.loops: q[l.index].uv = U[l.vertex_index % b]
        _finish(f"{n}_lf{s}", me, mt, g); me.materials.append(edge)
        for i, p in enumerate(me.polygons): p.material_index = 0 if i < N else 1; p.use_smooth = i < N


def _flat_grips(g, w, h, z): [grip(g, (s * w, y, z), (0, 1, 0), (-s, 0, 0)) for s in (-1, 1) for y in (0, -.2 * h)]; [grip(g, (x, -h / 2, z), (1, 0, 0), (0, 1, 0)) for x in (-w / 2, w / 2)]


@prop
def notebook(g, n, lines=HOMEWORK, ink=1.0, page=13, w=.95, h=1.22, cover="#24407A", **k):
    """open ring-bound notebook LYING on z = 0, reader on the -Y side (turn it 180 degrees in front of a figure that faces -Y). ink = how much is written, see ink_set()"""
    pg = note_pages(lines, w, h, page); T = []; M = []
    for i, (a, b, c, t) in enumerate(pg): M.append(_inkmat(f"{n}_page{i}", a, b, c)); T += [[v0, v1, (-1, 1)[i], *bx] for v0, v1, bx in t]
    g["track"] = T; cv = pmat("kit_nbcover" + cover, cover, .5, .1); gp = .055; [slab(f"{n}_cv{s}", w + .05, h + .06, .012, cv, g, .05, .004, (s * (gp + w / 2 + .012), 0, 0), flat=True) for s in (-1, 1)]; _leaves(g, n, M, w, h, .055, .0, gp, pmat("kit_pages", "#E9E0C8", .9, 0, bump=.1)); wr = pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8)
    for i in range(15): bpy.ops.mesh.primitive_torus_add(major_radius=.078, minor_radius=.011, major_segments=28, minor_segments=8, location=(0, 0, 0)); o = bpy.context.object; o.name = f"{n}_ring{i}"; o.parent = g; o.location = (0, (i - 7) * h / 15.6, .045); o.rotation_euler = (rad(90), 0, 0); o.data.materials.append(wr); [setattr(p, "use_smooth", True) for p in o.data.polygons]
    _flat_grips(g, gp + w, h, .03); ink_set(g, ink)


def _textpage(side, w, h, title, page):
    from PIL import Image, ImageDraw; fn = _file("tb", side, w, h, title, page, 6)
    if os.path.exists(fn): return fn
    P = 1300; W, H = int(w * P), int(h * P); im = Image.new("RGB", (W, H), (247, 243, 230)); p = Pen(im, "cambria.ttc", (38, 36, 40), False); d = p.d; m = W * .09; z = W * .052; blue = (32, 74, 140)
    d.text((W - m if side else m, H * .955), str(page + side), fill=(90, 90, 96), font=font("cambria.ttc", z * .9), anchor="rs" if side else "ls")
    if side == 0:
        d.rectangle([0, 0, W, H * .115], fill=blue); d.text((m, H * .078), title, fill=(255, 255, 255), font=font("cambriab.ttf", z * 1.35), anchor="ls"); y = H * .185
        for t, q in (("The Product Rule", ["(uv)′ = u′v + uv′"]), ("The Chain Rule", ["[f(g(x))]′ = f′(g(x)) · g′(x)"]), ("Fundamental Theorem", [("S", "a", "b"), "f(x) dx = F(b) – F(a)"])):
            d.text((m, y), t, fill=blue, font=font("cambriab.ttf", z * 1.12), anchor="ls"); d.rounded_rectangle([m, y + z * .5, W - m, y + z * 3.5], z * .3, fill=(228, 236, 246), outline=(150, 176, 214), width=3); a = p.width(q, z * 1.15); p.put((W - a) / 2, y + z * 2.35, q, z * 1.15); y += z * 4.35
            for i in range(3): d.rectangle([m, y, m + (W - 2 * m) * (1, .96, .62)[i], y + z * .20], fill=(176, 172, 164)); y += z * .62
            y += z * 1.1
    else:
        d.text((m, H * .075), "Practice Problems", fill=blue, font=font("cambriab.ttf", z * 1.35), anchor="ls"); y = H * .16; Q = [["1.  Find f′(x):  f(x) = x", ("^", "2"), "e", ("^", "3x")], ["2.  Evaluate  ", ("S", "0", "2"), "(3x", ("^", "2"), " + 2x) dx"], ["3.  Find  ", ("lim", "x→0"), ("/", ["sin 5x"], ["x"])], ["4.  Find y′:  y = ln(x", ("^", "2"), " + 1)"], ["5.  Find  ", ("S", "", ""), "2x cos(x", ("^", "2"), ") dx"], ["6.  Find the extrema of  f(x) = x", ("^", "3"), " – 3x"]]
        for q in Q: p.line(m, y, q, z * 1.02, W - 2 * m); y += H * .083
        p.curve(W * .22, H * .645, W * .56, H * .25, lambda v: v ** 3 - 3 * v, (-2.25, 2.25), (-3, 3))
    os.makedirs(K.OUT, exist_ok=True); im.save(fn); return fn


@prop
def textbook(g, n, title="CALCULUS", opened=True, col="#1F4F7A", w=1.0, h=1.30, th=.14, page=12, **k):
    """thick school book. opened = lying open on z = 0, reader on the -Y side; otherwise closed and lying, cover up"""
    cv = pmat("kit_cover" + col, col, .55, .08, bump=.06); ed = pmat("kit_pages", "#E9E0C8", .9, 0, bump=.1)
    if opened: [slab(f"{n}_cv{s}", w + .06, h + .08, .025, cv, g, .03, .008, (s * (w / 2 + .03), 0, 0), flat=True) for s in (-1, 1)]; o = _leaves(g, n, [pic(_textpage(i, w, h, title.title() + ": Key Rules", page), 0, .7) for i in (0, 1)], w, h, th, .035, .004, ed); _flat_grips(g, w + .03, h, .04); return
    slab(f"{n}_c0", w + .05, h + .08, .025, cv, g, .03, .008, (0, 0, 0), flat=True); block(f"{n}_pg", (w, h, th), (0, 0, .025 + th / 2), ed, g, .004); slab(f"{n}_c1", w + .05, h + .08, .025, cv, g, .03, .008, (0, 0, th + .026), flat=True); q = empty(f"{n}_t", (0, -h / 2 + .04, th + .0525), g); q.rotation_euler = (rad(-90), 0, 0); sheet(f"{n}_ti", w - .06, h - .08, pic(K.draw("cover", w - .06, h - .08, title=title, bg=_rgb(col), fg=(245, 236, 210)), 0, .5), q, .002, n=2); _flat_grips(g, w / 2, h, .09)


# ------------------------------------------------------------------ hand-written papers
# capitals as pen strokes, x and y in 0..1 (y down), first number = width
def _o(cx, cy, rx, ry, a0=-80, a1=285, n=14): return [(cx + rx * math.cos(rad(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
_B1, _B2 = [(.08, .02), (.55, .02), (.80, .12), (.80, .34), (.55, .47), (.10, .48)], [(.10, .48), (.62, .50), (.92, .62), (.90, .86), (.60, .99), (.06, .98)]
STROKES = {"A": (.80, [[(.02, 1), (.48, 0)], [(.48, 0), (.98, 1)], [(.18, .64), (.82, .62)]]), "B": (.66, [[(.08, 0), (.10, 1)], _B1, _B2]), "C": (.72, [[(.95, .20), (.72, .03), (.42, .02), (.12, .24), (.04, .55), (.18, .86), (.50, 1), (.82, .94), (.98, .80)]]), "D": (.74, [[(.08, 0), (.10, 1)], [(.04, .03), (.50, .04), (.86, .24), (.96, .52), (.82, .82), (.46, .98), (.06, .98)]]),
    "E": (.60, [[(.10, 0), (.08, 1)], [(.08, .02), (.95, .0)], [(.10, .48), (.78, .46)], [(.08, .99), (1, .96)]]), "F": (.58, [[(.10, 0), (.10, 1)], [(.08, .02), (.98, .0)], [(.10, .48), (.80, .46)]]), "G": (.78, [[(.92, .18), (.66, .02), (.36, .04), (.08, .28), (.05, .62), (.26, .92), (.60, 1), (.90, .84), (.92, .58), (.58, .57)]]), "H": (.74, [[(.06, 0), (.08, 1)], [(.92, .0), (.94, 1)], [(.07, .51), (.93, .47)]]), "I": (.18, [[(.5, 0), (.5, 1)]]),
    "J": (.55, [[(.80, 0), (.82, .74), (.60, .98), (.26, .96), (.05, .76)]]), "K": (.70, [[(.08, 0), (.10, 1)], [(.90, .02), (.12, .56)], [(.34, .42), (.98, 1)]]), "L": (.58, [[(.10, 0), (.08, .98), (1, .96)]]), "M": (.92, [[(.04, 1), (.12, 0), (.50, .66), (.88, 0), (.97, 1)]]), "N": (.76, [[(.07, 1), (.08, 0), (.90, 1), (.93, 0)]]), "O": (.80, [_o(.5, .5, .47, .49)]), "P": (.64, [[(.10, 0), (.10, 1)], [(.06, .02), (.62, .02), (.94, .16), (.92, .40), (.60, .54), (.12, .54)]]),
    "Q": (.82, [_o(.5, .5, .47, .49), [(.60, .70), (1, 1.06)]]), "R": (.70, [[(.09, 0), (.10, 1)], [(.05, .02), (.60, .02), (.90, .15), (.88, .37), (.58, .51), (.12, .52)], [(.46, .52), (.98, 1)]]), "S": (.62, [[(.92, .14), (.62, .0), (.22, .06), (.10, .26), (.34, .44), (.72, .54), (.94, .74), (.76, .96), (.36, 1), (.04, .86)]]), "T": (.72, [[(.0, .03), (1, .0)], [(.50, .02), (.52, 1)]]), "U": (.72, [[(.07, 0), (.08, .66), (.26, .95), (.56, .99), (.86, .82), (.92, .0)]]),
    "V": (.76, [[(.02, 0), (.50, 1), (.98, 0)]]), "W": (1.04, [[(.02, 0), (.26, 1), (.50, .30), (.74, 1), (.98, 0)]]), "X": (.72, [[(.04, 0), (.96, 1)], [(.94, 0), (.04, 1)]]), "Y": (.72, [[(.04, 0), (.50, .52)], [(.96, 0), (.50, .52), (.48, 1)]]), "Z": (.70, [[(.05, .02), (.95, .0), (.05, .98), (.98, .97)]]), "(": (.30, [[(.90, -.08), (.40, .20), (.22, .52), (.42, .86), (.92, 1.12)]]), ")": (.30, [[(.10, -.08), (.62, .20), (.80, .52), (.60, .86), (.08, 1.12)]]),
    "0": (.66, [_o(.5, .5, .46, .49)]), "1": (.30, [[(.1, .2), (.55, 0), (.55, 1)]]), "2": (.62, [[(.06, .22), (.34, .0), (.80, .06), (.90, .30), (.50, .66), (.04, .98), (.98, .96)]]), "3": (.60, [[(.08, .08), (.50, .0), (.88, .16), (.80, .40), (.42, .48), (.86, .58), (.94, .82), (.56, 1), (.06, .90)]]), "4": (.66, [[(.62, 0), (.04, .66), (.98, .64)], [(.68, .30), (.68, 1)]]), "5": (.62, [[(.90, .02), (.20, .03), (.12, .44), (.56, .40), (.92, .62), (.76, .94), (.36, 1), (.05, .88)]]), "6": (.62, [[(.80, .02), (.30, .30), (.08, .68), (.30, .98), (.72, .96), (.90, .70), (.62, .50), (.14, .62)]]),
    "7": (.60, [[(.05, .03), (.96, .0), (.36, 1)]]), "8": (.62, [_o(.5, .25, .36, .24, 90, 455), _o(.5, .74, .44, .25, -90, 275)]), "9": (.60, [_o(.46, .28, .38, .26, 0, 360), [(.86, .24), (.74, 1)]]), "!": (.16, [[(.5, 0), (.48, .66)], [(.48, .95), (.52, .98)]]), "?": (.56, [[(.06, .20), (.34, .0), (.82, .06), (.86, .30), (.50, .48), (.46, .68)], [(.46, .95), (.50, .98)]]), ".": (.14, [[(.45, .95), (.52, .98)]]), ",": (.14, [[(.55, .92), (.30, 1.16)]]), "-": (.44, [[(.05, .54), (.95, .52)]]), "'": (.14, [[(.6, 0), (.4, .24)]]), ":": (.14, [[(.45, .32), (.52, .35)], [(.45, .88), (.52, .91)]]), "/": (.44, [[(.95, 0), (.05, 1)]]), "&": (.80, [[(.96, 1), (.24, .28), (.34, .02), (.62, .06), (.60, .30), (.10, .66), (.20, .96), (.56, .96), (.92, .56)]])}


def marker_text(lines, w, h, paper=(250, 243, 222), ink=(30, 28, 36), seed=5, shaky=1.0, thick=.15):
    """capitals drawn stroke by stroke with a felt marker: no two letters alike, slightly trembling, lines that drift and get crowded on the right"""
    from PIL import Image, ImageDraw; fn = _file("marker", lines, w, h, paper, ink, seed, shaky, thick, 12)
    if os.path.exists(fn): return fn
    P = int(1700 / max(w, h)); W, H = int(w * P), int(h * P); im = Image.new("RGB", (W, H), paper); ov = Image.new("L", (W * 2, H * 2), 0); d = ImageDraw.Draw(ov); r = random.Random(seed); lh = H * .88 / len(lines); G = _grey(); gap = .26
    for i, t in enumerate(str(q).upper() for q in lines):
        wd = [STROKES.get(c, (.42, []))[0] for c in t]; U = sum(wd) + gap * (len(t) - 1); z = min(lh * .70, W * .86 / U / .92); x = (W - U * z * .92) / 2 - W * .01; y0 = H * .06 + lh * i + (lh - z) / 2; k = thick * min(z, lh * .62)
        for j, c in enumerate(t):
            q = 1.05 - .13 * j / max(1, len(t) - 1) + r.uniform(-.035, .035) * shaky; sl = r.uniform(-.07, .05) * shaky; dy = r.uniform(-.035, .035) * z * shaky - j * z * .012; cw = wd[j] * z * .92 * q * r.uniform(.95, 1.05)
            for S in STROKES.get(c, (0, []))[1]:
                C = np.array([(u + r.uniform(-.022, .022) * shaky, v + r.uniform(-.022, .022) * shaky) for u, v in S]); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); m = max(8, int(L * 60)); Q = G.cr(C, m) if len(C) > 2 and c not in "LMNVWYZ147" else np.stack([np.interp(np.linspace(0, len(C) - 1, m), range(len(C)), C[:, a]) for a in (0, 1)], 1); ph = r.uniform(0, 6); fq = r.uniform(9, 13); a = np.linspace(0, L, m)
                tr = .0075 * shaky * np.sin(a * fq * 1.7 + ph) + .005 * shaky * np.sin(a * fq * 3.1 + ph * 2)
                for (u, v), e, f in zip(Q, tr, np.linspace(0, 1, m)): X = x + (u + sl * (1 - v) * z / max(cw, 1)) * cw + e * z; Y = y0 + dy + (v * q + e * .8) * z; b = k * (1.05 - .16 * f + .05 * math.sin(f * 7 + ph)) / 2; d.ellipse([2 * (X - b), 2 * (Y - b), 2 * (X + b), 2 * (Y + b)], fill=255)
            x += cw + gap * z * .92 * (1.05 - .30 * j / max(1, len(t)))
    ov = ov.resize((W, H), Image.LANCZOS); im.paste(Image.new("RGB", (W, H), ink), (0, 0), ov); os.makedirs(K.OUT, exist_ok=True); im.save(fn); return fn


@prop
def note(g, n, text="OR\nHARVARD\n(BACKUP)", w=1.10, h=.86, col=(250, 243, 222), fix="tape", corner=.05, **k):
    """hand-lettered marker sign for a wall, front -Y. fix = "tape" (two strips) | "pin" | None. Both are part of it, so it can be carried and then pressed on"""
    sheet(f"{n}_s", w, h, pic(marker_text(str(text).split("\n"), w, h, tuple(col)), 0, .85), g, .008, .0, 0, -corner * .4); side_grips(g, w, h, .05); y = .0
    if fix == "tape":
        t = pmat("kit_masking", "#D9C08C", .6, 0); t.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .8
        for s in (-1, 1): block(f"{n}_t{s}", (.24, .006, .10), (s * (w / 2 - .05), -corner * .4 - .006, h - .04), t, g, .001, rot=(0, rad(s * 42), 0))
    if fix == "pin": e = empty(f"{n}_pin", (0, -corner * .4, h - .07), g); m = pmat("kit_pin", "#C02A22", .3, .3); o = lathe(f"{n}_pn", [(0, 0), (.055, 0), (.055, .018), (.026, .03), (.022, .075), (.045, .09), (.045, .105), (0, .11)], m, e, n=24); o.rotation_euler = (rad(90), 0, 0)
    for z in (.80, .55): e = grip(g, (0, -.02, h * z), (0, 0, 1), (0, 1, 0), "palm"); e["use"] = "press"


@prop
def spelling_test(g, n, name="Mei", words=("because", "friend", "believe", "beautiful", "surprise", "delicious", "tomorrow", "dumpling"), grade="100%", col=(250, 214, 84), w=.84, h=1.10, foot=0.0, **k):
    """school test on coloured paper with a child's writing, ticks, a red grade and a star; foot = extra blank paper below the last word, room for the holding hand"""
    from PIL import Image, ImageDraw; fn = _file("spell", name, words, grade, col, w, h, 5, *([foot] if foot else [])); h0 = h; h += foot
    if not os.path.exists(fn):
        P = 1300; W, H = int(w * P), int(h0 * P); im = Image.new("RGB", (W, int(h * P)), col); d = ImageDraw.Draw(im); m = W * .07; red = (196, 30, 30); d.text((m, H * .085), "Spelling Test", fill=(40, 40, 60), font=font("georgiab.ttf", W * .072), anchor="ls"); d.text((m, H * .150), "Name:", fill=(40, 40, 60), font=font("georgia.ttf", W * .052), anchor="ls"); d.text((m + W * .18, H * .150), name, fill=(40, 70, 170), font=font("segoeprb.ttf", W * .085), anchor="ls"); r = random.Random(4); st = H * .79 / len(words)
        for i, t in enumerate(words): y = H * .245 + i * st; d.line([(m, y + st * .12), (W * .70, y + st * .12)], fill=(170, 146, 70), width=3); d.text((m, y), f"{i + 1}.", fill=(40, 40, 60), font=font("georgia.ttf", st * .52), anchor="ls"); d.text((m + W * .10, y + r.uniform(-4, 4)), t, fill=(40, 70, 170), font=font("segoeprb.ttf", st * r.uniform(.60, .68)), anchor="ls"); d.line([(W * .73, y - st * .22), (W * .755, y), (W * .815, y - st * .55)], fill=red, width=11, joint="curve")
        f = font("segoeprb.ttf", W * .105); b = Image.new("L", (int(W * .42), int(W * .215)), 0); q = ImageDraw.Draw(b); q.text((b.width / 2, b.height / 2), grade, fill=255, font=f, anchor="mm"); q.ellipse([10, 14, b.width - 10, b.height - 14], outline=255, width=10); b = b.rotate(10, Image.BICUBIC, expand=True); im.paste(Image.new("RGB", b.size, red), (W - b.width + int(W * .02), int(H * .012)), b); cx, cy, R = W * .885, H * .90, W * .085; d.polygon([(cx + R * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), cy - R * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(10)], fill=(226, 120, 24), outline=red); os.makedirs(K.OUT, exist_ok=True); im.save(fn)
    sheet(f"{n}_s", w, h, pic(fn, 0, .8), g, .008, .03, 0, .04, back=pmat("kit_paper_yel", "#E8C95A", .85, 0)); side_grips(g, w, h)


# ------------------------------------------------------------------ counter
@prop
def takeout_bag(g, n, order="14", items=("2 GENERAL TSO'S", "EXTRA CRISPY", "6 CRAB RANGOON", "NO BROCCOLI", "EXTRA DUCK SAUCE"), stamp="THANK YOU", col="#A97842", w=1.0, h=1.15, d=.62, **k):
    """heavy brown takeout bag: bulging sides, top rolled over, order slip stapled on"""
    m = pmat("kit_bag" + col, col, .85, 0, bump=.12, bscale=3); N = 11; Z = [0, .02, .12, .30, .50, .70, .84, .93, 1.0]; V, F = [], []; B = 4 * N; rs = random.Random(5); W_ = [(rs.uniform(3, 9), rs.uniform(3, 9), rs.uniform(0, 6)) for _ in range(5)]
    for z in Z:
        a = .97 if z < .01 else 1; dy = d * (1 if z < .72 else 1 - (z - .72) / .28 * .80)
        for x, y in _perim_sq(N): bul = .05 * math.sin(math.pi * min(1, z / .85)) if z < .85 else 0; ex, ey = (1 - abs(2 * x) ** 4), (1 - abs(2 * y) ** 4); cr = .010 * sum(math.sin(p * x * 3 + q * z * 3 + y * 5 + r) for p, q, r in W_) * (z > .05); V.append((x * w * a * (1 + (bul * ey if abs(x) > .499 else 0) * 1.4) + cr * (abs(x) > .499), y * dy * a * (1 + (bul * ex if abs(y) > .499 else 0) * 2.6) + cr * (abs(y) > .499), z * h))
    F = [tuple(range(B))[::-1]] + [(j * B + i, j * B + (i + 1) % B, (j + 1) * B + (i + 1) % B, (j + 1) * B + i) for j in range(len(Z) - 1) for i in range(B)] + [tuple((len(Z) - 1) * B + i for i in range(B))]; me = bpy.data.meshes.new(f"{n}_b"); me.from_pydata(V, [], F); me.update(); _finish(f"{n}_b", me, m, g, bevel=.012, seg=2, angle=50)
    slab(f"{n}_roll", w * 1.01, .15, .175, m, g, .05, .03, (0, -.0875, h - .06)); st = pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8)
    if stamp: front = -d / 2 * 1.14 - .014; fn = _stamp(stamp); mt = FS.imgmat("kit_" + os.path.basename(fn), os.path.abspath(fn), .85, True, 0); o = sheet(f"{n}_st", .66, .22, mt, g, .002, n=2, y=front, z0=.16, back=mt); o.visible_shadow = False
    sl = empty(f"{n}_slip", (.10, -.095, h * .50), g); sl.rotation_euler = (rad(-15), rad(3), 0); sheet(f"{n}_sl", .44, .62, pic(_ticket(("ORDER " + str(order),) + tuple(items), .44, .62), 0, .8), sl, .006, .0, 0, .0, n=8, y=-.17); block(f"{n}_stp", (.09, .012, .016), (.10, -.095, h + .02), st, g, .003)
    for s in (-1, 1): grip(g, (s * w * .515, 0, h * .24), (0, 1, 0), (-s, 0, 0), "palm"); grip(g, (s * w * .515, 0, h * .24), (0, 0, 1), (-s, 0, 0), "palm"); grip(g, (s * w * .27, 0, 0), (1, 0, 0), (0, 0, 1), "palm"); grip(g, (s * w * .22, 0, h + .10), (1, 0, 0), (0, 0, -1), "wrap", .10)


def _stamp(t):
    from PIL import Image, ImageDraw; fn = _file("stamp", t, 2)
    if not os.path.exists(fn): im = Image.new("RGBA", (990, 330), (146, 34, 28, 0)); d = ImageDraw.Draw(im); f, L = fit(d, t, "georgiab.ttf", 860, 210, 1.1); d.text((495, 165), L[0], fill=(146, 34, 28, 235), font=f, anchor="mm"); d.rounded_rectangle([18, 18, 972, 312], 50, outline=(146, 34, 28, 235), width=14); os.makedirs(K.OUT, exist_ok=True); im.save(fn)
    return fn


def _perim_sq(N): q = [(-.5 + i / N) for i in range(N)]; return [(t, -.5) for t in q] + [(.5, t) for t in q] + [(-t, .5) for t in q] + [(-.5, -t) for t in q]


def _ticket(lines, w, h):
    from PIL import Image, ImageDraw; fn = _file("ticket", lines, w, h, 3)
    if not os.path.exists(fn):
        P = 1300; W, H = int(w * P), int(h * P); im = Image.new("RGB", (W, H), (250, 249, 244)); d = ImageDraw.Draw(im); y = H * .06
        for i, t in enumerate(lines): z = min(W * (.17 if i == 0 else .115), H * .13); f = font("consolab.ttf", z); z *= min(1, W * .88 / d.textlength(t, font=f)); f = font("consolab.ttf", z); d.text((W * .06, y), t, fill=(30, 30, 34), font=f); y += H * (.17 if i == 0 else .145)
        os.makedirs(K.OUT, exist_ok=True); im.save(fn)
    return fn


def _strip(items, w, L, cols=4, first=8, per=10):
    """printed receipt cut into `cols` columns side by side, each L long and full of orders (no gap where they join); the newest order (highest number) is at the top, where the paper comes out"""
    from PIL import Image, ImageDraw; fn = _file("receipt", items, w, L, cols, first, per, 8)
    if not os.path.exists(fn):
        P = 560; W, H = int(w * P), int(L * P); im = Image.new("RGB", (W * cols, H), (250, 249, 243)); d = ImageDraw.Draw(im); i = 0; h = H / per; z = W * .125; z *= min(1, min(W * .88 / d.textlength(t, font=font("consolab.ttf", z)) for t in items)); f = font("consolab.ttf", z)
        for no in range(cols * per):
            x = (no // per) * W; y = (no % per) * h + h * .04; d.text((x + W * .06, y), f"ORDER {first + cols * per - 1 - no}", fill=(24, 24, 28), font=font("consolab.ttf", W * .17)); y += h * .185; d.line([(x + W * .06, y), (x + W * .94, y)], fill=(40, 40, 44), width=3); y += h * .055
            for q in range(3): d.text((x + W * .06, y), items[i % len(items)], fill=(30, 30, 34), font=f); y += h * .165; i += 1
            for q in range(9): d.line([(x + W * (.06 + .10 * q), y + h * .07), (x + W * (.115 + .10 * q), y + h * .07)], fill=(90, 90, 94), width=2)
        os.makedirs(K.OUT, exist_ok=True); im.save(fn)
    return fn


def _ribmat(fn):
    """thermal paper: printed on the outside only, the back is blank"""
    m = pic(fn, 0, .75)
    if "back" in m.node_tree.nodes: return m
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; src = b.inputs["Base Color"].links[0].from_socket; g = nt.nodes.new("ShaderNodeNewGeometry"); x = nt.nodes.new("ShaderNodeMix"); x.name = "back"; x.data_type = "RGBA"; I = [q for q in x.inputs if q.type == "RGBA"]; I[1].default_value = (.93, .92, .87, 1); nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(src, I[0]); nt.links.new([q for q in x.outputs if q.type == "RGBA"][0], b.inputs["Base Color"]); return m


@prop
def receipt_printer(g, n, length=3.0, drop=2.0, edge=.55, maxlen=24.0, items=("2 GENERAL TSO", "6 CRAB RANGOON", "NO BROCCOLI", "XTRA DUCK SAUCE", "1 HOT TEA", "3 EGG ROLLS", "2 LO MEIN"), step=.16, w=.40, seed=3, col="#2A2C31", first=8, **k):
    """order printer, paper comes out of the top, falls over the front edge (-Y) and piles up on the floor. drop = height of the counter it stands on,
    edge = distance from the printer's middle to the counter's front edge (plus a little), maxlen = longest ribbon. Animate with receipt_set() / receipt_key(). first = number of the order at the very top of a full ribbon; the numbers rise downwards"""
    m = pmat("kit_printer" + col, col, .45, .12, bump=.05, bscale=60); block(f"{n}_b", (.72, .80, .40), (0, .10, .20), m, g, .07, 5); block(f"{n}_l", (.66, .50, .10), (0, .20, .43), pmat("kit_printer2", "#3C3F46", .4, .15), g, .04, 4); block(f"{n}_sl", (w + .07, .05, .03), (0, -.10, .405), black(), g, .008); block(f"{n}_ct", (w + .06, .03, .05), (0, -.055, .43), pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, .006)
    gl = pmat("kit_led", "#58E07A", .3, 0); b = gl.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (.1, .9, .25, 1); b.inputs["Emission Strength"].default_value = 1.6; E.cyl(f"{n}_led", .018, .02, (.27, -.305, .30), gl, g, rot=(rad(90), 0, 0), seg=16); [block(f"{n}_bt{i}", (.09, .02, .045), (.27, -.305, .22 - .07 * i), pmat("kit_printer2", "#3C3F46", .4, .15), g, .01) for i in range(2)]
    S = np.array([(0, -.10, .41), (0, -.11, .56), (0, -.17, .72), (0, -.30, .79), (0, -.44, .74), (0, -(edge + .10), .45), (0, -(edge + .15), .0), (0, -(edge + .14), -drop * .5), (0, -(edge + .20), -drop + .05)], float); G = _grey(); C = np.array(G.cr(S, 240)); C = np.asarray(C)[:, :3]; al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); Dn = al[-1]
    rs = random.Random(seed); fold = .50; nf = int(maxlen / fold) + 3; N = []; th = []; cx, cy = 0., -(edge + .34)
    for i in range(nf + 1): r = min(.85, .10 + .030 * i); a = i * 2.39; t = .9 * math.sin(i * .9) + rs.uniform(-.35, .35); q = (r * math.cos(a) * .9, r * math.sin(a) * .55); s = 1 if i % 2 else -1; lay = i / (1.6 + i * .075); N.append((cx + q[0] + s * fold * .46 * math.sin(t), cy + q[1] + s * fold * .46 * math.cos(t), -drop + .012 + .036 * lay)); th.append(t)
    def pile(c):
        i = min(nf - 1, int(c / fold)); u = c / fold - i; a, b = np.array(N[i]), np.array(N[i + 1]); p = a + (b - a) * (u - .06 * math.sin(2 * math.pi * u)); bump = .05 + .07 * ((i * 37) % 10) / 10; p[2] += bump * math.sin(math.pi * u) ** .8; t = th[i] + (th[i + 1] - th[i]) * u; return p, np.array((math.cos(t), -math.sin(t), .12 * math.sin(i * 2.1 + u)))
    cs = np.arange(0, maxlen + step / 2, step / 2); nc = len(cs); half = w / 2
    def shape(s):
        V = np.empty((nc, 2, 3))
        for j, c in enumerate(cs):
            a = s - c
            if a <= 0: p, wd = np.array((0, -.10, .40 + a * 1e-4)), np.array((1., 0, 0))
            else:
                top = pile(max(0, c))[0]; f = np.array([np.interp(min(a, Dn), al, C[:, k_]) for k_ in range(3)]); wd = np.array((1., 0, 0)); f[0] += .05 * math.sin(a * 2.2) * min(1, a / Dn); u = max(0, min(1, (a - (Dn - .75)) / .75)); u = u * u * (3 - 2 * u); q, w2 = pile(c); p = f * (1 - u) + q * u; wd = wd * (1 - u) + w2 * (1 if w2[0] >= 0 else -1) * u; wd /= np.linalg.norm(wd)
                if u > 0 and u < 1: p[2] = max(p[2], q[2])
            V[j, 0], V[j, 1] = p - wd * half, p + wd * half
        return V.reshape(-1, 3)
    B = shape(0); F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(nc - 1)]; me = bpy.data.meshes.new(f"{n}_ribbon"); me.from_pydata(B.tolist(), [], F); uv = me.uv_layers.new(name="UVMap").data; NC = 4; TL = maxlen / NC
    for p in me.polygons:
        c0 = min(NC - 1, int((maxlen - (cs[p.index] + cs[p.index + 1]) / 2) / TL))
        for l in p.loop_indices: j, s = divmod(me.loops[l].vertex_index, 2); uv[l].uv = ((c0 + s) / NC, 1 - ((maxlen - cs[j]) - c0 * TL) / TL)
    mt = _ribmat(_strip(tuple(items), w, TL, NC, first, max(1, round(TL / .60)))); o = _finish(f"{n}_ribbon", me, mt, g); [setattr(p, "use_smooth", True) for p in me.polygons]; o.shape_key_add(name="0"); ks = me.shape_keys; ks.use_relative = False; ns = int(maxlen / step)
    for i in range(1, ns + 1): q = o.shape_key_add(name=str(i)); q.data.foreach_set("co", shape(i * step).ravel().astype(np.float32)); q.interpolation = "KEY_LINEAR"
    ks.key_blocks[0].interpolation = "KEY_LINEAR"; g["step"] = step; g["maxlen"] = maxlen; g["f0"] = ks.key_blocks[0].frame; g["f1"] = ks.key_blocks[-1].frame; g["ns"] = ns; receipt_set(g, length); grip(g, (0, -.13, .62), (1, 0, 0), (0, 0, -1)); grip(g, (0, 0, .48), (1, 0, 0), (0, 0, -1), "palm")


@prop
def receipt_curl(g, n, length=1.0, w=.40, r=.13, turns=1.6, wave=.05, items=("2 GENERAL TSO", "6 CRAB RANGOON", "NO BROCCOLI", "XTRA DUCK SAUCE", "1 HOT TEA", "3 EGG ROLLS", "2 LO MEIN"), first=8, **k):
    """torn-off piece of receipt lying on a table or floor: runs along X, wavy, with a rolled-up end at +X and a lifted tip at -X; printed side up"""
    L = max(.1, length); P = [(-L / 2 + L * i / 40, .006 + wave * math.sin(math.pi * i / 40 * 2) ** 2 * (1 - i / 60) + .10 * max(0, 1 - i / 9) ** 2) for i in range(41)]; c = (P[-1][0], P[-1][1] + r); N = int(40 * turns)
    P += [(c[0] + (r - .055 * r / .13 * i / 40) * math.sin(2 * math.pi * i / 40), c[1] - (r - .055 * r / .13 * i / 40) * math.cos(2 * math.pi * i / 40)) for i in range(1, N)]
    V = [(x, y, z) for x, z in P for y in (-w / 2, w / 2)]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(P) - 1)]; d = [0]; [d.append(d[-1] + math.dist(P[i], P[i + 1])) for i in range(len(P) - 1)]; TL = 6.0
    me = bpy.data.meshes.new(f"{n}_curl"); me.from_pydata(V, [], F); uv = me.uv_layers.new(name="UVMap").data
    for l in me.loops: i, q = divmod(l.vertex_index, 2); uv[l.index].uv = ((1 - q) / 4, 1 - d[i] / TL)
    _finish(f"{n}_curl", me, _ribmat(_strip(tuple(items), w, TL, 4, first, 10)), g); [setattr(p, "use_smooth", True) for p in me.polygons]; grip(g, (0, 0, .03), (0, 1, 0), (1, 0, 0))


def _grey(): import newhair; return newhair.GREY
def _rib(g): return next(o for o in g.children if o.name.endswith("_ribbon")).data.shape_keys
def receipt_set(g, length): """length of paper that has come out"""; _rib(g).eval_time = g["f0"] + (g["f1"] - g["f0"]) * max(0, min(1, length / (g["ns"] * g["step"])))
def receipt_key(g, frame): _rib(g).keyframe_insert("eval_time", frame=frame)


# ------------------------------------------------------------------ telephone
@prop
def handset(g, n, col="#B5241E", **k):
    """about .96 long: use s=.8 for the usual figures; receiver, upright, ear and mouth piece towards -Y; for act_kit phone_call"""
    m = pmat("kit_phone" + col, col, .28, .3, spec=.45); bar(f"{n}_h", [(0, .015, .06), (0, .13, .16), (0, .17, .48), (0, .13, .80), (0, .015, .90)], .070, m, g, 16, 36); dk = black()
    for z, t in ((.14, 16), (.82, -16)): e = empty(f"{n}_e{z}", (0, .02, z), g); e.rotation_euler = (rad(90 + t), 0, 0); lathe(f"{n}_c{z}", [(0, -.05), (.10, -.05), (.135, -.02), (.145, .05), (.13, .075), (.115, .08), (0, .08)], m, e, n=36); lathe(f"{n}_d{z}", [(0, .082), (.098, .082), (.100, .078)], dk, e, n=30)
    for z in (.48, .40): [grip(g, (0, .165, z), (0, 0, 1), d) for d in ((0, -1, 0), (1, 0, 0), (-1, 0, 0), (.7, -.7, 0), (-.7, -.7, 0))]
    [grip(g, (0, .24, z), a, (0, -1, 0), "palm").__setitem__("use", "call") for z in (.44, .34) for a in ((0, 0, 1), (1, 0, 0))]; [grip(g, (0, .24, .46), (0, 0, 1), (0, -1, 0), "palm").__setitem__("use", "show") for _ in (0,)]; g["cord"] = (0, .06, .04)


@prop
def desk_phone(g, n, col="#B5241E", lifted=False, **k):
    """push-button telephone; lifted=True leaves the cradle empty (use the prop `handset` and cord())"""
    m = pmat("kit_phone" + col, col, .28, .3, spec=.45); V = [(-.5, -.42, 0), (.5, -.42, 0), (.5, .42, 0), (-.5, .42, 0), (-.47, -.40, .14), (.47, -.40, .14), (.47, .38, .36), (-.47, .38, .36)]; me = bpy.data.meshes.new(f"{n}_b"); me.from_pydata(V, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.update(); _finish(f"{n}_b", me, m, g, bevel=.05, seg=5); q = empty(f"{n}_k", (.14, -.10, .222), g); q.rotation_euler = (math.atan2(.22, .78), 0, 0); wh = pmat("kit_key", "#F1EDE2", .4, .15); slab(f"{n}_pl", .52, .48, .012, black(), q, .03, .004, (0, 0, 0), flat=True); boxes(f"{n}_ks", [((c - 1) * .15, (1.5 - r) * .105, .028, .105, .075, .04) for r in range(4) for c in range(3)], wh, q, .012)
    [block(f"{n}_cr{s}", (.05, .20, .10), (-.34 + s * .11, .22, .36), m, g, .02) for s in (-1, 1)]; g["cord"] = (-.50, .10, .08)
    if not lifted: e = empty(f"{n}_hs", (-.29, .50, .56), g); e.rotation_euler = (rad(106), 0, 0); K.REG["handset"](e, f"{n}_hh", col=col)


def cord(name, a, b, col="#B5241E", r=.05, turns=None, sag=.35, parent=None):
    """curly telephone cord between two world points (static: make one per shot or key a swap)"""
    a, b = Vector(a), Vector(b); L = (b - a).length; T = turns or int(L / .075); N = T * 12; P = []
    for i in range(N + 1): u = i / N; c = a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))); d = (b - a) - Vector((0, 0, sag * 4 * (1 - 2 * u))); d.normalize(); x = d.cross(Vector((0, 1, .1))).normalized(); y = d.cross(x); q = u * T * 2 * math.pi; P.append(c + (x * math.cos(q) + y * math.sin(q)) * r)
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .013; cu.bevel_resolution = 2; s = cu.splines.new("POLY"); s.points.add(N); [setattr(s.points[i], "co", (*p, 1)) for i, p in enumerate(P)]; cu.materials.append(pmat("kit_phone" + col, col, .28, .3, spec=.45)); o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.parent = parent; return o
