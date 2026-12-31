"""places_ep5.py - the PLACES and PROPS of Episode 5 "County Booth Four". Uses the approved kit and places_ep4 (read only), changes neither.
Import after set_kit, props_kit and places_ep4 are importable (see stage.py).

    import places_ep5 as P5
    S = P5.booking()        B = P5.mugboard(); P5.flash_at(S, t)                                        clip 1
    S = P5.arrest()         P5.car_door(S, deg); P5.police_at(S, t); P5.police_key(S, f0, f1)           clip 2a   (builds the restaurant front of Episode 4)
    S = P5.cell()           P5.cell_door(S, 0..1); P5.rattle(S, phase, amount); D = P5.flashcards()     clip 2b, 3
    S = P5.interrogation()  P5.lamp_swing(S, deg); P5.mugshot_print(); P5.rec_letter()                  clip 4
    S = P5.lobby()          P5.doors_open(S, 0..1); P5.review_phone()                                   clip 5, 6
    C = P5.cuffs(); P5.cuffs_on(C, figure); P5.cuffs_open(C, "R", 0..1)                                 clips 1-5
    P5.booth4_mugshot(S4, print, t)                                                                     clip 7 (S4 = the kit's restaurant)
    P5.shoot(S, cam, tgt, "camera name", heads=[...])     sets camera, focus and the light on people, hides the walls the camera looks through

S["marks"][name] = dict(pos, rot, seated, seat, table) for act_kit.place;  S["cams"][name] = dict(eye, at, lens, ...).
World units as in set_kit: floor z 0, rot 0 faces -Y (towards the usual camera), Leo is 4.9 high and 3.2 wide with his arms, a seat is 1.3 high. Every *_at / *_open function only sets a state."""
import hashlib, math, os, random
import bpy
from mathutils import Vector, Matrix
import brick_engine as E, figure_sculpt as FS, room as R, props_a as PA, props_kit as K, set_kit as SK, places_ep4 as PL
from brick_engine import empty, hexc
from figure_sculpt import pmat, block, stroke
rad = math.radians; HERE = os.path.dirname(os.path.abspath(__file__)); TX = os.path.join(HERE, "tex"); os.makedirs(TX, exist_ok=True); PL.TX = TX
V = lambda *a: Vector(a); quad, lamp, glow, mk = PL.quad, PL.lamp, PL.glow, PL.mk
FONT = "C:/Windows/Fonts/"
SK.MOOD.update(      # only new names; the kit's own moods stay as they are. rig = key, fill, rim, tint of the light on people
    booking=dict(SK.MOOD["evening"], rig=(375, 410, 230, (1, .98, .95)), world=(.60, .52, .46), amb=.34),
    arrest=dict(SK.MOOD["evening"], rig=(330, 330, 380, (1, .96, .92)), world=(.20, .26, .48), amb=.42),
    cell=dict(SK.MOOD["evening"], rig=(235, 250, 240, (1, .96, .90)), world=(.56, .55, .58), amb=.42),
    interro=dict(SK.MOOD["evening"], rig=(190, 190, 230, (1, .95, .87)), world=(.50, .50, .52), amb=.40),
    lobby=dict(SK.MOOD["evening"], rig=(270, 310, 240, (1, .97, .92)), world=(.62, .54, .46), amb=.36))


# ---------------------------------------------------------------- pictures with text
def _font(n, s): from PIL import ImageFont; return ImageFont.truetype(FONT + n, int(s))
def art(name, w, h, fn, *key, px=1400):
    """draw a picture of w x h units once: fn(draw, W, H, image). Returns its path"""
    from PIL import Image, ImageDraw
    p = os.path.join(TX, f"{name}_{hashlib.md5(repr((w, h, key, px, fn.__code__.co_code, fn.__code__.co_consts)).encode()).hexdigest()[:8]}.png")
    if not os.path.exists(p): s = px / max(w, h); W, H = int(w * s), int(h * s); im = Image.new("RGB", (W, H), (255, 255, 255)); fn(ImageDraw.Draw(im), W, H, im); im.save(p)
    return p


def _fit(d, t, f, w, h):
    s = int(h * 1.6)
    while s > 8:
        F = _font(f, s); b = d.textbbox((0, 0), t, font=F)
        if b[2] - b[0] <= w and b[3] - b[1] <= h: return F
        s -= 2


def _mid(d, x, y, t, F, col): b = d.textbbox((0, 0), t, font=F); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=F, fill=col)
def _pic(path, e=0.0, rough=.6, coat=.05): return FS.imgmat(f"p5_{os.path.basename(path)}_{e}", path, rough, False, coat, e)


# ---------------------------------------------------------------- materials and small builders
def _printed(path, col="#23211F"):
    """black words of a picture as ink on whatever lies behind it: white paper is see-through"""
    n = "p5_ink_" + os.path.basename(path); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = (*hexc(col)[:3], 1); b.inputs["Roughness"].default_value = .6
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); q = N.new("ShaderNodeInvert"); L.new(t.outputs["Color"], q.inputs["Color"]); L.new(q.outputs["Color"], b.inputs["Alpha"]); return m


def steel(): return pmat("p5_steel", "#8F969C", .34, .12, metallic=.75, mottle=.05)
def iron(): return pmat("p5_iron", "#5B636B", .42, .18, metallic=.45, mottle=.06)
def chrome(): return pmat("p5_chrome", "#C3C8CC", .20, .2, metallic=.85)
def black(): return pmat("p5_black", "#1B1C20", .5, .15)
def paint(name, col, rough=.72): return pmat("p5_" + name, col, rough, .05, bump=.10, bscale=9, mottle=.07)
def blocks(name, a, b, line, size=(1.55, .78)): return R.grid_mat("p5_" + name, a, b, size, .035, line, "brick", .82, .03, (0, 2))


def _wall(S, k, L, h, low, up, rail, holes, trim):
    """one wall in its own space: x along the wall, room on its -y side. holes = [(x0, x1, z0, z1)]"""
    g = S["walls"][k]["g"]
    for z0, z1, m in ((0, rail, low), (rail, h, up)):
        H = [(a, b, max(c, z0), min(d, z1)) for a, b, c, d in holes if d > z0 and c < z1]; PL.holed(f"p5_wall_{k}", 0, L, z0, z1, H, 0, m, g)
    def runs(z):
        x = 0; out = []
        for a, b, c, d in sorted(holes):
            if c <= z <= d: out.append((x, a)); x = b
        return out + [(x, L)]
    for z, hh, dd, m in ((rail, .16, .14, trim), (.17, .34, .12, trim)):
        for a, b in runs(z):
            if b - a > .05: block(f"p5_rail_{k}", (b - a, dd, hh), ((a + b) / 2, -dd / 2, z), m, g, .03)


def shell(mood, x0, x1, y0, y1, h, low, up, rail, floor, ceil="#8E8A84", trim=None, holes={}, skip="", ext=0.0):
    """floor, ceiling and four walls (n e s w) of a plain room. Returns S. Walls throw no shadow, so the light on faces may stand outside"""
    S = dict(mood=mood, marks={}, cams={}, spots={}, walls={}, hide=[], lanterns={}, shell=[], groups={}, size=(x0, x1, y0, y1, h)); trim = trim or paint("trim", "#5D6064", .5)
    for k, (o, r, L, n) in dict(n=((x0, y1), 0, x1 - x0, (0, -1)), e=((x1, y1), -90, y1 - y0, (-1, 0)), s=((x1, y0), 180, x1 - x0, (0, 1)), w=((x0, y0), 90, y1 - y0, (1, 0))).items():
        g = empty(f"p5_{k}", (*o, 0)); g.rotation_euler.z = rad(r); S["walls"][k] = dict(g=g, a=V(*o, 0), inn=V(*n, 0), len=L)
        if k not in skip: _wall(S, k, L, h, low, up, rail, holes.get(k, []), trim)
    S["shell"] += [block("p5_floor", (x1 - x0 + 2 * ext, y1 - y0 + ext + 10, .3), ((x0 + x1) / 2, (y0 + y1 + ext - 10) / 2, -.15), floor, None, 0), block("p5_ceil", (x1 - x0 + .1, y1 - y0 + 10, .3), ((x0 + x1) / 2, (y0 + y1 - 10) / 2, h + .15), paint("ceil" + ceil, ceil, .85), None, 0)]
    return S


def finish(S):
    """last step of every room"""
    bpy.context.view_layer.update()
    for W in S["walls"].values():
        for o in W["g"].children_recursive: o.visible_shadow = False
    no_ceiling(S, [o for o in bpy.data.objects if o.type == "LIGHT" and "wash" in o.name])
    bpy.context.scene.cycles.caustics_reflective = False      # no light spots thrown by mirror and steel
    S["shell"][1].visible_shadow = False; b = bpy.context.scene.world.node_tree.nodes["Background"]; M = SK.MOOD[S["mood"]]; b.inputs[0].default_value = (*M["world"], 1); b.inputs[1].default_value = M["amb"]
    for m in FS._M.values():
        if m.name.startswith(("pp_", "p5_", "kit_")): m.cycles.emission_sampling = "NONE"
    return S


def no_ceiling(S, lights):
    """these lamps do not touch the ceiling (a tilted square lamp close to it draws a hard bright corner there)"""
    col = bpy.data.collections.get("p5_noceil") or bpy.data.collections.new("p5_noceil"); c = S["shell"][1]
    if c.name not in col.objects: col.objects.link(c)
    for q in col.collection_objects: q.light_linking.link_state = "EXCLUDE"
    for o in lights: o.light_linking.receiver_collection = col


