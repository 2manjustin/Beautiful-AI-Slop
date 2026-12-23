"""props_kit.py - prop library in the F1-F3 finish.   get(name, **options) -> root Empty   |   names() lists everything.
Conventions: origin = bottom centre, z up, the FRONT (text, screen, picture) faces -Y like a figure at rot 0. `s` scales any prop, `parent`, `loc`, `rot` place it.
Text / pictures: every sheet, screen and sign takes  text= / title= (drawn here, Latin or Chinese)  or  picture="any.png".
Grip points: child Empties called <prop>.grip.<n>: X = edge / axis the fingers close round, Y = direction from the hand INTO the prop.
  o["grip"] = "rod"  (thin edge or handle sits in the finger hole) | "wrap" (round body, C of the hand closes on it) | "palm" (flat side).
act_kit.hold() reads them; nothing here knows about figures."""
import hashlib, math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
import brick_engine as E
from brick_engine import empty, hexc, _link
import figure_sculpt as FS, props_a as PA
from figure_sculpt import pmat, imgmat, block, _finish, TEX
rad = math.radians
OUT = os.path.join(TEX, "kit"); WF = "C:/Windows/Fonts/"
REG = {}


def prop(fn): REG[fn.__name__.rstrip("_")] = fn; return fn
def names(): return sorted(REG)


SIZE = dict(cup=.82, handset=.9, notebook=.86, textbook=.80)      # usual size next to the figures' hands when s is not given


def get(name, /, parent=None, loc=None, rot=0, s=None, id=None, **k):
    """build a prop. rot = degrees about z. id = own name (needed only when you want to find it later)"""
    s = SIZE.get(name, 1.0) if s is None else s
    n = id or f"{name}{sum(1 for o in bpy.data.objects if o.get('prop') == name)}"
    g = empty(n, (0, 0, 0), parent); g["prop"] = name; REG[name](g, n, **k)
    if loc is not None: g.location = loc
    g.rotation_euler = (0, 0, rad(rot)); g.scale = (s,) * 3; return g


def grips(o): return [c for c in o.children_recursive if "grip" in c]


def grip(g, p, axis, into, kind="rod", r=0.0):
    x = Vector(axis).normalized(); y = Vector(into).normalized(); z = x.cross(y); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = p
    e = empty(f"{g.name}.grip.{len(grips(g))}", (0, 0, 0), g); e.matrix_local = m; e["grip"] = kind; e["r"] = float(r); return e


def lay(o, flat=True):
    """put a sheet / book / phone down on its back (front up), reading direction kept"""
    o.rotation_euler = (rad(-90 if flat else 0), 0, o.rotation_euler.z); return o


# ------------------------------------------------------------------ pictures
def font(n, size, text=""):
    from PIL import ImageFont
    if any(ord(c) > 0x2E80 for c in text): n = "msyhbd.ttc" if "b" in n[-6:] else "msyh.ttc"
    return ImageFont.truetype(WF + n, int(size))


def wrap(d, text, f, w):
    out = []
    for para in str(text).split("\n"):
        toks = para.split(" ") if " " in para or all(ord(c) < 0x2E80 for c in para) else list(para); sep = " " if " " in para else ""; line = ""
        for t in toks:
            q = line + (sep if line else "") + t
            if line and d.textlength(q, font=f) > w: out.append(line); line = t
            else: line = q
        out.append(line)
    return out


def fit(d, text, name, w, h, lead=1.18, top=400):
    """largest font size whose wrapped text fits w x h -> (font, lines)"""
    lo, hi = 8, top
    while hi - lo > 1:
        m = (lo + hi) // 2; f = font(name, m, text); L = wrap(d, text, f, w); ok = len(L) * m * lead <= h and max(d.textlength(q, font=f) for q in L) <= w; lo, hi = (m, hi) if ok else (lo, m)
    f = font(name, lo, text); return f, wrap(d, text, f, w)


