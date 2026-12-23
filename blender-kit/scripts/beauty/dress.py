"""dress.py - small things that tell the story, added to a finished scene: a cup of tea and stickers on the laptop lid (booth), order slips, a frame, soap and a lamp (kitchen). Nothing here touches a figure; every new thing is tested against the figures' boxes on every 4th frame."""
import os, math
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); V = lambda *a: Vector(a)
def hexc(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5))
def mat(name, col=None, rough=.4, coat=.2, img=None, emit=0., metallic=0.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Metallic"].default_value = metallic
    if img:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); t.interpolation = "Cubic"; t.extension = "CLIP"; t.image.pack(); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); m.node_tree.links.new(t.outputs[1], b.inputs["Alpha"])
    else: b.inputs["Base Color"].default_value = (*hexc(col), 1)
    if emit: b.inputs["Emission Color"].default_value = (*hexc(col), 1); b.inputs["Emission Strength"].default_value = emit; m.cycles.emission_sampling = "NONE"
    return m
def obj(name, vs, fs, m, uv=None, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); me.materials.append(m); [setattr(p, "use_smooth", smooth) for p in me.polygons]
    if uv:
        u = me.uv_layers.new(name="UVMap").data
        for l in me.loops: u[l.index].uv = uv[l.vertex_index]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def lathe(name, prof, m, loc, n=48):
    vs = [V(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in prof for j in range(n)]; k = len(prof); fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]; o = obj(name, vs, fs, m, smooth=True); o.location = loc; return o
def boxy(name, size, loc, m):
    x, y, z = (q / 2 for q in size); vs = [V(a * x, b * y, c * z) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]; o = obj(name, vs, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m); o.location = loc; bv = o.modifiers.new("b", "BEVEL"); bv.width = .02; bv.segments = 3; return o
def font(n):
    for p in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()


# ------------------------------------------------------------------ pictures (drawn here, four times too big, then reduced)
def sticker(kind):
    p = f"{H}/tex/sticker_{kind}.png"; S = 1024; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); W = (250, 247, 240, 255); K = (38, 30, 30, 255)
    if kind == "bao":
        d.ellipse((60, 150, 964, 930), fill=W); d.ellipse((110, 200, 914, 880), fill=(244, 226, 196, 255)); [d.arc((512 - q, 170, 512 + q, 620), 180, 360, fill=(205, 170, 126, 255), width=16) for q in (70, 180, 300)]; d.ellipse((452, 150, 572, 250), fill=(244, 226, 196, 255), outline=(205, 170, 126, 255), width=14)
        [d.ellipse((x - 38, 560, x + 38, 650), fill=K) for x in (370, 654)]; d.arc((440, 590, 584, 720), 20, 160, fill=K, width=20); [d.ellipse((x - 60, 670, x + 60, 740), fill=(240, 160, 140, 255)) for x in (280, 744)]
    if kind == "boba":
        d.rounded_rectangle((250, 120, 774, 1000), 90, fill=W); d.polygon([(320, 330), (704, 330), (650, 940), (374, 940)], fill=(214, 160, 110, 255)); d.rounded_rectangle((290, 270, 734, 345), 30, fill=(200, 60, 44, 255)); d.line((560, 280, 640, 60), fill=(200, 60, 44, 255), width=44); [d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=K) for x, y in ((430, 880), (512, 895), (595, 880), (470, 805), (556, 808))]
    if kind == "odds": d.rounded_rectangle((20, 250, 1004, 774), 120, fill=W); d.rounded_rectangle((56, 286, 968, 738), 92, fill=(22, 44, 104, 255)); d.text((512, 512), "0.5%", font=font(330), fill=(255, 214, 92, 255), anchor="mm")
    if kind == "star":
        q = lambda r0, r1: [(512 + (r0 if i % 2 == 0 else r1) * math.sin(math.pi * i / 5), 530 - (r0 if i % 2 == 0 else r1) * math.cos(math.pi * i / 5)) for i in range(10)]; d.polygon(q(480, 235), fill=W); d.polygon(q(400, 185), fill=(248, 190, 50, 255))
    im.resize((384, 384), Image.LANCZOS).save(p); return p
def slip(i):
    p = f"{H}/tex/slip_{i}.png"; import random; R = random.Random(i); im = Image.new("RGB", (480, 760), (246, 240, 222) if i % 3 else (250, 222, 130)); d = ImageDraw.Draw(im); d.text((240, 70), f"TABLE {(4, 7, 2, 9, 4, 11)[i % 6]}", font=font(74), fill=(40, 34, 34), anchor="mm")
    for k in range(6): y = 170 + k * 84; d.rounded_rectangle((50, y, 50 + R.randint(180, 330), y + 26), 12, fill=(80, 70, 68)); d.rounded_rectangle((390, y, 430, y + 26), 12, fill=(176, 50, 38))
    im.resize((240, 380), Image.LANCZOS).save(p); return p