def on_wall(S, k, x, y, z):
    """an empty on a wall: x from the wall's left end as seen from the room, y = distance into the room"""
    return empty(f"p5_on_{k}", (x, -y, z), S["walls"][k]["g"])


def shoot(S, cam, tgt, name, heads=None, fo=None, light=True, **over):
    """camera S["cams"][name] with focus, hidden walls and light on people. heads = world points of the faces (the first one is in focus). over = other values for this shot (eye, at, lens, key, fill, rim, side, fst, focus)"""
    c = {**S["cams"][name], **over}; eye, at = V(*c["eye"]), V(*c["at"]); cam.location = eye; tgt.location = at; cam.data.lens = c["lens"]; cam.data.shift_y = 0; cam.data.clip_end = 2000; h = [Vector(p) for p in heads or [c.get("focus", at)]]; mid = sum(h, V(0, 0, 0)) / len(h)
    if fo is None: fo = bpy.data.objects.get("p5_focus") or bpy.data.objects.new("p5_focus", None); fo.name in bpy.context.scene.collection.objects or bpy.context.scene.collection.objects.link(fo)
    fo.location = c.get("focus", h[0]); d = cam.data.dof; d.use_dof = True; d.focus_object = fo; d.aperture_fstop = c.get("fst", 2.8); out = []
    for k, W in S["walls"].items():
        if isinstance(W, dict) and (eye - W["a"]).dot(W["inn"]) < .35: out.append(W["g"])
    if eye.z > S["size"][4] - .1: out.append(S["shell"][1])
    out += [S["groups"][q] for q in c.get("hide", ())]
    for g in out:
        for o in [g, *g.children_recursive]:
            if o.type != "LIGHT": o.visible_camera = False
    L = SK.light(S, eye, mid, key=c.get("key"), fill=c.get("fill"), rim=c.get("rim"), side=c.get("side", -1), key_off=c.get("key_off", 3.5)) if light else []
    if L: L[2].data.spread = rad(95)      # the rim lamp hangs close to back wall and ceiling: keep its edge off them
    if S["shell"]: no_ceiling(S, L[2:3])
    S["people_light"] = L; return dict(hidden=[g.name for g in out], light=L, mid=mid)


# ---------------------------------------------------------------- clip 1: booking
FT = .865      # one foot on the height wall: Leo's hair ends at 5'8"
def booking():
    """the wall with height lines. Marks: mug (Leo faces the camera), mug_side (profile). Cams: hook (extreme close-up, face + board), wide"""
    S = shell("booking", -5, 5, -7, 0, 8.4, paint("book_low", "#A79E90"), paint("book_up", "#B4AB9C"), .5, R.grid_mat("p5_lino", "#6E6860", "#625C55", 1.5, .03, "#4C4742", True, .55, .15), trim=paint("book_trim", "#5E4A3C", .5)); g = S["walls"]["n"]["g"]; ink = pmat("p5_ink", "#23211F", .6, .05)
    for i in range(6, 16):      # every half foot from 3'0" to 7'6"
        z = i / 2 * FT; full = i % 2 == 0; block("p5_hl", (10, .012, .040 if full else .018), (5, -.008, z), ink, g, 0); t = f"{i // 2}'{0 if full else 6}\""
        def pic_(d, W, H, im, t=t, full=full): d.rectangle([0, 0, W, H], fill=(255, 255, 255)); _mid(d, W / 2, H / 2, t, _font("bahnschrift.ttf", H * .80), (0, 0, 0))
        k = 1 if full else .74; m = _printed(art("height2", 1.0, .46, pic_, t, px=700))
        for x in (-3.75, -1.18, 1.18, 3.75): quad("p5_hn", .62 * k, .285 * k, (5 + x, -.012, z + .19 * k + .03), m, g)
    lamp("p5_book_top", "AREA", (0, -3.2, 8.1), 130, (1, .90, .78), 3.2, (0, -1, 2)); lamp("p5_book_wash", "AREA", (0, -4.6, 7.6), 55, (1, .92, .84), 2.4, (0, 0, 4.4))
    f = S["flash"] = lamp("p5_flash", "AREA", (.9, -9.6, 5.3), 0, (.93, .97, 1.0), .7, (0, -1.4, 3.2)); S["flash_peak"] = 620
    mk(S, "mug", 0, -1.45, 0); mk(S, "mug_side", 0, -1.45, 90)
    S["cams"].update(hook=dict(eye=(.12, -8.7, 3.62), at=(0, -1.6, 3.36), lens=56, fst=2.2), wide=dict(eye=(.3, -10.5, 3.9), at=(0, -1, 3.35), lens=38, fst=4), print=dict(eye=(0, -9.6, 3.7), at=(0, -1.6, 3.42), lens=62, fst=8))
    return finish(S)


def flash_at(S, t):
    """one camera flash: t = seconds since the shutter (t < 0 = dark). Full for one frame, gone after about a third of a second. Use it ONCE per second at most"""
    S["flash"].data.energy = 0 if t < 0 else S["flash_peak"] * math.exp(-max(0, t - .02) / .075)


def flash_key(S, f0, shot, f1, fps=24):
    for f in range(f0, f1 + 1): flash_at(S, (f - shot) / fps); S["flash"].data.keyframe_insert("energy", frame=f)