def draw(kind, w, h, **k):
    """draw (once) a picture for a sheet of w x h units and return its path. kind = page | screen | sign | photo | cover | note"""
    from PIL import Image, ImageDraw, ImageFilter
    os.makedirs(OUT, exist_ok=True); key = hashlib.md5(repr((kind, w, h, sorted(k.items()), 5)).encode()).hexdigest()[:12]; fn = os.path.join(OUT, f"{kind}_{key}.png")
    if os.path.exists(fn): return fn
    P = 1400 / max(w, h); W, H = int(w * P), int(h * P); rs = random.Random(key); u = min(W, H)
    def paper(c, var=5):
        im = Image.new("RGB", (W, H), c); n = Image.effect_noise((W // 6 + 1, H // 6 + 1), 40).resize((W, H), Image.BICUBIC); return Image.composite(im, Image.new("RGB", (W, H), tuple(max(0, x - var * 3) for x in c)), n.point(lambda v: min(255, v + 90)))
    if kind == "page":
        im = paper(k.get("paper", (246, 240, 222))); d = ImageDraw.Draw(im); m = u * .09; y = m; ink = k.get("ink", (44, 38, 40)); face = k.get("face", "georgia.ttf")
        if k.get("title"):
            f, L = fit(d, k["title"], face.replace(".ttf", "b.ttf"), W - 2 * m, H * .16, top=int(u * .13))
            for q in L: d.text(((W - d.textlength(q, font=f)) / 2 if k.get("center") else m, y), q, fill=ink, font=f); y += f.size * 1.2
            y += u * .03
        if k.get("text"):
            f, L = fit(d, k["text"], face, W - 2 * m, H - y - m, 1.42, int(u * k.get("size", .075)))
            for q in L: d.text((m, y), q, fill=ink, font=f); y += f.size * 1.42
        elif k.get("lines", True):
            while y < H - m * 1.4: d.rounded_rectangle([m, y, m + (W - 2 * m) * rs.uniform(.62, 1), y + u * .014], u * .007, fill=(120, 112, 108)); y += u * .062
        if k.get("mark"): f = font("segoeprb.ttf", u * .17); d.text((W - m - d.textlength(k["mark"], font=f), H - m - u * .17), k["mark"], fill=(196, 40, 32), font=f)
    elif kind == "screen":
        dark = k.get("dark", False); app = k.get("app", "doc"); bg, card, ink, dim = ((24, 27, 36), (38, 42, 54), (238, 240, 245), (150, 156, 170)) if dark else ((221, 228, 240), (252, 252, 253), (34, 36, 44), (150, 156, 168)); im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
        t, x = k.get("title", ""), k.get("text", "")
        if app == "chat":
            y = H * .05; pad = u * .035
            if t: f = font("segoeuib.ttf", u * .075, t); d.text(((W - d.textlength(t, font=f)) / 2, y), t, fill=ink, font=f); y += u * .14
            for i, q in enumerate(x.split("\n")):
                me = q.startswith(">"); q = q.lstrip("> "); f = font("segoeui.ttf", u * .068, q); L = wrap(d, q, f, W * .68); bw = max(d.textlength(a, font=f) for a in L) + 2 * pad; bh = len(L) * f.size * 1.3 + 1.4 * pad; x0 = W - bw - pad if me else pad
                d.rounded_rectangle([x0, y, x0 + bw, y + bh], u * .045, fill=(52, 120, 236) if me else card)
                for j, a in enumerate(L): d.text((x0 + pad, y + pad * .5 + j * f.size * 1.3), a, fill=(255, 255, 255) if me else ink, font=f)
                y += bh + pad
        elif app == "message":      # one big centred card
            m = u * .09; d.rounded_rectangle([m, H * .16, W - m, H * .84], u * .05, fill=card); y = H * .16 + m
            if t:
                f, L = fit(d, t, "segoeuib.ttf", W - 4 * m, H * (.24 if x else .5), top=int(u * .2))
                for q in L: d.text(((W - d.textlength(q, font=f)) / 2, y), q, fill=ink, font=f); y += f.size * 1.2
                y += u * .03
            if x:
                f, L = fit(d, x, "segoeui.ttf", W - 4 * m, H * .84 - m * .6 - y, 1.35, int(u * .1))
                for q in L: d.text(((W - d.textlength(q, font=f)) / 2, y), q, fill=dim if t else ink, font=f); y += f.size * 1.35
        else:
            d.rectangle([0, 0, W, H * .062], fill=tuple(int(c * .90) for c in bg)); [d.ellipse([W * .018 + i * u * .036, H * .02, W * .018 + i * u * .036 + u * .022, H * .02 + u * .022], fill=c) for i, c in enumerate(((236, 106, 94), (244, 190, 79), (98, 197, 84)))]
            x0 = W * .17 if W > H else W * .06; d.rectangle([x0, H * .105, W - x0, H], fill=card); m = u * .06; y = H * .105 + m; cw = W - 2 * x0 - 2 * m
            if t: f, L = fit(d, t, "georgiab.ttf", cw * (.62 if k.get("note") else 1), H * .10, top=int(u * .078)); d.text((x0 + m, y), t, fill=ink, font=f)
            if k.get("note"): f2 = font("arial.ttf", u * .034); d.text((W - x0 - m - d.textlength(k["note"], font=f2), y + u * .026), k["note"], fill=dim, font=f2)
            y += u * .125 if t else 0; f = font("georgia.ttf", u * k.get("size", .054), x); L = wrap(d, x, f, cw) if x else [""]
            for q in L[-int((H - y - m * .4) / (f.size * 1.36)):]: d.text((x0 + m, y), q, fill=ink, font=f); y += f.size * 1.36
            if k.get("cursor", True): cx = x0 + m + d.textlength(L[-1], font=f) + u * .008; d.rectangle([cx, y - f.size * 1.28, cx + u * .005, y - f.size * .22], fill=ink)
    elif kind in ("sign", "cover"):
        bg = k.get("bg", (150, 28, 30)); fg = k.get("fg", (250, 226, 158)); im = paper(bg, 3); d = ImageDraw.Draw(im); m = u * .10
        if k.get("border", True): d.rounded_rectangle([m * .45, m * .45, W - m * .45, H - m * .45], u * .03, outline=fg, width=max(3, int(u * .018)))
        t, x = k.get("title", ""), k.get("text", ""); y0, y1 = m, H - m; hh = (y1 - y0) * (.62 if t and x else 1)
        for q, n, a, b in ((t, k.get("face", "georgiab.ttf"), y0, y0 + hh), (x, "georgia.ttf", y0 + (hh if t else 0), y1)):
            if q:
                f, L = fit(d, q, n, W - 2.4 * m, (b - a) * .94, 1.12); y = a + ((b - a) - len(L) * f.size * 1.12) / 2 - f.size * .06
                for z in L: d.text(((W - d.textlength(z, font=f)) / 2, y), z, fill=fg, font=f); y += f.size * 1.12
    elif kind == "photo":      # neutral landscape print when no picture is given
        im = Image.new("RGB", (W, H), (244, 236, 218)); q = Image.new("RGB", (W, H), (214, 190, 150)); d = ImageDraw.Draw(q); base = H * .62
        for y in range(H): t = y / H; d.line([(0, y), (W, y)], fill=(int(236 - 40 * t), int(196 - 60 * t), int(140 - 50 * t)))
        for i in range(3): y = base - (2 - i) * H * .09; pts = [(0, H)] + [(W * j / 24, y - H * .09 * math.sin(j * .5 + i * 2.1) * (1 - i * .2)) for j in range(25)] + [(W, H)]; d.polygon(pts, fill=((150, 120, 96), (112, 92, 74), (74, 62, 50))[i])
        d.ellipse([W * .66, H * .16, W * .66 + u * .16, H * .16 + u * .16], fill=(250, 226, 170)); m = int(u * .07); im.paste(q.filter(ImageFilter.GaussianBlur(u * .002)).crop((m, m, W - m, H - m)), (m, m))
        if k.get("text"): d = ImageDraw.Draw(im); f, L = fit(d, k["text"], "georgiab.ttf", W * .7, H * .14); tw = d.textlength(L[0], font=f); d.rectangle([(W - tw) / 2 - u * .03, H * .12, (W + tw) / 2 + u * .03, H * .12 + f.size * 1.4], fill=(244, 236, 218)); d.text(((W - tw) / 2, H * .13), L[0], fill=(168, 38, 30), font=f)
    elif kind == "note":
        c = k.get("col", (96, 132, 100)); im = paper(tuple(min(255, x + 105) for x in c), 4); d = ImageDraw.Draw(im); m = u * .07; d.rectangle([m, m, W - m, H - m], outline=c, width=int(u * .025)); d.ellipse([W / 2 - u * .27, H / 2 - u * .27, W / 2 + u * .27, H / 2 + u * .27], outline=c, width=int(u * .02)); f = font("georgiab.ttf", u * .30); t = str(k.get("text", "20"))
        d.text(((W - d.textlength(t, font=f)) / 2, H / 2 - u * .19), t, fill=c, font=f); f = font("georgiab.ttf", u * .15)
        for x, y in ((m * 1.7, m * 1.4), (W - m * 1.7 - d.textlength(t, font=f), H - m * 1.4 - u * .17)): d.text((x, y), t, fill=c, font=f)
    im.save(fn); return fn


def pic(path, glow=0.0, rough=.8, coat=0.0):
    """material from a picture; glow > 0 = lit screen"""
    n = f"kit_{os.path.basename(path)}_{glow}"
    if n in FS._M: return FS._M[n]
    m = imgmat(n, os.path.abspath(path), rough, False, coat, glow)
    if glow: b = m.node_tree.nodes["Principled BSDF"]; m.node_tree.links.remove(b.inputs["Base Color"].links[0]); b.inputs["Base Color"].default_value = (.01, .01, .012, 1); b.inputs["Specular IOR Level"].default_value = .15; m.cycles.emission_sampling = "NONE"
    return m


# ------------------------------------------------------------------ mesh helpers
def rrect(w, h, r, n=6, cx=0, cy=0): return [(cx + sx * (w / 2 - r) + r * math.cos(rad(a + 90 * i / n)), cy + sy * (h / 2 - r) + r * math.sin(rad(a + 90 * i / n))) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]


def sheet(name, w, h, mat, parent, thick=.012, bow=0.0, sag=0.0, curl=0.0, back=None, y=0.0, n=16, z0=0.0, r=0.0):
    """printed sheet standing on z0, front -Y, whole picture on the front; bow = bend about z, sag = hanging edge (banner), curl = top falls back"""
    V, F, U = [], [], []; N = n + 1
    for side in (0, 1):
        for j in range(N):
            for i in range(N): u, v = i / n, j / n; V.append(((u - .5) * w, y - bow * math.cos((u - .5) * math.pi) + curl * v * v + (side * thick), z0 + v * h - sag * (1 - (2 * u - 1) ** 2))); U.append((u, v))
    M = N * N
    for j in range(n):
        for i in range(n): a = j * N + i; F.append((a, a + 1, a + N + 1, a + N)); F.append((a + M, a + N + M, a + N + 1 + M, a + 1 + M))
    rim = [i for i in range(N)] + [j * N + n for j in range(1, N)] + [n * N + i for i in range(n - 1, -1, -1)] + [j * N for j in range(n - 1, 0, -1)]
    F += [(rim[i], rim[i] + M, rim[(i + 1) % len(rim)] + M, rim[(i + 1) % len(rim)]) for i in range(len(rim))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); q = me.uv_layers.new(name="UVMap").data
    for l in me.loops: q[l.index].uv = U[l.vertex_index]
    o = _finish(name, me, mat, parent); me.materials.append(back or pmat("kit_paper_back", "#E6DDC8", .85, 0))
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < 2 * n * n and i % 2 == 0 else 1; p.use_smooth = i < 2 * n * n
    return o


def slab(name, w, h, t, mat, parent, r=.06, bev=.012, loc=(0, 0, 0), rot=(0, 0, 0), flat=False):
    """rounded plate. standing (XZ, front face y=0, thickness to +y) or flat (XY, underside z=0)"""
    P = rrect(w, h, r); n = len(P)
    if flat: V = [(x, y, 0) for x, y in P] + [(x, y, t) for x, y in P]
    else: V = [(x, 0, y + h / 2) for x, y in P] + [(x, t, y + h / 2) for x, y in P]
    F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); FS._uvbox(me)
    return _finish(name, me, mat, parent, loc, rot, bev, 3, 50)


def boxes(name, B, mat, parent, bev=.012, loc=(0, 0, 0), rot=(0, 0, 0)):
    """many small boxes (cx, cy, cz, sx, sy, sz) in one mesh"""
    V, F = [], []
    for cx, cy, cz, sx, sy, sz in B:
        b = len(V); V += [(cx + a * sx / 2, cy + q * sy / 2, cz + c * sz / 2) for c in (-1, 1) for q in (-1, 1) for a in (-1, 1)]; F += [tuple(b + i for i in f) for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); return _finish(name, me, mat, parent, loc, rot, bev, 2)


lathe = PA.lathe
def bar(name, pts, r, mat, parent, n=12, seg=28): return PA.tube(name, pts, [r, r], mat, parent, n, seg)
def silver(): return pmat("kit_silver", "#A9ABB0", .34, .10, metallic=.55, spec=.4)
def black(): return pmat("kit_black", "#17181C", .34, .2, spec=.4)
def side_grips(g, w, h, d=.05):
    """a standing sheet: left / right edges at 1/2 and 1/3 height, bottom edge left / right"""
    for z in (.5, .3): grip(g, (-w / 2 + d, 0, h * z), (0, 0, 1), (1, 0, 0)); grip(g, (w / 2 - d, 0, h * z), (0, 0, 1), (-1, 0, 0))
    grip(g, (-w * .22, 0, d), (1, 0, 0), (0, 0, 1)); grip(g, (w * .22, 0, d), (1, 0, 0), (0, 0, 1))


# ------------------------------------------------------------------ screens
@prop
def laptop(g, n, title="", text="", picture=None, app="doc", open=108, col=None, glow=.80, light=0, **k):
    """silver laptop, no brand. Screen towards -Y (the user sits there). open = lid angle, light = watts of screen glow on the user"""
    W, D, T = 1.70, 1.14, .055; m = pmat("kit_lap" + col, col, .4, .1, metallic=.3) if col else silver(); dk = black(); key = pmat("kit_key", "#24262B", .5, .05)
    slab(f"{n}_base", W, D, T, m, g, .07, .014, (0, 0, .015), flat=True); slab(f"{n}_well", W * .87, D * .47, .006, dk, g, .03, 0, (0, D * .155, .015 + T), flat=True); slab(f"{n}_pad", W * .32, D * .25, .005, pmat("kit_pad", "#94969B", .3, .1, metallic=.4), g, .025, 0, (0, -D * .30, .015 + T), flat=True)
    B = []; kw = W * .84 / 13
    for j in range(5):
        for i in range(13):
            if j == 0 and 3 <= i <= 8:
                if i == 3: B.append((-W * .42 + 6 * kw, D * .155 - D * .19, .015 + T + .014, 6 * kw * .92, D * .072, .016))
                continue
            B.append((-W * .42 + (i + .5) * kw, D * .155 + (j - 2) * D * .092, .015 + T + .014, kw * .82, D * .072, .016))
    boxes(f"{n}_keys", B, key, g, .005); fz = pmat("kit_foot", "#2A2A2C", .8, 0); [E.cyl(f"{n}_ft", .05, .018, (sx * W * .42, sy * D * .4, .009), fz, g, seg=12) for sx in (-1, 1) for sy in (-1, 1)]
    lid = empty(f"{n}_lid", (0, D / 2 - .02, .015 + T + .012), g); lid.rotation_euler = (rad(90 - open), 0, 0); LH = 1.10; slab(f"{n}_shell", W, LH, .035, m, lid, .07, .010, (0, 0, .02)); slab(f"{n}_bez", W - .05, LH - .05, .010, dk, lid, .055, .003, (0, -.009, .045))
    sw, sh = W - .15, LH - .19; img = picture or draw("screen", sw, sh, title=title, text=text, app=app, **k); sheet(f"{n}_screen", sw, sh, pic(img, glow), lid, .003, y=-.014, n=2, z0=.115); E.cyl(f"{n}_hinge", .028, W * .74, (0, D / 2 - .02, .015 + T + .008), dk, g, rot=(0, rad(90), 0), seg=14)
    if light:
        l = bpy.data.lights.new(f"{n}_glow", "AREA"); l.energy = light; l.shape = "RECTANGLE"; l.size, l.size_y = sw, sh; l.color = (.72, .84, 1); o = bpy.data.objects.new(f"{n}_glow", l); o.location = (0, -.05, .115 + sh / 2); o.rotation_euler = (rad(90), 0, 0); _link(o, lid)
    for sx in (-1, 1): e = grip(g, (sx * .36, -D * .10, .015 + T + .03), (1, 0, 0), (0, 0, -1), "palm"); e["use"] = "type"
    for sx in (-1, 1): grip(g, (sx * (W / 2 - .05), 0, .045), (0, 1, 0), (-sx, 0, 0))


def _slate(g, n, w, h, t, r, title, text, picture, app, glow, k, case):
    m = pmat("kit_case" + case, case, .42, .12); slab(f"{n}_body", w, h, t, m, g, r, .016, (0, -t / 2, 0)); slab(f"{n}_glass", w - .035, h - .035, .004, black(), g, r * .85, 0, (0, -t / 2 - .003, .0175)); b = .045
    sheet(f"{n}_screen", w - 2 * b, h - 2 * b - .02, pic(picture or draw("screen", w - 2 * b, h - 2 * b - .02, title=title, text=text, app=app, **k), glow, .3), g, .001, y=-t / 2 - .005, n=2, z0=b + .01); side_grips(g, w, h, .035)
    [grip(g, (0, t / 2, h * z), a, (0, -1, 0), "palm").__setitem__("use", "call") for z in (.45, .32) for a in ((0, 0, 1), (1, 0, 0))]
    slab(f"{n}_cam", w * .30 if w < .6 else .16, .11 if w > .6 else w * .30, .014, black(), g, .035, .004, (w * .24 if w < .6 else w * .38, t / 2, h - (.17 if w < .6 else .16)))


@prop
def phone(g, n, title="", text="Hello!", picture=None, app="chat", glow=.85, case="#2B3140", **k): _slate(g, n, .50, .96, .07, .075, title, text, picture, app, glow, k, case)
@prop
def tablet(g, n, title="", text="", picture=None, app="message", glow=.82, case="#3A3C42", w=1.34, h=.98, **k): _slate(g, n, w, h, .07, .08, title, text, picture, app, glow, k, case)


# ------------------------------------------------------------------ paper
@prop
def paper(g, n, title="", text="", picture=None, w=.80, h=1.06, bow=.03, curl=.05, mark="", lines=True, **k):
    """single sheet. text or title empty -> grey writing lines. mark = red hand-written grade"""
    sheet(f"{n}_s", w, h, pic(picture or draw("page", w, h, title=title, text=text, mark=mark, lines=lines, **k)), g, .008, bow, 0, curl); side_grips(g, w, h)


@prop
def letter(g, n, text="", to="", seal=True, w=1.10, h=.70, col="#E9DDC2", **k):
    """envelope; `to` on the front, wax seal and flap on the back; text = a sheet peeping out of the top"""
    m = pmat("kit_env" + col, col, .85, 0, bump=.05); slab(f"{n}_b", w, h, .035, m, g, .015, .006, (0, -.017, 0)); sheet(f"{n}_f", w - .03, h - .03, pic(draw("page", w, h, text=to, title="", lines=False, paper=tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)), size=.13)), g, .002, y=-.0205, n=2, z0=.015)
    FS.plate(f"{n}_fl", [(-w / 2 + .01, h - .008), (w / 2 - .01, h - .008), (0, h * .42)], .0185, .010, pmat("kit_env2" + col, col, .8, 0), g, .004)
    if seal: E.cyl(f"{n}_sl", .085, .022, (0, .036, h * .46), pmat("kit_wax", "#8E1A1C", .35, .3), g, rot=(rad(90), 0, 0), seg=28, bevel=.008)
    if text: sheet(f"{n}_in", w * .90, h * .9, pic(draw("page", w * .9, h * .9, text=text)), g, .004, y=.0, n=4, z0=h * .32)
    side_grips(g, w, h)