def award():
    """frame in the kitchen: twelve months, the same boy twelve times"""
    p = f"{H}/tex/award.png"; im = Image.new("RGB", (1200, 900), (244, 234, 206)); d = ImageDraw.Draw(im); d.rectangle((30, 30, 1170, 870), outline=(150, 40, 30), width=12); d.text((600, 120), "EMPLOYEE", font=font(130), fill=(150, 40, 30), anchor="mm"); d.text((600, 232), "OF THE MONTH", font=font(96), fill=(150, 40, 30), anchor="mm")
    for i in range(12): x, y = 150 + (i % 6) * 180, 420 + (i // 6) * 230; d.rounded_rectangle((x - 62, y - 62, x + 62, y + 66), 18, fill=(240, 184, 142)); d.rounded_rectangle((x - 70, y - 88, x + 70, y - 24), 26, fill=(26, 24, 28)); [d.ellipse((x + q - 9, y - 6, x + q + 9, y + 16), fill=(30, 24, 24)) for q in (-26, 26)]; d.line((x - 16, y + 38, x + 16, y + 38), fill=(30, 24, 24), width=6)
    im.resize((800, 600), Image.LANCZOS).save(p); return p


def quad(name, w, h, m, parent=None, back=False):
    x = -w / 2 if not back else w / 2; return obj(name, [V(x, 0, 0), V(-x, 0, 0), V(-x, 0, h), V(x, 0, h)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=parent)
TEA = (-1.05, -1.12)      # the cup stands here in every booth shot
def boxes_of(s, step=4):
    """the figures' part boxes over time: [(low, high)] with the frame"""
    out = []; dg = bpy.context.evaluated_depsgraph_get()
    for f in range(1, s.N + 1, step):
        s.sc.frame_set(f)
        for r in s.figs:
            for o in r.children_recursive:
                if o.type == "MESH" and not o.hide_render: b = [o.matrix_world @ Vector(c) for c in o.bound_box]; out.append((V(*[min(q[i] for q in b) for i in range(3)]), V(*[max(q[i] for q in b) for i in range(3)])))
    s.sc.frame_set(s.N // 2); return out
def free(B, c, r, z0, z1): return not any(lo.x - r < c.x < hi.x + r and lo.y - r < c.y < hi.y + r and lo.z < z1 and hi.z > z0 for lo, hi in B)


def lived_in(s):
    """every laid table further back gets a chopstick holder and a standing menu; all share three meshes"""
    import random; R = random.Random(3); red = mat("li_red", "#8E1F1A", .4, .25); wood = mat("li_wood", "#B98A56", .5, .1); cup = mat("li_cup", "#2F5F5A", .3, .4); gold = mat("li_gold", "#E2B864", .5, .1); n = 0; first = {}
    def put(k, make, loc, rz):
        if k not in first: o = first[k] = make()
        else: o = first[k].copy(); s.sc.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (0, 0, rz); return o
    def sticks():
        vs, fs = [], []
        for i in range(9):
            a, r = i * 2.4, .055 * (i % 3) / 2; x, y = r * math.cos(a), r * math.sin(a); tx, ty = x * 1.7 + .02 * math.sin(i), y * 1.7; b = len(vs); w = .012
            for z, cx, cy in ((.05, x, y), (.56 + .03 * (i % 3), tx, ty)): vs += [V(cx + p * w, cy + q * w, z) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            fs += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]
        return obj("li_sticks", vs, fs, wood)
    for l in [o for o in s.sc.objects if o.type == "EMPTY" and o.parent is None and o.name.startswith("laid")]:
        c = l.matrix_world.translation; k = [q for q in l.children_recursive if q.type == "MESH"]
        if not k or k[0].hide_render: continue
        p = c + V(.02, .36, .0); q = c + V(-.10, -.62, 0); a = R.uniform(-.4, .4)
        put("cup", lambda: lathe("li_holder", [(0, 0), (.085, 0), (.095, .02), (.10, .30), (.085, .30), (.08, .04), (0, .04)], cup, p, 32), p, 0); put("st", sticks, p, a)
        put("me", lambda: obj("li_menu", [V(-.24, -.12, 0), V(.24, -.12, 0), V(.24, 0, .62), V(-.24, 0, .62), V(-.24, .12, 0), V(.24, .12, 0)], [(0, 1, 2, 3), (5, 4, 3, 2)], red), q, a); put("mg", lambda: obj("li_gold", [V(-.13, -.0855, .20), V(.13, -.0855, .20), V(.13, -.0315, .48), V(-.13, -.0315, .48)], [(0, 1, 2, 3)], gold), q, a); n += 1
    return n


def run(s):
    log = []; sc = s.sc; s.tea = None
    if s.kitchen_shot:
        X = -40.
        for i, x in enumerate((-1.15, -.72, -.30, .14, .55)): o = quad(f"slip{i}", .36, .57, mat(f"slip_m{i}", rough=.85, coat=0, img=slip(i))); o.location = (X + x, 2.965 - .004 * i, 4.79 + .03 * math.sin(i * 4.1)); o.rotation_euler = (math.radians(-3), math.radians(2.5 * math.sin(i * 5.3)), 0)
        boxy("slip_rail", (2.4, .07, .07), (X - .3, 2.96, 5.42), mat("slip_steel", "#A3A5A6", .28, .1, metallic=.75)); a = quad("award", .86, .645, mat("award_m", rough=.4, coat=.4, img=award())); a.location = (X + 1.62, 2.93, 4.80); boxy("award_f", (.96, .05, .74), (X + 1.62, 2.965, 5.12), mat("award_w", "#3D2012", .4, .25)); log += ["slips", "award"]
        B = boxes_of(s); c = V(X - 1.62, -.70, 2.16)
        if free(B, c, .16, 2.1, 2.9): lathe("soap", [(0, 0), (.12, 0), (.13, .03), (.13, .36), (.10, .44), (.045, .47), (.045, .53), (.06, .53), (.06, .60), (0, .60)], mat("soap_m", "#5FAE3C", .22, .5), c); log.append("soap")
        l = V(X - 1.05, 1.5, 5.72); lathe("k_shade", [(.07, .40), (.10, .36), (.20, .30), (.46, .06), (.50, 0), (.47, .01), (.18, .27), (.06, .34)], mat("k_shade_m", "#1E4A3C", .28, .5), l); lathe("k_bulb", [(0, -.02), (.10, .01), (.15, .10), (.11, .20), (0, .25)], mat("k_bulb_m", "#FFD9A0", .5, 0, emit=2.2), l); boxy("k_cord", (.025, .025, 1.0), l + V(0, 0, .88), mat("k_cord_m", "#1C1512", .6, 0)); log.append("lamp")
        import beauty as Y; m = Y.glow_mat("lamp_halo", (1., .72, .40), lambda nt: Y.math_(nt, "MULTIPLY", Y.facing(nt, 3.), s.p("halo") * 1.3)); h = Y.camera_only(Y.ball("halo_lamp", 1.05, m)); h.location = l + V(0, 0, .02); return log
    lid = sc.objects.get("essay_laptop0_lid")
    if lid:
        for k, x, z, w, a in (("odds", .42, .60, .44, -7), ("bao", -.42, .52, .36, 9), ("boba", -.10, .18, .32, -10), ("star", .30, .20, .20, 14)): o = quad("sticker_" + k, w, w, mat("sticker_" + k, rough=.35, coat=.35, img=sticker(k)), lid, back=True); o.location = (x, .0375, z); o.rotation_euler.y = math.radians(a); o.visible_shadow = False
        log.append("stickers")
    else: log.append(f"{lived_in(s)} tables with chopsticks and menu; no laptop, so no cup"); return log
    # tea from the next table, on the free part of the hero table, where no arm ever comes
    t = sc.objects["table_hero_top"]; b = [t.matrix_world @ Vector(c) for c in t.bound_box]; lo, hi = (V(*[f(q[i] for q in b) for i in range(3)]) for f in (min, max)); B = boxes_of(s); lb = [o.matrix_world @ Vector(c) for o in s.sc.objects if o.name.startswith("essay_laptop0") and o.type == "MESH" for c in o.bound_box]; B.append((V(*[min(q[i] for q in lb) for i in range(3)]), V(*[max(q[i] for q in lb) for i in range(3)]))); best = None; import beauty as Y
    c = V(*TEA, hi.z); best = (0, c)
    if not free(B, c, .17, hi.z - .05, hi.z + .55): log.append("TEA TOUCHES SOMETHING")
    src = [o for o in sc.objects if o.name.startswith("laid_cup0")]; log.append(f"{lived_in(s)} tables with chopsticks and menu")
    if best and src:
        root = next((o for o in src if o.parent not in src), src[0]); m0 = root.matrix_world.copy(); new = {}
        for o in src: n = o.copy(); n.name = "tea_" + o.name; sc.collection.objects.link(n); n.hide_render = n.hide_viewport = False; new[o] = n
        for o, n in new.items(): n.parent = new.get(o.parent); n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        r = new[root]; r.parent = None; r.matrix_world = __import__("mathutils").Matrix.Translation(best[1] - m0.translation + V(0, 0, .002)) @ m0; bpy.context.view_layer.update(); s.tea = best[1]; log.append(f"tea at {[round(x, 2) for x in s.tea]}")
    else: log.append(f"no free place for tea ({bool(best)}, {len(src)})")
    return log