def mugboard(name="mugboard", text="YALE '31?", w=1.62, h=.86, parent=None):
    """black letter board. Origin = middle of the lower edge, front -Y; both hands find its sides (act_kit pose "show", hand="both")"""
    g = empty(name, (0, 0, 0), parent); g["w"], g["h"] = w, h; fr = pmat("p5_board_frame", "#3A2A20", .45, .2); b = .06
    def f(d, W, H, im):
        d.rectangle([0, 0, W, H], fill=(20, 20, 23)); [d.line([(0, y), (W, y)], fill=(33, 33, 37), width=3) for y in range(0, H, max(8, H // 26))]; F = _fit(d, text, "bahnschrift.ttf", W * .86, H * .56); _mid(d, W / 2, H / 2, text, F, (244, 240, 228))
    block(f"{name}_b", (w, .09, h), (0, 0, h / 2), black(), g, .02); quad(f"{name}_i", w - 2 * b, h - 2 * b, (0, -.049, h / 2), _pic(art("mugboard", w - 2 * b, h - 2 * b, f, text), .10, .8), g)
    for x, z, a, c in ((0, b / 2, w, b), (0, h - b / 2, w, b), (-w / 2 + b / 2, h / 2, b, h), (w / 2 - b / 2, h / 2, b, h)): block(f"{name}_f", (a, .13, c), (x, -.005, z), fr, g, .022)
    K.side_grips(g, w, h, .06); return g


# ---------------------------------------------------------------- handcuffs
def cuffs(name="cuffs", r=.33, links=18, parent=None):
    """toy handcuffs: two rings with a hinged jaw and lock, and a chain. cuffs_at places them, cuffs_on puts them on a figure"""
    C = dict(name=name, r=r, ring={}, jaw={}, obj=empty(name, (0, 0, 0), parent), links=[]); m = chrome(); t = .042
    for s in "RL":
        g = C["ring"][s] = empty(f"{name}_{s}", (0, 0, 0), C["obj"]); arc = lambda a, b, n=30: [(r * math.cos(rad(a + (b - a) * i / n)), r * math.sin(rad(a + (b - a) * i / n)), 0) for i in range(n + 1)]
        stroke(f"{name}_{s}_fix", arc(-8, 172), t, m, g); j = C["jaw"][s] = empty(f"{name}_{s}_jaw", (-r, 0, 0), g); stroke(f"{name}_{s}_jawm", [(x + r, y, z) for x, y, z in arc(180, 350)], t * .92, m, j)
        block(f"{name}_{s}_lock", (.17, .19, .13), (r + .02, .0, 0), m, g, .035); E.cyl(f"{name}_{s}_hinge", .058, .13, (-r, 0, 0), m, g, seg=20, bevel=.012); E.cyl(f"{name}_{s}_key", .022, .012, (r + .03, 0, .068), black(), g, seg=14)
        E.cyl(f"{name}_{s}_eye", .03, .07, (r + .12, 0, 0), m, g, rot=(0, rad(90), 0), seg=14)
    a, b = .080, .042
    for i in range(links):
        P = [(a * math.cos(q) + (.035 if math.cos(q) > 0 else -.035), b * math.sin(q), 0) for q in [2 * math.pi * k / 24 for k in range(24)]]; C["links"].append(stroke(f"{name}_k{i}", P, .019, m, C["obj"], True))
    cuffs_at(C, Matrix.Translation((-.62, 0, 0)), Matrix.Translation((.62, 0, 0)) @ Matrix.Rotation(math.pi, 4, "Z"), .10); return C


def cuffs_at(C, MR, ML, sag=.25, floor=None):
    """MR, ML = world matrices of the two rings: z = through the hole, +x = side of the lock and chain. sag = how deep the chain hangs. floor = height of a table under it"""
    C["obj"].matrix_world = Matrix(); P = []
    for s, M_ in (("R", MR), ("L", ML)): C["ring"][s].matrix_world = M_; P.append(M_ @ V(C["r"] + .155, 0, 0))
    a, b = P; q = lambda t: a.lerp(b, t) + V(0, 0, -4 * sag * t * (1 - t)); D = [q(i / 60) for i in range(61)]; S_ = [0]
    for u, v in zip(D, D[1:]): S_.append(S_[-1] + (v - u).length)
    L = S_[-1]; n = max(3, min(len(C["links"]), round(L / .17))); k = L / n / .17      # as many links as the distance needs
    def at(x): i = max(0, min(59, next((j for j in range(60) if S_[j + 1] >= x), 59))); return D[i].lerp(D[i + 1], (x - S_[i]) / max(1e-6, S_[i + 1] - S_[i]))
    for i, o in enumerate(C["links"]):
        o.hide_render = i >= n
        if i >= n: continue
        p, u, v = at(L * (i + .5) / n), at(L * i / n), at(L * (i + 1) / n); x = (v - u).normalized(); z = x.cross(V(0, 1, .01)).normalized(); y = z.cross(x)
        if floor is not None: p.z = max(p.z, floor + .03)
        o.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(rad(90 * (i % 2)), 4, "X") @ Matrix.Diagonal((k, min(1.25, k), min(1.25, k), 1))
    C["span"] = L; return L


def cuffs_on(C, f, off=.05, sag=.22, grow=1.0, sides="RL"):
    """rings round both wrists of a figure (pose it first, call again after every pose). off = distance from the sleeve towards the fingers. Returns the length of the chain (natural look up to about 3)"""
    bpy.context.view_layer.update(); H = {s: f.props["hand" + s].matrix_world.copy() for s in "RL"}; M_ = {}
    for s in "RL":
        m = H[s]; z = -(m.to_3x3() @ V(0, 0, 1)).normalized(); to = H["L" if s == "R" else "R"].translation - m.translation; x = (to - z * to.dot(z)); x = x.normalized() if x.length > .05 else (m.to_3x3() @ V(1, 0, 0)).normalized(); y = z.cross(x); M_[s] = Matrix.Translation(m.translation + z * off) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(grow, 4)
    return cuffs_at(C, M_["R"], M_["L"], sag)


def cuffs_open(C, side, t): C["jaw"][side].rotation_euler.z = rad(-95 * max(0, min(1, t)))


# ---------------------------------------------------------------- clip 2a: the police car and the street
def patrol_car(name="p5car", loc=(0, 0, 0), rot=0):
    """the Episode 4 patrol car, big enough to sit in: same paint, word and light bar; hollow cabin, rear bench, both back doors open. nose towards -x, 11.8 long, 5.0 high (6.0 with the lights).
    Returns dict(obj, doors={near, far}, B=beacons, L=lamps). near = the -y side"""
    g = empty(name, loc); g.rotation_euler.z = rad(rot); C = dict(obj=g, doors={}, B={}, L=[])
    wh = pmat("car_white", "#D9D6CE", .28, .5); bk = pmat("car_black", "#2A3140", .24, .6); ty = pmat("car_tyre", "#17171A", .7, .1); hb = pmat("steel", "#9A9B9C", .3, .1, metallic=.8); se = pmat("p5_carseat", "#4B4F59", .62, .12); inn = pmat("p5_carin", "#6B6E75", .7, .08); gl = pmat("p5_carglass", "#6E8CA8", .05, .6); b = gl.node_tree.nodes["Principled BSDF"]; b.inputs["Alpha"].default_value = .20
    B_ = lambda n, s, p, m, bv=.05, sg=4, par=g, **k: block(f"{name}_{n}", s, p, m, par, bv, sg, **k)
    B_("pan", (11.0, 4.0, .30), (0, 0, .42), black(), .05); B_("nose", (3.7, 4.6, 1.75), (-4.05, 0, 1.45), bk, .30, 6); B_("hood", (3.55, 4.2, .34), (-3.95, 0, 2.40), bk, .15, 5); B_("tail", (2.05, 4.6, 1.95), (4.87, 0, 1.55), bk, .30, 6); B_("deck", (1.95, 4.2, .28), (4.85, 0, 2.58), bk, .12, 5)
    B_("bumpf", (.34, 4.5, .45), (-5.92, 0, .85), hb, .12, 5); B_("bumpr", (.34, 4.5, .45), (5.92, 0, .85), hb, .12, 5); B_("grille", (.08, 2.0, .55), (-5.905, 0, 1.55), black(), .03); B_("roof", (6.0, 4.36, .26), (.95, 0, 4.90), wh, .11, 5); B_("lining", (5.6, 4.0, .04), (.95, 0, 4.76), inn, .01)
    for q in (-1, 1):
        y = q * 2.20; B_("sill", (6.2, .26, .42), (.85, y, .66), bk, .06); B_("fdoor", (2.78, .20, 1.95), (-.83, y, 1.70), wh, .07); B_("fdoor_h", (.42, .09, .10), (.18, y + q * .13, 2.30), hb, .03); quad(f"{name}_t{q}", 2.20, .486, (-.88, y + q * .106, 1.66), PL.sign_mat("carword", "POLICE", 760, 168, (217, 214, 206), (22, 28, 48), .12, "arialbd.ttf", False), g, 0 if q < 0 else 180)
        B_("pa", (.20, .18, 2.45), (-1.93, y * .965, 3.70), wh, .05, rot=(0, rad(9), 0)); B_("pb", (.24, .20, 4.0), (.72, y * .98, 2.80), wh, .05); B_("pc", (.34, .20, 2.4), (3.83, y * .97, 3.70), wh, .06); B_("fwin", (2.40, .04, 2.0), (-.66, y * .97, 3.72), gl, .0); B_("mirror", (.16, .44, .34), (-1.75, y + q * .30, 2.95), bk, .07); B_("belt", (2.75, .10, .10), (-.83, y * .985, 2.70), black(), .02)
        # the back door: turns round its front edge
        d = C["doors"]["near" if q < 0 else "far"] = empty(f"{name}_door{'N' if q < 0 else 'F'}", (.90, y, 0), g); d["q"] = q; D = lambda n, s, p, m, bv=.05, **k: block(f"{name}_d{n}{q}", s, p, m, d, bv, **k)
        D("pan", (2.78, .20, 1.95), (1.41, 0, 1.70), wh, .07); D("in", (2.5, .06, 1.6), (1.41, -q * .115, 1.72), inn, .03); D("arm", (1.3, .16, .14), (1.35, -q * .20, 2.05), se, .05); D("h", (.42, .09, .10), (2.42, q * .13, 2.30), hb, .03); D("belt", (2.75, .12, .10), (1.41, 0, 2.70), black(), .02)
        for s_, p_ in (((.16, .15, 2.0), (.10, -q * .05, 3.70)), ((.16, .15, 2.0), (2.72, -q * .05, 3.70)), ((2.78, .15, .15), (1.41, -q * .05, 4.66))): D("fr", s_, p_, wh, .04)
        D("gl", (2.5, .04, 1.9), (1.41, -q * .05, 3.68), gl, 0)
        for x in (-4.1, 4.65): B_("arch", (2.15, .30, 1.15), (x, q * 2.20, .95), black(), .30, 6); E.cyl(f"{name}_w", .92, .62, (x, q * 2.12, .92), ty, g, rot=(rad(90), 0, 0), seg=44, bevel=.10); E.cyl(f"{name}_wh", .50, .66, (x, q * 2.13, .92), hb, g, rot=(rad(90), 0, 0), seg=30, bevel=.05)
        E.cyl(f"{name}_hl", .34, .14, (-5.88, q * 1.62, 1.72), glow("headlamp", "#FFF0CC", 1.6), g, rot=(0, rad(90), 0), seg=28, bevel=.03); B_("tl", (.10, .74, .34), (5.88, q * 1.6, 1.85), glow("taillamp", "#D8241A", .8), .03)
    B_("ws", (.05, 3.9, 2.35), (-2.02, 0, 3.66), gl, 0, rot=(0, rad(9), 0)); B_("rs", (.05, 3.9, 2.0), (3.86, 0, 3.72), gl, 0); B_("dash", (.7, 4.0, .55), (-1.95, 0, 2.45), black(), .12)
    # inside: floor, two front seats, cage, rear bench
    B_("floor", (5.8, 4.0, .06), (.85, 0, .60), pmat("p5_carmat", "#2E3036", .9, .02), .01); B_("bench", (1.75, 3.9, .36), (2.98, 0, .92), se, .14, 5); B_("back", (.42, 3.9, 2.0), (3.72, 0, 2.05), se, .14, 5, rot=(0, rad(6), 0)); C["seat"] = 1.10
    for q in (-1, 1): B_("fs", (1.1, 1.5, .4), (-.35, q * 1.05, 1.15), se, .12, 5); B_("fb", (.36, 1.5, 1.8), (.28, q * 1.05, 2.15), se, .12, 5); B_("fh", (.30, .8, .5), (.34, q * 1.05, 3.35), se, .12, 5)
    c = C["cage"] = empty(f"{name}_cage", (.62, 0, 0), g); [E.cyl(f"{name}_cb", .035, 3.95, (0, 0, z), hb, c, rot=(rad(90), 0, 0), seg=12) for z in (3.0, 3.5, 4.0, 4.5)]; [E.cyl(f"{name}_cv", .035, 2.1, (0, y, 3.7), hb, c, seg=12) for y in (-1.9, -.95, 0, .95, 1.9)]; B_("cp", (.08, 3.9, 2.0), (0, 0, 1.66), black(), .02, par=c)
    # light bar on the roof: the beacons of Episode 4 (same materials), wider
    x = .72; B_("bar", (3.6, 1.0, .16), (x, 0, 5.10), hb, .05); B_("barm", (.22, .90, .72), (x, 0, 5.52), wh, .06)
    for k, q, col in (("red", -1, "#FF1E10"), ("blue", 1, "#1E50FF")): m = pmat("beacon_" + k, col, .2, .5); e = m.node_tree.nodes["Principled BSDF"]; e.inputs["Emission Color"].default_value = hexc(col) + (1,); m.cycles.emission_sampling = "NONE"; B_(k, (1.48, .90, .78), (x + q * .88, 0, 5.56), m, .20, 5); C["B"][k] = e
    lamp(f"{name}_dome", "AREA", (1.6, 0, 4.66), 32, (1, .86, .70), .9, (2.6, 0, 1.5), parent=g); lamp(f"{name}_domeup", "AREA", (1.2, 0, 3.6), 16, (1, .84, .66), 1.6, (1.2, 0, 9), parent=g); return C


def arrest(car_at=(-4.9, -23.75), sign="Golden Lantern"):
    """the street of Episode 4 (restaurant front, night) with the police car at the kerb, nose to the left. Leo stands on the road side of the car.
    Marks: arrest_leo, arrest_door (at the open door), arrest_cop, car_seat (seated inside, faces the nose), car_seat_in (turned to the open door). Cams: shove (wide, from the road), shove_in (out of the car at Leo's face), seat (from the front seat through the cage), lights (roof lights), drive (outside, the closed door)"""
    PL.night_windows(); S4 = SK.restaurant(mood="evening", focus=(-6.7, -9.5), lantern_lights=2); PL.front_door(S4); X = PL.outside(S4, sign)
    x0, y0 = car_at; z0 = -.43; S = dict(mood="arrest", marks={}, cams={}, spots={}, walls={}, groups=dict(post=bpy.data.objects["post3"]), size=(-99, 99, -99, 99, 99), shell=[], rest=S4, out=X); C = S["car"] = patrol_car("p5car", (x0, y0, z0)); P = S["P"] = dict(L=[], B=C["B"], e=1.0)
    for k, q, c in (("red", -1, (1, .05, .03)), ("blue", 1, (.06, .20, 1))):      # same clock as places_ep4.police: PL.police_at / police_key drive these too
        x = x0 + .72 + q * .88; P["L"] += [(k, lamp(f"p5_{k}_road", "POINT", (x, y0 - 1.4, 6.2), 1, c, .35), 800 if k == "red" else 1500), (k, lamp(f"p5_{k}_front", "POINT", (x, y0 + 2.2, 6.0), 1, c, .35), 1100 if k == "red" else 2100), (k, lamp(f"p5_{k}_in", "POINT", (x0 + .2, y0 - 1.2 * q, 4.2), 1, c, .25), 16 if k == "red" else 30)]
    lamp("p5_edge_top", "AREA", (x0 + 1, y0 - 4.5, 9.5), 620, (.74, .84, 1.0), 5, (x0, y0, 3)); lamp("p5_edge_side", "AREA", (x0 - 5, y0 - 9, 5.2), 420, (.86, .90, 1.0), 4, (x0, y0 - 2, 1.6))
    dx = x0 + 2.3; mk(S, "arrest_leo", dx + .55, y0 - 4.1, 212, 0); mk(S, "arrest_door", dx + .10, y0 - 3.35, 180, 0); mk(S, "arrest_cop", dx + 3.0, y0 - 5.1, 246, 0)
    for n in ("arrest_leo", "arrest_door", "arrest_cop"): p = S["marks"][n]["pos"]; S["marks"][n].update(pos=(p[0], p[1], z0), seated=False)
    for n, r, y in (("car_seat", -90, y0 - .55), ("car_seat_in", -40, y0 - .75)): S["marks"][n] = dict(pos=(x0 + 2.75, y, 0), rot=r, seated=True, seat=z0 + C["seat"])
    S["cams"].update(shove=dict(eye=(dx - 1.2, -37.2, 4.5), at=(dx + .75, -23.7, 3.45), lens=25, fst=4, hide=("post",)), shove_in=dict(eye=(x0 + 1.75, y0 + 1.15, 3.55), at=(dx + .15, y0 - 4.3, 3.10), lens=23, key=1000, fill=1130, fst=4, focus=(dx, y0 - 3.6, 3.4)), seat=dict(eye=(x0 - 1.35, y0 + .35, 3.75), at=(x0 + 2.75, y0 - .55, 2.95), lens=28, fst=4, key=205, fill=205),
        lights=dict(eye=(x0 - 5.6, y0 - 7.4, 4.1), at=(x0 + .9, y0, 5.0), lens=50, fst=2.8, key=70, fill=70, rim=90), drive=dict(eye=(dx + 1.2, y0 - 9.6, 3.2), at=(x0 + 2.0, y0, 2.95), lens=36, fst=4, key=170, fill=150, rim=110))
    b = bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.20, .26, .48, 1); b.inputs[1].default_value = .42; car_door(S, 72); police_at(S, 0); _glass_off(S); return S


def car_door(S, deg, side="near"): d = S["car"]["doors"][side]; d.rotation_euler.z = rad(d["q"] * min(82, max(0, deg)))
def _glass_off(S):
    """the street lamps of the light bar do not shine on its own two glasses (they would turn pale)"""
    col = bpy.data.collections.new("p5_noglass"); [col.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and any(m and "beacon_" in m.name for m in o.data.materials)]
    for q in col.collection_objects: q.light_linking.link_state = "EXCLUDE"
    for _, o, _ in S["P"]["L"]: o.light_linking.receiver_collection = col
    return len(col.objects)


def police_at(S, t, rate=.9):
    """the Episode 4 clock (rate is held at .9 or lower), with deeper glass so that red stays red beside bright faces"""
    P = S["P"]; PL.police_at(P, t, min(.9, rate))
    for k, b in P["B"].items(): b.inputs["Emission Strength"].default_value = .10 + (.20 if k == "red" else 1.3) * P["now"][k]


def police_key(S, f0, f1, fps=24, rate=.9, t0=0.0):
    for f in range(f0, f1 + 1):
        police_at(S, t0 + (f - f0) / fps, rate); [o.data.keyframe_insert("energy", frame=f) for _, o, _ in S["P"]["L"]]; [b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f) for b in S["P"]["B"].values()]



# ---------------------------------------------------------------- clip 2b and 3: the cell
def _bars(name, w, h, parent, step=.70, r=.085, rails=(.30, 3.05), top=True):
    """bars from x 0 to w, standing on z 0"""
    m = iron(); n = max(1, round(w / step)); [E.cyl(f"{name}_b", r, h, (w * (i + .5) / n, 0, h / 2), m, parent, seg=18) for i in range(n)]; [block(f"{name}_r", (w, .16, .22), (w / 2, 0, z), m, parent, .04) for z in rails]
    if top: block(f"{name}_t", (w, .30, .34), (w / 2, 0, h - .17), m, parent, .05)


def tallies(S, k, x, z, n, seed=0, s=1.0, col="#454A52"):
    """scratched day counts on a wall: groups of four strokes with one across"""
    r = random.Random(seed); g = on_wall(S, k, x, .012, z); m = pmat("p5_scratch" + col, col, .9, 0)
    for i in range(n):
        a = i // 5; j = i % 5; x0 = a * .74 * s; q = lambda e=.025: r.uniform(-e, e)
        P = [(x0 + j * .125 * s + q(), 0, .46 * s + q(.04)), (x0 + j * .125 * s + q(.012), 0, .22 * s), (x0 + j * .125 * s + q(), 0, q(.04))] if j < 4 else [(x0 - .10 * s, 0, .10 * s + q()), (x0 + .18 * s, 0, .25 * s), (x0 + .49 * s, 0, .38 * s + q())]
        stroke("p5_tally", P, .013 * s + .004, m, g)
    return g


def cell():
    """a corner cell: concrete walls left and back, bars in front (with the sliding door) and on the right. Bench on the back wall.
    Marks: bench_leo, bench_mate, bench_leo_close (after the slide), mate_tower (stands over Leo), mate_scoot (bench end at the right bars), mate_bars (stands, grips the right bars), mate_front (behind the front bars, shouting for the guard), leo_front, guard (corridor).
    Cams: two (both on the bench), tower, close (flashcards in the face), scoot (bench end and right bars), guard (through the front bars), lock (door and lock)"""
    x0, x1, y0, y1, h = -4.3, 4.9, -3.7, 3.8, 8.3; S = shell("cell", x0, x1, y0, y1, h, blocks("cell_low", "#7F8690", "#7F8690", "#636972"), blocks("cell_up", "#9A9DA4", "#9A9DA4", "#7A7E86"), 3.05, R.grid_mat("p5_cellfloor", "#74767C", "#74767C", 3.1, .05, "#565960", False, .7, .1), "#A2A3A6", paint("cell_trim", "#5A6164", .6), skip="es", ext=9)
    f = S["groups"]["front"] = empty("p5_front", (x0, y0, 0)); a, b = 4.75, 8.15; _bars("p5_fb", a, 7.5, f); q = empty("p5_fb2", (b, 0, 0), f); _bars("p5_fb3", x1 - x0 - b, 7.5, q); block("p5_lintel", (x1 - x0, .42, h - 7.5), ((x1 - x0) / 2, 0, (h + 7.5) / 2), paint("cell_trim", "#5A6164", .6), f, .03); block("p5_track", (x1 - x0, .20, .20), ((x1 - x0) / 2, -.32, 7.25), steel(), f, .04)
    d = S["door"] = empty("p5_celldoor", (a, -.32, 0), f); w = b - a; _bars("p5_db", w, 7.1, d, rails=(.18, 3.05, 6.95), top=False); [block("p5_dp", (.20, .20, 7.1), (x, 0, 3.55), iron(), d, .04) for x in (.05, w - .05)]; block("p5_lock", (.62, .34, .95), (.30, -.04, 3.05), steel(), d, .07); E.cyl("p5_keyhole", .075, .03, (.30, -.225, 3.10), black(), d, rot=(rad(90), 0, 0), seg=20); block("p5_handle", (.10, .16, .62), (.78, -.16, 3.05), steel(), d, .04); S["door_slide"] = (a, a - w + .1)
    e = S["groups"]["side"] = empty("p5_side", (x1, y1, 0)); e.rotation_euler.z = rad(-90); _bars("p5_sb", y1 - y0, 7.5, e); block("p5_lintel2", (y1 - y0, .42, h - 7.5), ((y1 - y0) / 2, 0, (h + 7.5) / 2), paint("cell_trim", "#5A6164", .6), e, .03); block("p5_post", (.34, .34, h), (x1, y0, h / 2), iron(), None, .05)
    # corridor behind the right bars, warm light falls in from there
    k = S["groups"]["corridor"] = empty("p5_corridor", (x1 + 3.6, 8, 0)); k.rotation_euler.z = rad(-90); PL.holed("p5_cor1", 0, 22, 0, 3.05, [], 0, paint("cor_low", "#5E6B66"), k); PL.holed("p5_cor2", 0, 22, 3.05, h, [], 0, paint("cor_up", "#A2977F"), k); block("p5_corr", (22, .1, .14), (11, -.05, 3.05), paint("cell_trim", "#5A6164"), k, .02)
    nb = S["groups"]["corridor_back"] = empty("p5_corb", (x1 + .2, y1 + 1.2, 0)); PL.holed("p5_cor3", 0, 3.5, 0, h, [], 0, paint("cor_up", "#A2977F"), nb); lamp("p5_cor_l", "AREA", (x1 + 1.9, .6, 7.7), 420, (1, .78, .50), 1.8, (x1 + 1.9, .6, 0)); quad("p5_corlamp", 1.5, .6, (x1 + 1.9, .6, h - .02), glow("p5_corglow", "#FFE2B0", 1.3)).rotation_euler.x = rad(90)
    # bench: steel plate on brackets, thin mattress, blanket roll
    n = S["groups"]["bench"] = empty("p5_bench", (0, y1, 0)); bx0, bx1 = -3.95, 4.35; block("p5_bplate", (bx1 - bx0, 1.70, .13), ((bx0 + bx1) / 2, -.86, 1.02), steel(), n, .04); [block("p5_bleg", (.16, 1.4, .95), (x, -.80, .49), iron(), n, .04) for x in (-3.4, .2, 3.8)]; block("p5_mat", (bx1 - bx0 - .15, 1.56, .22), ((bx0 + bx1) / 2, -.84, 1.195), pmat("p5_mattress", "#8A8F86", .9, 0, bump=.35, bscale=16, mottle=.10), n, .09, 5)
    [block("p5_mstr", (.10, 1.572, .226), (bx0 + .5 + i * .95, -.84, 1.195), pmat("p5_mstripe", "#6C7780", .9, 0), n, .09, 5) for i in range(9)]; E.cyl("p5_roll", .34, 1.35, (-3.45, -.80, 1.63), pmat("p5_blanket", "#8C5A3C", .95, 0, bump=.5, bscale=22), n, rot=(rad(90), 0, 0), seg=32, bevel=.10); [E.cyl("p5_rollb", .352, .09, (-3.45, -.80 + q * .38, 1.63), pmat("p5_blanketb", "#D8C7A4", .95, 0), n, rot=(rad(90), 0, 0), seg=32) for q in (-1, 1)]
    # small barred window, night outside
    wn = S["groups"]["window"] = on_wall(S, "n", 1.55, 0, 6.75); quad("p5_wng", 1.7, 1.15, (0, -.03, 0), PL.emis("p5_night", lambda nt: (PL.ramp(nt, _uvz(nt), [(0, "#6C6AA0"), (.5, "#3A4C8E"), (1, "#22336E")]), .9, 1.0)), wn); ft = paint("cell_trim", "#5A6164"); [block("p5_wnf", s, p, ft, wn, .03) for s, p in (((1.98, .26, .16), (0, -.10, .64)), ((1.98, .34, .18), (0, -.14, -.65)), ((.16, .26, 1.3), (-.91, -.10, 0)), ((.16, .26, 1.3), (.91, -.10, 0)))]; [E.cyl("p5_wnb", .05, 1.2, (x, -.12, 0), iron(), wn, seg=14) for x in (-.45, 0, .45)]
    tallies(S, "n", 2.15, 5.25, 13, 3); tallies(S, "n", .45, 4.55, 9, 5, .9); tallies(S, "n", 6.9, 4.1, 12, 8, .9); tallies(S, "w", 3.2, 4.3, 24, 9, 1.1); tallies(S, "w", 2.8, 3.45, 8, 4, .9)
    # ceiling light in a cage
    c = S["groups"]["lamp"] = empty("p5_celllamp", (.2, .4, h)); block("p5_clb", (1.7, .62, .10), (0, 0, -.06), iron(), c, .03); block("p5_clg", (1.5, .44, .16), (0, 0, -.17), glow("p5_cellglow", "#FFE9C4", 1.25), c, .06); [stroke("p5_clw", [(x, -.30, -.05), (x, -.30, -.30), (x, .30, -.30), (x, .30, -.05)], .022, iron(), c) for x in (-.55, 0, .55)]
    lamp("p5_cell_top", "AREA", (.2, -1.0, 7.9), 300, (1, .90, .74), 2.2, (.2, .8, 0)); lamp("p5_cell_up", "AREA", (0, 0, 5.2), 90, (1, .92, .80), 4, (0, 0, 9)); lamp("p5_cell_moon", "AREA", (-2.6, 3.4, 6.7), 40, (.55, .68, 1.0), 1.2, (-1.5, -1, 1))
    seat = 1.30; Y = 2.72; mk(S, "bench_leo", -1.75, Y, 10, seat, seat=seat); mk(S, "bench_mate", 1.95, Y, -10, seat, seat=seat); mk(S, "bench_leo_close", -1.25, Y - .05, 42, seat, seat=seat); mk(S, "bench_leo_turned", -1.75, Y, 68, seat, seat=seat); mk(S, "mate_scoot", 3.05, Y, -30, seat, seat=seat)
    mk(S, "mate_tower", 1.55, .35, -118); mk(S, "mate_bars", 3.35, .10, 90); mk(S, "mate_front", -1.6, -2.35, 0); mk(S, "leo_front", .95, -.2, -40); mk(S, "guard", -3.3, -7.2, 150)
    S["bars_r"] = .085; S["front_bars"] = [(x0 + a * (i + .5) / 7, y0) for i in range(7)]; S["side_bars"] = [(x1, y1 - (y1 - y0) * (i + .5) / 11) for i in range(11)]
    S["spots"].update(side_bar=(x1, .10, 3.05), front_bar=(-1.6, y0, 3.05), lock=(x0 + a + .3, y0 - .5, 3.05))
    S["cams"].update(two=dict(eye=(.45, -9.9, 4.15), at=(.40, 2.6, 4.0), lens=36, fst=4, hide=("front",)), tower=dict(eye=(-.5, -10.2, 2.9), at=(-.25, 1.9, 4.25), lens=36, fst=4, hide=("front",)), close=dict(eye=(.1, -8.0, 4.5), at=(.25, 2.4, 4.15), lens=40, fst=2.8, hide=("front",)),
        scoot=dict(eye=(.2, -10.2, 4.3), at=(1.35, 2.4, 3.95), lens=36, fst=4, hide=("front",)), guard=dict(eye=(-1.0, -12.6, 3.9), at=(-.75, -2.3, 3.75), lens=44, fst=4), lock=dict(eye=(3.0, -8.6, 3.9), at=(.75, -3.9, 3.15), lens=50, fst=2.8, focus=S["spots"]["lock"]))
    cell_door(S, 0); return finish(S)


def _uvz(nt):
    N = nt.nodes; tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sp.inputs[0]); return sp.outputs[1]