@prop
def card(g, n, title="", text="", picture=None, w=.74, h=1.0, bg="#A32A2C", fg="#F6E3AE", stand=True, inside="", **k):
    """folded greeting card, half open; title / text / picture on the cover, `inside` on the right-hand page"""
    c = lambda q: tuple(int(q[i:i + 2], 16) for i in (1, 3, 5)); f = empty(f"{n}_front", (-w / 2, .0, 0), g); f.rotation_euler = (0, 0, rad(-14)); b = empty(f"{n}_back", (-w / 2, .012, 0), g); b.rotation_euler = (0, 0, rad(16 if stand else -8))
    a = sheet(f"{n}_c", w, h, pic(picture or draw("cover", w, h, title=title, text=text, bg=c(bg), fg=c(fg))), f, .018, n=2); a.location.x = w / 2; q = sheet(f"{n}_i", w, h, pic(draw("page", w, h, text=inside, lines=not inside)), b, .018, n=2, back=pmat("kit_card" + bg, bg, .8, 0)); q.location.x = w / 2
    grip(g, (-w / 2 + .05, .0, h * .42), (0, 0, 1), (1, 0, 0)); grip(g, (-w / 2 + .05, .0, h * .3), (0, 0, 1), (1, 0, 0))


@prop
def photo(g, n, picture=None, text="", w=1.10, h=.82, frame=True, col="#3D2012", stand=False, **k):
    """photo print, framed or loose. picture = any image; text = caption drawn into the stand-in picture. stand = easel leg, leans back 12 degrees"""
    t = .085 if frame else 0; q = empty(f"{n}_p", (0, 0, 0), g); q.rotation_euler = (rad(-12 if stand else 0), 0, 0); p = pic(picture or draw("photo", w, h, text=text), 0, .45, .15)
    if frame:
        import room as R; fm = R.wood("kit_frame" + col, "#24120A", col, .42, .2)
        for x, z, a, b in ((0, h + t * 1.5, w + 2 * t, t), (0, t / 2, w + 2 * t, t), (-w / 2 - t / 2, h / 2 + t, t, h + .004), (w / 2 + t / 2, h / 2 + t, t, h + .004)): block(f"{n}_f", (a, .075, b), (x, 0, z), fm, q, .016)
        slab(f"{n}_bk", w + .06, h + .06, .012, pmat("kit_backing", "#5A4430", .9, 0), q, .01, 0, (0, .012, t - .03))
    sheet(f"{n}_i", w + (.004 if frame else 0), h + (.004 if frame else 0), p, q, .010, .0 if frame else .012, y=-.006, n=8, z0=t - (.002 if frame else 0))
    if stand: block(f"{n}_leg", (.16, .02, h * .8), (0, .34, h * .39), pmat("kit_backing", "#5A4430", .9, 0), g, .006, rot=(rad(14), 0, 0))
    side_grips(q, w + 2 * t, h + 2 * t, .045)