def cell_door(S, t): a, b = S["door_slide"]; S["door"].location.x = a + (b - a) * max(0, min(1, t))


def rattle(S, phase, amount=1.0, side="side"):
    """shaken bars: phase in turns (about 9 a second), amount 0..1. side = "side" (right bars), "front" or "door". Move the gripping hands by the returned vector"""
    o = S["door"] if side == "door" else S["groups"][side]; o["x"] = o.get("x", o.location.x); o["y"] = o.get("y", o.location.y); d = V(.035 * math.sin(2 * math.pi * phase), .030 * math.sin(2 * math.pi * phase * 1.7 + 1), 0) * amount; o.location.x = o["x"] + d.x; o.location.y = o["y"] + d.y; return d


# ---------------------------------------------------------------- clip 4: interrogation
def chair(name, x, y, rot, parent=None):
    g = empty(name, (x, y, 0), parent); g.rotation_euler.z = rad(rot); m = iron(); se = pmat("p5_chairpad", "#6B4A3A", .6, .15); block(f"{name}_s", (1.55, 1.40, .14), (0, 0, 1.16), m, g, .05); block(f"{name}_p", (1.42, 1.28, .12), (0, 0, 1.25), se, g, .06, 5)
    for a in (-.66, .66): E.cyl(f"{name}_l", .055, 1.12, (a, -.58, .56), m, g, seg=16); E.cyl(f"{name}_u", .055, 3.0, (a, .66, 1.5), m, g, seg=16)
    block(f"{name}_b", (1.44, .12, .95), (0, .66, 2.55), se, g, .06, 5); block(f"{name}_c", (1.38, .07, .08), (0, -.58, .45), m, g, .02); block(f"{name}_c2", (1.38, .07, .08), (0, .66, .45), m, g, .02); return g