@prop
def book(g, n, title="A Book", text="", picture=None, col="#7C2A2C", fg="#EBD9A6", opened=False, w=.80, h=1.08, th=.16, **k):
    """closed hardback, or opened=True: two pages of text facing -Y"""
    cv = pmat("kit_cover" + col, col, .55, .08, bump=.06); pg = pmat("kit_pages", "#E9E0C8", .9, 0, bump=.1); c = lambda q: tuple(int(q[i:i + 2], 16) for i in (1, 3, 5))
    if opened:
        T = str(text); half = len(T) // 2; half = T.find(" ", half) if " " in T[half:] else half
        for sx, tx in ((-1, T[:half]), (1, T[half:])):
            q = empty(f"{n}_h{sx}", (0, .0, 0), g); q.rotation_euler = (0, 0, rad(sx * -9)); o = slab(f"{n}_cv{sx}", w + .03, h + .05, .026, cv, q, .02, .008, (sx * (w / 2 + .02), .05, 0)); sheet(f"{n}_pg{sx}", w, h, pic(draw("page", w, h, title=title if sx < 0 and title != "A Book" else "", text=tx, lines=not tx)), q, .06, .045, y=-.012, z0=.025, back=pg).location.x = sx * (w / 2 + .012)
        E.cyl(f"{n}_sp", .035, h + .05, (0, .055, (h + .05) / 2), cv, g, seg=12); W = 2 * (w + .03) * math.cos(rad(9)); y = -(w + .03) * math.sin(rad(9)) + .063
        for sx in (-1, 1):
            for z in (.45, .28): grip(g, (sx * (W / 2 - .045), y, h * z), (0, 0, 1), (-sx, -.158, 0))
    else:
        block(f"{n}_pages", (w - .05, th - .05, h - .06), (.012, 0, h / 2), pg, g, .008); slab(f"{n}_c1", w, h, .026, cv, g, .02, .008, (0, -th / 2, 0)); slab(f"{n}_c2", w, h, .026, cv, g, .02, .008, (0, th / 2 - .026, 0)); block(f"{n}_sp", (.03, th - .004, h - .004), (-w / 2 + .008, 0, h / 2), cv, g, .012)
        sheet(f"{n}_t", w - .06, h - .06, pic(picture or draw("cover", w - .06, h - .06, title=title, text=k.get("author", ""), bg=c(col), fg=c(fg)), 0, .55), g, .002, y=-th / 2 - .003, n=2, z0=.03)
        for sx in (-1, 1): grip(g, (sx * w / 2, 0, h * .5), (0, 0, 1), (-sx, 0, 0), "palm", th / 2)
        grip(g, (0, 0, 0), (1, 0, 0), (0, 0, 1), "palm", th / 2)


@prop
def menu(g, n, title="MENU", text="", picture=None, col="#7A1C1E", **k): paper(g, n, title, text, picture, .92, 1.26, .0, .0, paper=(248, 238, 214), center=True, **k); slab(f"{n}_bk", .98, 1.32, .02, pmat("kit_menu" + col, col, .5, .15), g, .03, .006, (0, .016, -.03))