def interrogation():
    """dark teal-gray room with one warm lamp over the desk and a one-way mirror in the back wall. Cop on the left, Leo on the right.
    Marks: cop_chair, leo_chair (seated), cop_stand (leans on the desk). S["desk"] = table for act_kit; S["spots"]: slide_cop, slide_mid, slide_leo (where papers lie), cards.
    Cams: two (profile two-shot with mirror), on_leo (over the cop's shoulder), on_cop, desk (insert from above, papers upright), mirror"""
    x0, x1, y0, y1, h = -6.2, 6.2, -5.0, 4.4, 8.0; S = shell("interro", x0, x1, y0, y1, h, paint("int_low", "#5C6A66"), paint("int_up", "#A09C8E"), 2.55, R.grid_mat("p5_intfloor", "#6B6560", "#5E5854", 1.55, .035, "#45413D", True, .55, .2), "#868B89", paint("int_trim", "#3B4345", .5), holes=dict(n=[(3.2, 9.2, 3.35, 6.15)]))
    w = S["groups"]["mirror"] = on_wall(S, "n", 6.2, 0, 4.75); mi = _mirror(); quad("p5_mir", 6.0, 2.8, (0, .10, 0), mi, w); fr = pmat("p5_mframe", "#2F3436", .42, .2, metallic=.3); [block("p5_mf", s, p, fr, w, .05) for s, p in (((6.4, .32, .22), (0, -.04, 1.45)), ((6.4, .40, .24), (0, -.08, -1.45)), ((.22, .32, 3.0), (-3.08, -.04, 0)), ((.22, .32, 3.0), (3.08, -.04, 0)))]
    dr = S["groups"]["door"] = on_wall(S, "w", 2.1, 0, 0); block("p5_idr", (2.5, .16, 5.6), (0, -.05, 2.8), paint("int_door", "#7A5A40", .5), dr, .04); [block("p5_idf", s, p, fr, dr, .04) for s, p in (((.2, .3, 5.9), (-1.35, -.08, 2.9)), ((.2, .3, 5.9), (1.35, -.08, 2.9)), ((2.9, .3, .2), (0, -.08, 5.8)))]; E.sphere("p5_idk", .11, (.95, -.22, 2.6), chrome(), dr); block("p5_idw", (.9, .06, 1.2), (0, -.13, 4.4), pmat("p5_idglass", "#2B3B42", .1, .5), dr, .02)
    T = S["desk"] = empty("p5_desk"); top = block("p5_desktop", (3.6, 2.7, .16), (0, 0, 1.76), R.wood("p5_deskwood", "#7A5238", "#94694A", .42, .2, "X", .8), T, .05); block("p5_deskrim", (3.68, 2.78, .07), (0, 0, 1.70), steel(), T, .03); [block("p5_dl", (.17, .17, 1.66), (a * 1.58, b * 1.12, .84), iron(), T, .03) for a in (-1, 1) for b in (-1, 1)]; [block("p5_ds", (.10, 2.1, .10), (a * 1.58, 0, .38), iron(), T, .02) for a in (-1, 1)]; block("p5_ds2", (3.1, .10, .10), (0, 0, .38), iron(), T, .02); S["desk_z"] = z = 1.842
    stroke("p5_ring", [(.20 * math.cos(q), 1.05 + .02, z + .06 + .20 * math.sin(q)) for q in [math.pi * i / 16 for i in range(17)]], .032, chrome(), T); block("p5_ringp", (.62, .30, .03), (0, 1.07, z + .012), steel(), T, .01)
    S["chairs"] = [chair("p5_chC", -2.52, 0, 90), chair("p5_chL", 2.52, 0, -90)]
    L = S["lamp"] = S["groups"]["lamp"] = empty("p5_lamp", (0, 0, h)); E.cyl("p5_lw", .022, 2.0, (0, 0, -1.0), black(), L, seg=10); PA.lathe("p5_shade", [(.10, .42), (.15, .40), (.20, .24), (.86, -.24), (.88, -.28), (.84, -.28), (.17, .20), (.10, .24)], pmat("p5_shade", "#1E4A3E", .35, .35), L, (0, 0, -2.35)); sh = PA.lathe("p5_shadein", [(.17, .185), (.83, -.275)], glow("p5_shadeglow", "#FFE0A8", .9), L, (0, 0, -2.35)); bu = E.sphere("p5_bulb", .20, (0, 0, -2.42), glow("p5_bulbglow", "#FFF0C8", 2.2), L); bu.visible_shadow = sh.visible_shadow = False
    s = S["lampspot"] = lamp("p5_lspot", "SPOT", (0, 0, -2.55), 215, (1, .80, .52), .35, None, 118, L); s.rotation_euler = (0, 0, 0); lamp("p5_int_bounce", "AREA", (0, 0, 2.3), 60, (1, .78, .55), 2.4, (0, 0, 8)); lamp("p5_int_wash", "AREA", (0, .6, 7.7), 420, (.78, .90, 1.0), 3.5, (0, 4.4, 3.6)); lamp("p5_int_washw", "AREA", (-1, -1, 7.7), 260, (.78, .90, 1.0), 2.5, (-6.2, -2, 3))
    mk(S, "cop_chair", -2.42, 0, 90, 1.31, seat=1.31, table=1.842); mk(S, "leo_chair", 2.42, 0, -90, 1.31, seat=1.31, table=1.842); mk(S, "cop_stand", -2.9, .2, 90)
    S["spots"].update(slide_cop=(-.95, 0, z), slide_mid=(-.10, 0, z), slide_mid_leo=(.10, 0, z), slide_leo=(.80, 0, z), cards=(.42, -.98, z))
    S["cams"].update(two=dict(eye=(.0, -14.4, 4.35), at=(0, 0, 3.75), lens=37, fst=4), on_leo=dict(eye=(-5.9, -2.9, 4.7), at=(2.0, -.10, 3.30), lens=46, fst=2.4, side=1, key=105, fill=115), on_cop=dict(eye=(5.9, -2.9, 4.7), at=(-2.0, -.10, 3.30), lens=46, fst=2.4, key=190, fill=190), desk=dict(eye=(0, -3.0, 6.3), at=(0, -.05, 1.84), lens=44, fst=5.6, focus=(0, -.3, 1.85)), desk_leo=dict(eye=(1.05, 0, 6.5), at=(-.20, 0, 1.84), lens=48, fst=5.6, focus=(0, 0, 1.85), key=95, fill=95, hide=("lamp",)), desk_cop=dict(eye=(-.95, 0, 6.5), at=(.20, 0, 1.84), lens=48, fst=5.6, focus=(0, 0, 1.85), key=95, fill=95, hide=("lamp",)), mirror=dict(eye=(1.0, -7.5, 4.0), at=(0, 4.4, 4.4), lens=40, fst=4))
    return finish(S)