@prop
def money(g, n, value=20, count=1, col=(96, 132, 100), w=.86, h=.40, **k):
    """invented bank notes (no real currency); count > 1 fans them out"""
    p = pic(draw("note", w, h, text=str(value), col=col)); c = min(count, 7)
    for i in range(c): q = empty(f"{n}_{i}", (0, i * .014, 0), g); q.rotation_euler = (0, rad((i - (c - 1) / 2) * 7), 0); sheet(f"{n}_s{i}", w, h, p, q, .006, .02, n=6)
    grip(g, (-w * .30, 0, .06), (1, 0, 0), (0, 0, 1)); grip(g, (-w / 2 + .05, 0, h / 2), (0, 0, 1), (1, 0, 0)); grip(g, (w / 2 - .05, 0, h / 2), (0, 0, 1), (-1, 0, 0))


@prop
def sign(g, n, title="OPEN", text="", picture=None, w=1.5, h=.85, bg="#8E1A1C", fg="#F6E3AE", kind="held", **k):
    """kind = held (placard on a stick) | wall (hangs on two cords) | table (small tent) | board (plain)"""
    import room as R; c = lambda q: tuple(int(q[i:i + 2], 16) for i in (1, 3, 5)); z0 = 1.0 if kind == "held" else 0; q = empty(f"{n}_b", (0, 0, z0), g); q.rotation_euler = (rad(-15 if kind == "table" else 0), 0, 0); wd = R.wood("kit_frame#5A3018", "#3A1E10", "#6A3A20", .45, .15)
    slab(f"{n}_bd", w, h, .05, wd, q, .04, .012, (0, 0, 0)); sheet(f"{n}_f", w - .07, h - .07, pic(picture or draw("sign", w - .07, h - .07, title=title, text=text, bg=c(bg), fg=c(fg)), 0, .6), q, .004, y=-.007, n=2, z0=.035)
    if kind == "held": E.cyl(f"{n}_st", .05, 1.45, (0, .095, .725), wd, g, seg=16, bevel=.01); [grip(g, (0, .095, z), (0, 0, 1), d) for z in (.36, .74) for d in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0))]
    else: side_grips(q, w, h)
    if kind == "wall": E.sphere(f"{n}_nail", .035, (0, .03, h + .42), pmat("kit_brass", "#B08436", .3, .2, metallic=.7), g); [bar(f"{n}_cd{s}", [(s * w * .36, .03, h - .02), (s * w * .18, .03, h + .2), (0, .03, h + .41)], .012, pmat("kit_cord", "#6A4A2C", .8, 0), g) for s in (-1, 1)]
    if kind == "table": block(f"{n}_ft", (w * .6, .34, .03), (0, .1, .015), wd, g, .01)


@prop
def banner(g, n, title="WELCOME", picture=None, w=4.6, h=.9, bg="#A8201F", fg="#F8E2A0", sag=.14, ties=True, **k):
    """cloth banner with a natural sag; origin = middle of the un-sagged bottom edge"""
    c = lambda q: tuple(int(q[i:i + 2], 16) for i in (1, 3, 5)); o = sheet(f"{n}_c", w, h, pic(picture or draw("sign", w, h, title=title, bg=c(bg), fg=c(fg)), 0, .9), g, .02, 0, sag, 0, pmat("kit_cloth" + bg, bg, .9, 0), n=40)
    for v in o.data.vertices: v.co.y += .025 * math.sin(v.co.x * 5.1) * (1 - .5 * v.co.z / h)
    cd = pmat("kit_cord", "#6A4A2C", .8, 0)
    if ties: [bar(f"{n}_t{s}{z}", [(s * (w / 2 - .03), .0, h * z), (s * (w / 2 + .14), .01, h * z + .10), (s * (w / 2 + .30), .0, h * (.5 + (z - .5) * .5) + .22)], .016, cd, g) for s in (-1, 1) for z in (.93, .10)]
    side_grips(g, w, h)


# ------------------------------------------------------------------ tableware
def body_grips(g, r, z, h=None):
    """round body: eight directions, hand horizontal, C closing round it"""
    for i in range(8): a = rad(45 * i); grip(g, (0, 0, z), (0, 0, 1), (-math.cos(a), -math.sin(a), 0), "wrap", r)
def rim_grips(g, r, z, tilt=0):
    for i in range(12): a = rad(30 * i); c, s = math.cos(a), math.sin(a); grip(g, (c * (r - .045), s * (r - .045), z), (-s, c, 0), (-c, -s, -tilt))


@prop
def cup(g, n, fill="tea", **k):
    o = PA.cup(f"{n}_c", g, .92, False); _liquid(g, n, .258, .47, fill); body_grips(g, .30, .34); [grip(g, (math.cos(rad(a)) * .315, math.sin(rad(a)) * .315, .30), (-math.sin(rad(a)), math.cos(rad(a)), 0), (-math.cos(rad(a)), -math.sin(rad(a)), 0), "palm") for a in (0, -30, -55, 180, 210, 235)]; [grip(g, (0, 0, .225), (0, 0, 1), (-math.cos(rad(a)), math.sin(rad(a)), 0), "grasp", .293).__setitem__("use", "sip") for a in (0, 25, 50, -25)]


def _liquid(g, n, r, z, fill):
    if fill: lathe(f"{n}_liq", [(0, z), (r, z)], pmat("kit_liq_" + fill, {"tea": "#6B2E10", "coffee": "#2E160C", "milk": "#EFE8DA", "water": "#B9CDD2", "juice": "#D9812A", "soup": "#A85E22", "cocoa": "#5A2E1C"}.get(fill, fill), .24, .12, spec=.3), g)


@prop
def mug(g, n, col="#B5342C", fill="cocoa", text="", **k):
    """chunky mug with a handle big enough for these hands"""
    m = pmat("kit_mug" + col, col, .36, .25); lathe(f"{n}_b", [(0, 0), (.27, 0), (.30, .03), (.31, .10), (.31, .62), (.297, .645), (.272, .64), (.265, .60), (.26, .12), (0, .10)], m, g); _liquid(g, n, .264, .52, fill)
    bar(f"{n}_h", [(.29, 0, .52), (.50, 0, .55), (.63, 0, .46), (.65, 0, .32), (.63, 0, .18), (.50, 0, .10), (.29, 0, .13)], .050, m, g, 14, 40)
    for d in ((-1, 0, 0), (-1, .8, 0), (-1, -.8, 0), (0, 1, 0), (0, -1, 0)): grip(g, (.645, 0, .32), (0, 0, 1), d)
    body_grips(g, .31, .34)