def _mirror():
    """one-way mirror: a dim, bluish reflection of the room"""
    if "p5_mirror" in FS._M: return FS._M["p5_mirror"]
    m = pmat("p5_mirror", "#9FB4BE", .04, .2, metallic=1.0); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = hexc("#5C86A0") + (1,); b.inputs["Emission Strength"].default_value = .05; m.cycles.emission_sampling = "NONE"; return m


def lamp_swing(S, deg, axis=1): S["lamp"].rotation_euler = (0, rad(deg), 0) if axis == 1 else (rad(deg), 0, 0)


# ---------------------------------------------------------------- printed props
MUG = os.path.join(TX, "mugshot_leo.png")
def mugshot_print(name="mugshot", picture=None, w=.92, h=1.18, parent=None):
    """Leo's mugshot as a photo print with a white edge. picture = any image (default tex/mugshot_leo.png, cut from the booking still; replace that file by the final hook frame). Origin = lower edge, front -Y, grips at the sides"""
    from PIL import Image
    src = picture or MUG; g = empty(name, (0, 0, 0), parent)
    def f(d, W, H, im):
        im.paste((243, 240, 232), (0, 0, W, H)); m = int(W * .055); a, b = W - 2 * m, H - 2 * m
        if os.path.exists(src): q = Image.open(src).convert("RGB"); k = max(a / q.width, b / q.height); q = q.resize((int(q.width * k + 1), int(q.height * k + 1)), 3); u, v = (q.width - a) // 2, (q.height - b) // 2; im.paste(q.crop((u, v, u + a, v + b)), (m, m))
        else: d.rectangle([m, m, W - m, H - m], fill=(172, 164, 150)); _mid(d, W / 2, H * .72, "YALE '31?", _fit(d, "YALE '31?", "bahnschrift.ttf", a * .8, b * .12), (30, 30, 32))
    st = os.path.getmtime(src) if os.path.exists(src) else 0; K.sheet(f"{name}_s", w, h, _pic(art("mugprint", w, h, f, os.path.basename(src), st), .04, .38, .25), g, .010, .010); K.side_grips(g, w, h); return g


def rec_letter(name="recletter", w=1.02, h=1.30, parent=None):
    """white paper with the words of the script: YALE LETTER OF REC. Grey writing lines and an empty line to sign"""
    g = empty(name, (0, 0, 0), parent)
    def f(d, W, H, im):
        im.paste((250, 249, 245), (0, 0, W, H)); m = W * .085; y = H * .125
        for t in ("YALE", "LETTER OF REC"): F = _fit(d, t, "georgiab.ttf", W - 2 * m, H * (.115 if t == "YALE" else .085)); _mid(d, W / 2, y, t, F, (20, 40, 92)); y += H * .125
        d.rectangle([m, y - H * .03, W - m, y - H * .022], fill=(20, 40, 92)); y += H * .04
        for i, q in enumerate((1, .94, .98, .9, 1, .62)): d.rounded_rectangle([m, y, m + (W - 2 * m) * q, y + H * .013], 6, fill=(178, 178, 182)); y += H * .058
        d.line([(W * .40, H * .885), (W - m, H * .885)], fill=(40, 40, 46), width=int(H * .005)); d.line([(W * .33, H * .855), (W * .37, H * .885)], fill=(190, 40, 32), width=int(H * .007)); d.line([(W * .37, H * .855), (W * .33, H * .885)], fill=(190, 40, 32), width=int(H * .007))
    K.sheet(f"{name}_s", w, h, _pic(art("recletter", w, h, f), .04, .75, 0), g, .008, .012, 0, .02); K.side_grips(g, w, h); return g