def glassy():
    m = pmat("kit_glass", "#DCE8E6", .08, .1, spec=.5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = .13; return m


@prop
def glass(g, n, fill="water", straw=False, **k):
    lathe(f"{n}_b", [(0, 0), (.20, 0), (.215, .02), (.25, .74), (.245, .755), (.232, .75), (.200, .07), (0, .06)], glassy(), g)
    if fill: m = pmat("kit_gl_" + fill, {"water": "#A9C4CB", "juice": "#E08A2A", "tea": "#8A4518", "milk": "#F2ECDF", "cola": "#2C130B"}.get(fill, fill), .2, .1); m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .45 if fill == "water" else .92; lathe(f"{n}_l", [(0, .068), (.195, .068), (.222, .56), (0, .56)], m, g)
    if straw: bar(f"{n}_st", [(-.10, 0, .10), (.02, 0, .55), (.13, 0, .98), (.30, 0, 1.10)], .026, pmat("kit_straw", "#C63A30", .4, .1), g)
    body_grips(g, .235, .40)


@prop
def teapot(g, n, **k):
    """spout towards -X, handle towards +X"""
    o = PA.teapot(f"{n}_t", g, .72); o.location.z = .432; bpy.data.objects[f"{n}_t_h"].hide_render = True; bpy.data.objects[f"{n}_t_h"].hide_viewport = True; c = PA.china()
    P = [(.40, 0, .66), (.62, 0, .76), (.80, 0, .70), (.86, 0, .50), (.80, 0, .30), (.62, 0, .20), (.42, 0, .24)]; bar(f"{n}_h2", P, .060, c, g, 14, 40)
    for d in ((-1, 0, 0), (-1, .8, 0), (-1, -.8, 0), (0, 1, 0), (0, -1, 0)): grip(g, (.85, 0, .50), (0, 0, 1), d)
    for d in ((0, 0, -1), (-.6, 0, -1), (0, .8, -1), (0, -.8, -1)): grip(g, (.66, 0, .755), (1, 0, 0), d)
    g["spout"] = (-.734, 0.0, .770)


@prop
def plate(g, n, food="bao", count=3, r=.72, **k):
    """food = bao | dumplings | rice | cookies | cake | None"""
    lathe(f"{n}_p", [(0, .0), (r * .60, .0), (r * .64, .0), (r * .70, .015), (r * .96, .070), (r, .095), (r * .995, .125), (r * .965, .135), (r * .92, .125), (r * .70, .070), (0, .060)], pmat("plate", "#F6F3EC", .30, .25, spec=.45), g, n=80); rim_grips(g, r, .105); rs = random.Random(count)
    if food == "bao":
        for i, (x, y) in enumerate({1: [(0, 0)], 2: [(-.24, 0), (.26, -.04)], 3: [(-.42, .06), (.02, -.20), (.42, .10)], 4: [(-.42, .02), (.10, -.32), (.44, .10), (-.02, .36)]}.get(count, [(.44 * math.cos(6.28 * i / count), .44 * math.sin(6.28 * i / count)) for i in range(count)])): o = PA.bao(f"{n}_b{i}", g, .60 * r, i * 1.3); o.location = (x * r, y * r, .064)
    elif food == "dumplings": [_jiaozi(f"{n}_d{i}", g, .30 * r / .72, (r * .50 * math.cos(6.28 * i / count), r * .50 * math.sin(6.28 * i / count), .075), 360 * i / count + 22) for i in range(count)]
    elif food == "cookies": [E.cyl(f"{n}_k{i}", .15, .05, (rs.uniform(-.28, .28), rs.uniform(-.28, .28), .10 + .05 * i), pmat("kit_cookie", "#B4743C", .8, 0, bump=.5, bscale=14), g, rot=(rad(rs.uniform(-7, 7)), rad(rs.uniform(-7, 7)), 0), seg=24, bevel=.02) for i in range(count)]
    elif food == "rice": _rice(g, n, .34, .07)
    elif food == "cake": _cake(g, n)


def _cake(g, n):
    P = [(0, -.36), (.27, .22), (-.27, .22)]; tri = lambda z0, z1, m, k: _prism(f"{n}_{z0}", [(x * k, y * k) for x, y in P], z0, z1, m, g); a, b = pmat("kit_sponge", "#D9A860", .85, 0, bump=.4, bscale=16), pmat("kit_icing", "#F3E9DC", .45, .1)
    tri(.07, .21, a, 1); tri(.206, .25, b, 1.02); tri(.246, .38, a, 1); tri(.376, .44, b, 1.04); E.sphere(f"{n}_ch", .07, (0, .08, .50), pmat("kit_cherry", "#B01E22", .25, .4), g)


def _prism(name, P, z0, z1, mat, g, bev=.02):
    n = len(P); V = [(x, y, z) for z in (z0, z1) for x, y in P]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]); me.update(); return _finish(name, me, mat, g, bevel=bev, seg=3)


def _jiaozi(name, g, s, loc, rot):
    """crescent dumpling with a pleated ridge"""
    V, F = [], []; N, M = 44, 18
    for i in range(N + 1):
        t = i / N; a = (t - .5) * 2.3; w = math.sin(math.pi * min(1, max(0, t))) ** .55; pl = 1 + .10 * math.sin(t * 13 * math.pi)
        for j in range(M):
            q = 2 * math.pi * j / M; x, z = math.cos(q) * .34 * w, math.sin(q) * .30 * w; k = max(0, math.sin(q)); x *= 1 - .86 * k ** 1.5; z = z + .26 * w * k ** 4 * pl if z > 0 else z * .62; R = .72 + x + .05 * k ** 3 * math.sin(t * 13 * math.pi); V.append((R * math.sin(a), .72 - R * math.cos(a), z + .19))
    F = [(i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j) for i in range(N) for j in range(M)]; me = bpy.data.meshes.new(name); me.from_pydata([tuple(c * s for c in v) for v in V], [], F); me.update(); o = _finish(name, me, pmat("dough", "#D8CDB6", .36, .10, ao=("#96805A", .10), spec=.42, sss=.06), g, loc, (0, 0, rad(rot))); return o


@prop
def bao(g, n, **k): o = PA.bao(f"{n}_b", g, .52, .4); body_grips(g, .27, .17); return o
@prop
def dumpling(g, n, **k): _jiaozi(f"{n}_d", g, .42, (0, 0, 0), 0); body_grips(g, .20, .10)


def _rice(g, n, r, z):
    rs = random.Random(2); lathe(f"{n}_rb", [(0, z + r * .62), (r * .4, z + r * .56), (r * .8, z + r * .30), (r, z)], pmat("kit_rice", "#EDE8DA", .6, .05), g); V, F = [], []
    for i in range(520):
        a, q = rs.uniform(0, 6.283), math.sqrt(rs.random()); h = z + r * .62 * (1 - q ** 2.3); c = Vector((q * r * math.cos(a), q * r * math.sin(a), h)); d = Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, .35))).normalized() * .034; u = d.cross(Vector((0, 0, 1))).normalized() * .011; v = d.cross(u).normalized() * .011; b = len(V); V += [tuple(c - d), tuple(c + u), tuple(c + v), tuple(c - u), tuple(c - v), tuple(c + d)]; F += [(b, b + 1 + j, b + 1 + (j + 1) % 4) for j in range(4)] + [(b + 5, b + 1 + (j + 1) % 4, b + 1 + j) for j in range(4)]
    me = bpy.data.meshes.new(f"{n}_rg"); me.from_pydata(V, [], F); me.update(); _finish(f"{n}_rg", me, pmat("kit_rice", "#EDE8DA", .6, .05), g)


@prop
def bowl(g, n, food="noodles", col="#F1ECE2", band="#A8302A", r=.52, **k):
    """food = noodles | rice | soup | None"""
    q = r / .52; m = pmat("kit_bowl" + col, col, .32, .22, spec=.42); lathe(f"{n}_b", [(p * q, z * q) for p, z in ((0, 0), (.22, 0), (.23, .015), (.225, .07), (.34, .12), (.45, .24), (.51, .40), (.52, .46), (.508, .475), (.49, .465), (.475, .39), (.41, .25), (.30, .16), (0, .13))], m, g, n=80)
    if band: lathe(f"{n}_bd", [(p * q, z * q) for p, z in ((.488, .335), (.505, .37), (.516, .415), (.522, .418), (.512, .365), (.494, .33))], pmat("kit_band" + band, band, .4, .2), g, n=80)
    if food in ("soup", "noodles"): _liquid(g, n, .472 * q, .375 * q, "soup")
    if food == "rice": _rice(g, n, .44 * q, .33 * q)
    if food == "noodles":
        rs = random.Random(7); nm = pmat("kit_noodle", "#E8C67E", .42, .15)
        for i in range(15):
            a = rs.uniform(0, 6.28); R0 = rs.uniform(.10, .36) * q; c = (rs.uniform(-.09, .09) * q, rs.uniform(-.09, .09) * q); P = [(c[0] + R0 * math.cos(a + j * .8), c[1] + R0 * math.sin(a + j * .8), (.385 + .05 * math.sin(j * 1.9 + i) + .06 * (1 - R0 / .4)) * q) for j in range(8)]; bar(f"{n}_n{i}", P, .021 * q, nm, g, 7, 44)
        eg = pmat("kit_egg", "#F4EFE4", .35, .1); E.sphere(f"{n}_e", .125 * q, (.17 * q, -.13 * q, .42 * q), eg, g, (1, 1.15, .55)); E.sphere(f"{n}_y", .066 * q, (.17 * q, -.13 * q, .468 * q), pmat("kit_yolk", "#E8922A", .25, .3), g, (1, 1.05, .5)); V = random.Random(3)
        [E.cyl(f"{n}_s{i}", .032 * q, .022, (V.uniform(-.28, .10) * q, V.uniform(-.18, .28) * q, .468 * q), pmat("kit_scallion", "#5E8A34", .5, .05), g, rot=(V.uniform(-.5, .5), V.uniform(-.5, .5), 0), seg=12) for i in range(9)]
    rim_grips(g, r, .44 * q, .9); body_grips(g, r * .93, .30 * q)


@prop
def tray(g, n, col="#5A3018", w=1.9, d=1.2, **k):
    import room as R; wd = R.wood("kit_tray" + col, "#3A1E10", col, .42, .2, "X"); slab(f"{n}_b", w - .06, d - .06, .04, wd, g, .10, .01, (0, 0, .0), flat=True); P = rrect(w, d, .13, 6); N = len(P); q = [(0, .0), (.035, .11), (-.005, .115), (-.045, .035)]; V = []
    for dx, z in q: V += [(x * (1 + 2 * dx / w), y * (1 + 2 * dx / d), z) for x, y in P]
    F = [(j * N + i, j * N + (i + 1) % N, ((j + 1) % 4) * N + (i + 1) % N, ((j + 1) % 4) * N + i) for j in range(4) for i in range(N)]; me = bpy.data.meshes.new(f"{n}_r"); me.from_pydata(V, [], F); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); _finish(f"{n}_r", me, wd, g, bevel=.012, seg=2)
    for sx in (-1, 1):
        for y in (0, -.22, .22): grip(g, (sx * w / 2, y, .075), (0, 1, 0), (-sx, 0, 0))
    g["top"] = .042


@prop
def chopsticks(g, n, col="#7A2A20", spread=5, **k):
    """pair, tips at the origin pointing down -Z ... handles up; food= puts a bite between the tips"""
    m = pmat("kit_chop" + col, col, .35, .25)
    for s in (-1, 1): e = empty(f"{n}_{s}", (s * .012, 0, 0), g); e.rotation_euler = (0, rad(s * spread / 2), 0); lathe(f"{n}_s{s}", [(0, 0), (.014, .0), (.034, 1.25), (0, 1.26)], m, e, n=12)
    if k.get("food") == "noodles": [bar(f"{n}_n{i}", [(-.05 + .025 * i, 0, .10), (-.05 + .03 * i, -.05, .02), (-.04 + .03 * i, -.02 * i % 3, -.22), (-.05 + .025 * i, .02, -.42 - .03 * (i % 3))], .02, pmat("kit_noodle", "#E8C67E", .42, .15), g, 7, 20) for i in range(5)]
    if k.get("food") == "dumpling": _jiaozi(f"{n}_d", g, .30, (0, 0, -.06), 0)
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0)): grip(g, (0, 0, .88), (0, 0, 1), d)


# ------------------------------------------------------------------ things to carry
@prop
def bag(g, n, col="#B98A56", title="", picture=None, w=1.0, h=1.05, d=.48, **k):
    """paper carrier bag with cord handles; title / picture on the front"""
    m = pmat("kit_bag" + col, col, .85, 0, bump=.12, bscale=3); V = [(sx * w / 2 * a, sy * d / 2 * b, z) for z, a, b in ((0, .94, .94), (h * .55, 1.0, 1.0), (h, .98, .80)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; V += [(x * .97, y * .95, z) for x, y, z in V[8:]] + [(x * .93, y * .9, h * .3) for x, y, z in V[4:8]]
    F = [(3, 2, 1, 0)] + [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for b in (0, 4, 8, 12) for i in range(4)] + [(16, 17, 18, 19)]; me = bpy.data.meshes.new(f"{n}_b"); me.from_pydata(V, [], F); me.update(); _finish(f"{n}_b", me, m, g, bevel=.018, seg=2); cd = pmat("kit_cord2", "#7A4A28", .8, 0)
    for sy in (-1, 1): bar(f"{n}_h{sy}", [(-w * .24, sy * d * .37, h - .12), (-w * .23, sy * d * .36, h + .10), (-w * .13, sy * d * .16, h + .30), (0, sy * .03, h + .36), (w * .13, sy * d * .16, h + .30), (w * .23, sy * d * .36, h + .10), (w * .24, sy * d * .37, h - .12)], .024, cd, g, 10, 40)
    if title or picture: c = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)); q = sheet(f"{n}_t", w * .66, h * .36, pic(picture or draw("sign", w * .66, h * .36, title=title, bg=c, fg=(120, 26, 24), border=False)), g, .003, n=2, y=-d / 2 - .012, z0=h * .30)
    for x in ((0, 1, -1), (0, -1, -1), (0, 0, -1)): grip(g, (0, 0, h + .345), (1, 0, 0), x)
    g["hang"] = 1


@prop
def backpack(g, n, col="#2F6E8E", trim="#1D3E50", **k):
    """worn on the back: act_kit.wear(f, bag). Straps run on the +Y side... front pocket on -Y"""
    m = pmat("kit_pack" + col, col, .7, .04, bump=.10, bscale=7); t = pmat("kit_trim" + trim, trim, .65, .05); block(f"{n}_b", (1.06, .50, 1.22), (0, 0, .61), m, g, .16, 6); block(f"{n}_p", (.78, .20, .56), (0, -.31, .36), m, g, .08, 5); block(f"{n}_fl", (.98, .40, .24), (0, -.10, 1.12), t, g, .10, 5)
    for s in (-1, 1): bar(f"{n}_z{s}", [(s * .02, -.415, .56), (s * .18, -.415, .56), (s * .34, -.41, .55)], .014, pmat("kit_brass", "#B08436", .3, .2, metallic=.7), g, 8, 12)
    bar(f"{n}_h", [(-.17, .02, 1.20), (-.13, .02, 1.36), (0, .02, 1.41), (.13, .02, 1.36), (.17, .02, 1.20)], .036, t, g, 12, 24)
    for x in ((0, 1, -1), (0, -1, -1), (0, 0, -1)): grip(g, (0, .02, 1.40), (1, 0, 0), x)
    g["hang"] = 1