CARDS = (("SAT", ""), ("d/dx", "x\u00b3"), ("d/dx", "sin x"), ("d/dx", "e\u02e3"), ("d/dx", "ln x"))
def flashcards(name="satcards", n=5, w=.90, h=.92, spread=11, parent=None):
    """a hand of SAT flashcards. Front card reads SAT, the others show small derivatives. spread = degrees between cards (0 = a pack). Origin = lower edge, front -Y. D["cards"] can be moved one by one"""
    g = empty(name, (0, 0, 0), parent); D = dict(obj=g, cards=[]); edge = [(26, 56, 122), (178, 50, 38), (38, 112, 88), (196, 128, 30), (96, 62, 130)]
    for i in reversed(range(n)):
        a, b = CARDS[i % len(CARDS)]; c = edge[i % 5]
        def f(d, W, H, im, a=a, b=b, c=c):
            im.paste((252, 249, 240), (0, 0, W, H)); d.rectangle([0, 0, W, H * .13], fill=c)
            if not b: _mid(d, W / 2, H * .57, a, _fit(d, a, "ariblk.ttf", W * .82, H * .52), c)
            else: _mid(d, W / 2, H * .24, "SAT", _font("arialbd.ttf", H * .13), c); _mid(d, W / 2, H * .62, f"{a} {b}", _fit(d, f"{a} {b}", "georgiab.ttf", W * .8, H * .30), (30, 32, 40))
        e = empty(f"{name}_c{i}", (0, .016 * i, 0), g); K.sheet(f"{name}_s{i}", w, h, _pic(art("satcard", w, h, f, a, b, c), .05, .7), e, .010, .0, n=3); e.rotation_euler.y = rad(spread * (i - 0) * (.8 if i % 2 else -.8) * .5); D["cards"].append(e)
    D["cards"].reverse(); [K.grip(g, (x * w, .02, .04), (1, 0, 0), (0, 0, 1)) for x in (-.12, .12)]; return D


REVIEW = "Finally quiet! Best General Tso's in town"
def review_phone(name="copphone", s=1.45, parent=None, loc=None):
    """the cop's phone with the five-star review: plain text and drawn stars, no logo and no brand. A kit phone, so every act_kit pose can hold it"""
    def f(d, W, H, im):
        im.paste((250, 247, 240), (0, 0, W, H)); d.rectangle([0, 0, W, H * .055], fill=(54, 78, 104)); st = lambda cx, cy, r: [(cx + (r if i % 2 == 0 else r * .45) * math.sin(math.pi * i / 5), cy - (r if i % 2 == 0 else r * .45) * math.cos(math.pi * i / 5)) for i in range(10)]
        for i in range(5): d.polygon(st(W * (.5 + (i - 2) * .172), H * .135, W * .082), fill=(226, 160, 34))
        L = ("Finally quiet!", "Best General", "Tso's in town"); F = min((_fit(d, t, "arialbd.ttf", W * .90, H) for t in L), key=lambda q: q.size); y = H * .245      # all words in the upper half: the hand covers the lower one
        for t in L: _mid(d, W / 2, y, t, F, (32, 28, 30)); y += H * .092
        d.rounded_rectangle([W * .10, H * .62, W * .90, H * .70], int(H * .035), fill=(228, 222, 210)); [d.rounded_rectangle([W * .18, H * (.640 + .022 * i), W * q, H * (.650 + .022 * i)], 4, fill=(176, 170, 160)) for i, q in enumerate((.80, .60))]
    p = art("review5", .41, .85, f, REVIEW); o = K.get("phone", id=name, s=s, picture=p, case="#2B3140", glow=.80); 
    if parent: o.parent = parent
    if loc: o.location = loc
    return o


# ---------------------------------------------------------------- clip 5 and 6: the lobby
def bench(name, x, y, rot, w=4.4, parent=None):
    g = empty(name, (x, y, 0), parent); g.rotation_euler.z = rad(rot); wd = R.wood("p5_benchwood", "#7A4A2C", "#97623E", .45, .2, "X", .8); [block(f"{name}_s{i}", (w, .40, .11), (0, -.46 + i * .46, 1.24), wd, g, .04) for i in range(3)]; [block(f"{name}_b{i}", (w, .10, .36), (0, .72 + i * .05, 1.80 + i * .48), wd, g, .04) for i in range(3)]
    for a in (-w / 2 + .35, w / 2 - .35): block(f"{name}_l", (.14, 1.35, .12), (a, 0, 1.13), iron(), g, .03); block(f"{name}_l1", (.14, .14, 1.12), (a, -.55, .56), iron(), g, .03); block(f"{name}_l2", (.14, .14, 2.85), (a, .84, 1.43), iron(), g, .03)
    return g