@prop
def box(g, n, col="#B98A5A", w=1.15, d=.85, h=.80, title="", picture=None, gift=None, **k):
    """cardboard box; gift="#hex" adds ribbon and bow"""
    m = pmat("kit_box" + col, col, .85, 0, bump=.07, bscale=3); block(f"{n}_b", (w, d, h), (0, 0, h / 2), m, g, .018, 2)
    if gift:
        r = pmat("kit_ribbon" + gift, gift, .4, .2); block(f"{n}_r1", (.15, d + .02, h + .02), (0, 0, h / 2), r, g, .006); block(f"{n}_r2", (w + .024, .15, h + .024), (0, 0, h / 2), r, g, .006); [FS.ring(f"{n}_bw{s}", .15, .038, r, g, (s * .15, 0, h + .10), "Y", sx=1.15, sz=.62) for s in (-1, 1)]; E.sphere(f"{n}_kn", .062, (0, 0, h + .05), r, g)
    else: block(f"{n}_tp", (w + .008, .16, h + .008), (0, 0, h / 2), pmat("kit_tape", "#C9A66E", .4, .1), g, .004)
    if title or picture: c = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)); sheet(f"{n}_t", w * .62, h * .34, pic(picture or draw("sign", w * .62, h * .34, title=title, bg=c, fg=(66, 36, 20), border=False)), g, .003, n=2, y=-d / 2 - .018, z0=h * .5)
    for sx in (-1, 1): grip(g, (sx * w / 2, -.04, h * .45), (0, 0, 1), (-sx, 0, 0), "palm", d / 2); grip(g, (sx * w * .27, 0, 0), (1, 0, 0), (0, 0, 1), "palm", d / 2); grip(g, (sx * w / 2, 0, h * .3), (0, 1, 0), (-sx, 0, 0), "palm", d / 2)


def _pencil_tip(g, n, r=.036, z0=.0, z1=.16, lead=.30, k=6):
    """sharpened end as closed cones without any bevel: k-sided at the body, one single point at the tip"""
    for nm, a, b, m in (("wood", lead, 1.0, pmat("kit_pencilwood", "#D9B07C", .7, 0)), ("lead", 0, lead, pmat("kit_lead", "#2B2A2C", .45, .2))):
        N = 24; C = lambda t: [(r * t * math.cos(6.28318 * i / N), r * t * math.sin(6.28318 * i / N), z0 + (z1 - z0) * t) for i in range(N)]; V = C(b) + (C(a) if a else [(0, 0, z0)]); F = [tuple(range(N))]
        F += [(i, (i + 1) % N, N + (i + 1) % N, N + i)[::-1] for i in range(N)] + [tuple(range(N, 2 * N))[::-1]] if a else [(N, (i + 1) % N, i) for i in range(N)]
        me = bpy.data.meshes.new(f"{n}_{nm}"); me.from_pydata(V, [], F); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(me.name, me); bpy.context.collection.objects.link(o); o.parent = g


@prop
def pen(g, n, col="#24508E", kind="pen", **k):
    """tip at the origin, body up. kind = pen | pencil"""
    if kind == "pencil": _pencil_tip(g, n); lathe(f"{n}_s", [(0, .15), (.036, .16), (.036, .92), (.034, .94), (0, .94)], pmat("kit_pencil", "#D99A22", .4, .15), g, n=6); lathe(f"{n}_e", [(.037, .94), (.037, 1.0), (.033, 1.06), (0, 1.07)], pmat("kit_eraser", "#D07A72", .8, 0), g, n=16)
    else: lathe(f"{n}_t", [(0, 0), (.010, .01), (.026, .12)], pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, n=16); lathe(f"{n}_b", [(.026, .12), (.038, .20), (.040, .80), (.034, .90), (0, .91)], pmat("kit_pen" + col, col, .3, .3), g, n=20); block(f"{n}_c", (.018, .02, .30), (0, -.050, .72), pmat("kit_steel", "#B9BBC0", .25, .2, metallic=.8), g, .006)
    L = 1.30 if kind == "pencil" else 1.45
    for o in g.children: o.scale.z *= L; o.location.z *= L      # long enough to show on both sides of a hand
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (.7, .7, 0), (-.7, .7, 0), (.7, -.7, 0), (-.7, -.7, 0)): [grip(g, (0, 0, z), (0, 0, 1), d) for z in (.64, .84)]


@prop
def paper_ball(g, n, r=.16, seed=0, **k):
    me = bpy.data.meshes.new(n); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=r); rs = random.Random(seed); pl = [(Vector((rs.gauss(0, 1), rs.gauss(0, 1), rs.gauss(0, 1))).normalized(), rs.uniform(.74, .95) * r) for _ in range(46)]
    for v in bm.verts:
        for q, d in pl:
            e = v.co.dot(q) - d
            if e > 0: v.co -= q * e * 1.45
    bm.to_mesh(me); bm.free(); _finish(f"{n}_b", me, pmat("kit_paperball", "#EFE8D8", .85, 0), g, (0, 0, r * .8), smooth=False); body_grips(g, r * .85, r * .8)


# ------------------------------------------------------------------ air
@prop
def confetti(g, n, t=1.0, count=90, w=6.0, h=4.6, d=2.6, seed=1, cols=("#C8322A", "#E9B23C", "#F2EBDD", "#3E8E86", "#2F66C4"), **k):
    """falling paper at time t seconds (same seed = same pieces, so call confetti_at(g, t) or key t); origin = floor point under the cloud"""
    B = ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)); rs = random.Random(seed); g["count"] = count; g["h"] = h
    for i in range(count):
        a, b = rs.uniform(.09, .17), rs.uniform(.06, .11); me = bpy.data.meshes.new(f"{n}_{i}"); me.from_pydata([(x * a * 2 / 2, y * b, .018 * math.cos(x * 3.1)) for y in (-.5, .5) for x in (-.5, -.17, .17, .5)], [], [(j, j + 1, j + 5, j + 4) for j in range(3)]); me.update(); c = cols[i % len(cols)]; o = _finish(f"{n}_{i}", me, pmat("kit_conf" + c, c, .6, .05), g); o["c"] = [rs.uniform(-w / 2, w / 2), rs.uniform(-d / 2, d / 2), rs.uniform(0, h * 1.6), rs.uniform(.9, 1.7), rs.uniform(1.5, 5), rs.uniform(0, 6.28), rs.uniform(-4, 4)]
    confetti_at(g, t)


def confetti_at(g, t):
    for o in g.children:
        if "c" in o: x, y, z, v, w, p, q = o["c"]; o.location = (x + .22 * math.sin(w * t * .7 + p), y + .15 * math.cos(w * t * .6 + p), max(.01, g["h"] + z * .75 - v * t * 1.6 - 1.0)); o.rotation_euler = (p + w * t, p * 1.7 + q * t, p * 2.3 + q * .6 * t)


@prop
def steam(g, n, w=1.0, h=1.1, a=.16, face=0, **k):
    key = "steam" + ("" if a == .16 else str(a)); old = FS._M.pop("steam", None)      # one material per strength
    if key in FS._M: FS._M["steam"] = FS._M[key]
    o = PA.steam(f"{n}_s", (0, 0, 0), w, h, face, a); o.parent = g; FS._M[key] = FS._M["steam"]
    if a != .16: FS._M.pop("steam"); FS._M.update({"steam": old} if old else {})


@prop
def stream(g, n, top=(0, 0, 1), bottom=(0, 0, 0), r=.045, **k): PA.stream(f"{n}_s", top, bottom, g, r)


import numpy as np
import props_day      # registers the everyday props
from props_day import squash, squash_key, timer_set, clock_set, drips

import props_desk     # study, counter and phone props
from props_desk import ink_set, ink_key, ink_pos, receipt_set, receipt_key, cord, marker_text, verify_math


def lay(o, at, turn=0):
    """lay a pen or pencil flat: at = world point of its middle (z = its axis), turn = direction of the tip, degrees"""
    o.parent = None; o.rotation_euler = (rad(90), 0, rad(turn)); o.location = (0, 0, 0); bpy.context.view_layer.update(); P = np.concatenate([np.array([o_.matrix_world @ v.co for v in o_.data.vertices]) for o_ in o.children_recursive if o_.type == "MESH"]); c = (P.min(0) + P.max(0)) / 2; o.location = Vector(at) - Vector(c.tolist()); bpy.context.view_layer.update(); return o