def lobby():
    """the police lobby: double doors in the back wall (right of the middle), counter with a glass-free desk on the left, benches, notice board, clock. Warm lamps.
    Marks: leo (release, faces the cop), cop (unlocks), cop_counter (behind it), leo_doors (has turned to the doors), mom_door, mom_mid, mom_slap (in front of Leo), dad, grandpa (behind her), leo_dap, mom_dap, bench_wait.
    Cams: release (cop and Leo at the counter), wrists (insert), burst (over Leo to the doors), mom_low (Mom marches in), brace (Leo from the doors' side), dap (both in profile, Dad/Grandpa between them behind)"""
    x0, x1, y0, y1, h = -8.0, 7.0, -7.5, 6.5, 8.6; DX, DW, DH = 1.7, 4.8, 6.3; a = DX - x0 - DW / 2
    S = shell("lobby", x0, x1, y0, y1, h, paint("lob_low", "#56695F"), paint("lob_up", "#B79F7C"), 3.0, R.grid_mat("p5_lobfloor", "#A08F78", "#6E6456", 1.7, .03, "#544C42", True, .42, .3), "#A08E76", R.wood("p5_lobtrim", "#5E3822", "#74492E", .45, .2, "X", .6), holes=dict(n=[(a, a + DW, -.1, DH)])); W = S["walls"]["n"]["g"]; wd = R.wood("p5_doorwood", "#74421F", "#8E5730", .42, .25, "Z", .7); fr = R.wood("p5_lobtrim", "#5E3822", "#74492E")
    f = S["groups"]["doorframe"] = on_wall(S, "n", a + DW / 2, 0, 0); [block("p5_dfr", s, p, fr, f, .05) for s, p in (((.34, .50, DH + .3), (-DW / 2 - .15, -.02, DH / 2 + .1)), ((.34, .50, DH + .3), (DW / 2 + .15, -.02, DH / 2 + .1)), ((DW + .9, .56, .40), (0, -.04, DH + .19)))]
    S["doors"] = {}
    for q, k in ((-1, "L"), (1, "R")):      # leaves are hinged at the outer edge and swing into the room
        d = S["doors"][k] = empty(f"p5_leaf{k}", (q * DW / 2, -.02, 0), f); lw = DW / 2 - .02; X = lambda x: -q * x; block(f"p5_lf{k}", (lw, .18, 2.9), (X(lw / 2), 0, 1.48), wd, d, .04); block(f"p5_lt{k}", (lw, .18, .5), (X(lw / 2), 0, DH - .28), wd, d, .04)
        [block(f"p5_ls{k}", (.42, .18, 3.0), (X(x), 0, 4.35), wd, d, .04) for x in (.21, lw - .21)]; gm = pmat("p5_doorglass", "#A9C0D8", .06, .5); gm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .16; block(f"p5_lg{k}", (lw - .8, .04, 2.95), (X(lw / 2), 0, 4.35), gm, d, 0); block(f"p5_lp{k}", (lw - .7, .05, 1.6), (X(lw / 2), -.10, 1.55), fr, d, .03); block(f"p5_lk{k}", (lw - .5, .13, .62), (X(lw / 2), -.05, .42), pmat("b2_brass", "#B98A3E", .32, .2, metallic=.7), d, .03)
        [E.cyl(f"p5_lh{k}", .055, 1.5, (X(lw - .24), yy, 3.6), pmat("b2_brass", "#B98A3E", .32, .2, metallic=.7), d, seg=16) for yy in (-.24,)]; [block(f"p5_lhb{k}", (.07, .20, .07), (X(lw - .24), -.15, z), pmat("b2_brass", "#B98A3E"), d, .01) for z in (2.95, 4.25)]
    # outside: night street, painted, with lamps; steps
    n = S["groups"]["night"] = empty("p5_out", (DX, y1 + 7, 0)); quad("p5_outsky", 40, 24, (0, 9, 8), PL.emis("p5_outsky", lambda nt: (PL.ramp(nt, _uvz(nt), [(0, "#3C3A5C"), (.35, "#2C3D74"), (1, "#16224E")]), .85, 1.0)), n)
    for i, (x, z, r, c) in enumerate(((-3.1, 5.6, .42, "#FFC060"), (2.6, 6.6, .5, "#FFB347"), (.6, 4.6, .26, "#8FB4FF"), (-1.5, 3.4, .30, "#FFD79A"), (4.4, 4.1, .36, "#FF8A5A"), (-4.8, 4.2, .3, "#9BC0FF"))): E.sphere("p5_bokeh", r, (x, -.3, z), glow("p5_bk" + c, c, 1.1), n, seg=24)
    PL.building("p5_nbA", -13.5, -1.2, 9.5, 2.5, n, 1, 4); PL.building("p5_nbB", -1.0, 11.5, 12.0, 3.2, n, 2, 8)
    block("p5_step", (DW + 9, 12, .3), (DX, y1 + 6.05, -.16), paint("lob_step", "#6E6A66"), None, .03); S["burst"] = lamp("p5_burst", "AREA", (DX, y1 + 3.6, 6.0), 0, (1, .80, .52), 3.4, (DX, y1 - 3.5, 1.5)); S["burst_peak"] = 1100
    # counter
    c = S["groups"]["counter"] = empty("p5_counter", (-4.7, 3.0, 0)); block("p5_cb", (5.6, 1.35, 2.62), (0, 0, 1.31), R.wood("p5_ctrwood", "#6B4026", "#855433", .45, .2, "Z", .7), c, .05); block("p5_ct", (5.9, 1.75, .18), (0, -.05, 2.71), R.wood("p5_ctrtop", "#8A5B3A", "#A5734D", .35, .3, "X", .8), c, .06); block("p5_ck", (5.62, 1.42, .30), (0, -.02, .15), black(), c, .03); [block("p5_cp", (1.45, .06, 1.6), (x, -.69, 1.45), fr, c, .03) for x in (-1.85, 0, 1.85)]; S["counter_z"] = 2.80
    sg = S["groups"]["sign"] = on_wall(S, "n", 5.05, 0, 6.35); block("p5_sgb", (3.6, .16, 1.10), (0, -.09, 0), pmat("p5_signblue", "#22345E", .4, .25), sg, .06); quad("p5_sgi", 3.42, .92, (0, -.176, 0), PL.sign_mat("lobbyword", "POLICE", 1368, 368, (34, 52, 94), (240, 226, 190), .25, "arialbd.ttf", True), sg)
    ck = S["groups"]["clock"] = on_wall(S, "n", 5.95, 0, 4.75); E.cyl("p5_ck1", .52, .12, (0, -.07, 0), fr, ck, rot=(rad(90), 0, 0), seg=40, bevel=.03); E.cyl("p5_ck2", .44, .04, (0, -.135, 0), pmat("p5_dial", "#EDE4CF", .6, .1), ck, rot=(rad(90), 0, 0), seg=40); [block("p5_ckt", (.03, .01, .09), (.36 * math.sin(rad(30 * i)), -.16, .36 * math.cos(rad(30 * i))), black(), ck, 0, rot=(0, rad(30 * i), 0)) for i in range(12)]; [block("p5_ckh", (.045, .012, l), (l / 2 * math.sin(rad(b)), -.168, l / 2 * math.cos(rad(b))), black(), ck, .005, rot=(0, rad(b), 0)) for l, b in ((.24, 318), (.34, 60))]
    nb = S["groups"]["board"] = on_wall(S, "n", 2.75, 0, 4.35); block("p5_nb", (3.0, .12, 1.7), (0, -.06, 0), fr, nb, .04); block("p5_nbc", (2.76, .04, 1.46), (0, -.125, 0), pmat("p5_cork", "#A9794C", .95, 0, bump=.4, bscale=60), nb, .01); r = random.Random(4)
    for i, (x, z, w_, h_, col) in enumerate(((-.98, .10, .62, .82, "#EDE6D4"), (-.22, .18, .66, .50, "#E7D9A8"), (-.25, -.42, .58, .42, "#EDE6D4"), (.46, .02, .60, .80, "#D9E2E6"), (1.05, .20, .40, .52, "#EDE6D4"), (1.02, -.38, .46, .36, "#E3B9A0"))):
        o = block(f"p5_note{i}", (w_, .012, h_), (x, -.155, z), pmat("p5_note" + col, col, .9, 0), nb, 0, rot=(0, rad(r.uniform(-4, 4)), 0)); [block("p5_notel", (w_ * r.uniform(.45, .75), .004, .022), (0, -.008, h_ * (.28 - .16 * j)), pmat("p5_noteink", "#7E7A74", .9, 0), o, 0) for j in range(4)]; E.sphere("p5_pin", .035, (0, -.03, h_ / 2 - .06), pmat("p5_pin" + str(i % 3), ("#B8321F", "#2F5A8A", "#D9A53A")[i % 3], .3, .4), o, seg=12)
    # things on the counter
    pk = S["groups"]["counter_things"] = empty("p5_cth", (-4.7, 3.0, 2.80)); bell = PA.lathe("p5_bell", [(0, 0), (.24, 0), (.24, .05), (.21, .07), (.18, .18), (.08, .25), (0, .26)], pmat("b2_brass", "#B98A3E", .32, .2, metallic=.7), pk, (1.55, -.35, 0)); E.sphere("p5_bellk", .04, (1.55, -.35, .29), chrome(), pk, seg=14); [block(f"p5_file{i}", (.92, .70, .07), (-1.75 + .03 * i, .05, .035 + .072 * i), pmat("p5_file" + str(i % 2), ("#C99B5A", "#B98648")[i % 2], .85, 0), pk, .012, rot=(0, 0, rad(4 * (i % 3 - 1)))) for i in range(5)]
    S["benches"] = [bench("p5_bn1", x1 - 1.05, 2.0, -90, 4.6), bench("p5_bn2", x1 - 1.05, -3.6, -90, 4.6), bench("p5_bn3", -2.4, y0 + 1.05, 180, 5.0)]; S["groups"]["bench_front"] = S["benches"][2]
    for i, (x, y) in enumerate(((-3.4, .8), (2.9, 1.2), (-.2, -4.0))):      # round ceiling lamps
        g = S["groups"][f"lamp{i}"] = empty(f"p5_ll{i}", (x, y, h)); E.cyl("p5_llr", .95, .16, (0, 0, -.07), fr, g, seg=48, bevel=.04); E.cyl("p5_llg", .80, .12, (0, 0, -.15), glow("p5_lobglow", "#FFE3B4", 1.15), g, seg=48, bevel=.05); lamp(f"p5_lob{i}", "AREA", (x, y, h - .5), 330, (1, .84, .62), 1.8, (x, y, 0))
    lamp("p5_lob_wash", "AREA", (-3.6, 2.6, 8.0), 150, (1, .84, .62), 2.6, (-3.8, 6.5, 4.6)); quad("p5_exit", 1.0, .0001, (0, 0, -50), black())
    mk(S, "cop", -2.35, .15, 78); mk(S, "leo", .55, -.10, -78); mk(S, "cop_counter", -4.0, 4.75, 0); mk(S, "leo_doors", .1, -1.7, 166); mk(S, "mom_door", DX, 5.6, 0); mk(S, "mom_mid", 1.6, 2.7, 0); mk(S, "mom_slap", 1.35, .95, 0)
    mk(S, "leo_dap", -1.55, -.9, 68); mk(S, "mom_dap", 1.45, -.7, -68); mk(S, "dad", -.05, 3.7, 0); mk(S, "grandpa", 3.45, 2.5, -22); mk(S, "bench_wait", x1 - 1.2, 2.0, -90, 1.30, seat=1.30)
    S["spots"].update(counter=(-3.0, 2.55, 2.80), phone=(-2.9, 2.35, 2.80), cuffs=(-3.5, 2.45, 2.80))
    S["cams"].update(release=dict(eye=(-1.7, -12.4, 4.1), at=(-1.2, 0, 3.65), lens=39, fst=4, hide=("bench_front",)), wrists=dict(eye=(-1.0, -4.6, 4.0), at=(-1.0, 0, 2.15), lens=66, fst=4, focus=(-.75, -.5, 2.5)), burst=dict(eye=(3.1, -8.6, 5.0), at=(1.15, 3.0, 3.75), lens=34, fst=5.6), mom_low=dict(eye=(2.7, -1.6, 1.5), at=(1.62, 2.7, 3.15), lens=26, fst=4),
        brace=dict(eye=(-.75, 3.4, 4.1), at=(.12, -1.7, 3.5), lens=32, fst=2.8, side=1, key=185, fill=215), dap=dict(eye=(.45, -13.2, 4.1), at=(.75, 0, 3.7), lens=36, fst=5.6, hide=("bench_front",)))
    S["door_axis"] = DX; doors_open(S, 0); return finish(S)


def doors_open(S, t, deg=98):
    """t 0 shut .. 1 wide open; may differ per leaf: (left, right). The warm light behind the doors grows with it"""
    l, r = t if isinstance(t, (tuple, list)) else (t, t); S["doors"]["L"].rotation_euler.z = rad(-deg * l); S["doors"]["R"].rotation_euler.z = rad(deg * r); S["burst"].data.energy = S["burst_peak"] * (l + r) / 2


# ---------------------------------------------------------------- clip 7: Booth Four
BOOTH4 = dict(at=(1.78, 3.355, 4.32), cam=dict(eye=(.85, -9.3, 4.3), at=(1.12, 2.4, 4.1), lens=39), grandpa=dict(pos=(3.3, 1.3), rot=180), leo=dict(pos=None, rot=-8))
def booth4_mugshot(S4, pr, t=1.0, at=None):
    """the print on the wood column of the kit's room, right under the tip of the pennant and clear of Leo's head. t < 1 = still in the hand (nothing is moved), 1 = pinned with a red pin. Returns the world point of its middle, for act_kit pose pin_up (side="L", Grandpa stands to the right)"""
    p = V(*(at or BOOTH4["at"])); h = 1.18
    if t >= 1: pr.parent = None; pr.rotation_euler = (0, rad(-3), 0); pr.location = p - V(0, 0, h / 2); bpy.data.objects.get("p5_mugpin") or E.sphere("p5_mugpin", .055, (0, -.045, h - .07), pmat("p5_pin0", "#B8321F", .3, .4), pr, seg=20)
    return p
