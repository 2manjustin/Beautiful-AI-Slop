"""Leo's Quest - Part 1, 3D version. Run with Blender:

  blender -b --factory-startup --python scene3d.py -- --stills 1.5,10.5  [--samples 16]
  blender -b --factory-startup --python scene3d.py -- --anim               (all 480 frames)
  blender -b --factory-startup --python scene3d.py -- --save leo.blend     (just save the scene)

Frames go to frames3d/f_0001.png ... (1920x1080). composite3d.py adds the HUD and vertical layout.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 24
def fr(t): return int(round(t * FPS)) + 1

# ------------------------------------------------------------------ reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

# ------------------------------------------------------------------ helpers
def lin(c): return ((c / 255) / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4
def srgb(r, g, b, a=1.0): return (lin(r), lin(g), lin(b), a)

_mats = {}
def mat(name, rgb, rough=0.35, emit=0.0, metal=0.0, spec=0.5, image=None, emit_img=False):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(*rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = spec
    if image:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(HERE, "tex", image))
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        if emit_img:
            nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit
    elif emit:
        b.inputs["Emission Color"].default_value = srgb(*rgb)
        b.inputs["Emission Strength"].default_value = emit
    _mats[name] = m
    return m

def wood_mat(name, base, dark, scale=3.0, rough=0.5):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale * 0.15)
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 2.0; wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb(*dark); ramp.color_ramp.elements[1].color = srgb(*base)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    _mats[name] = m
    return m

def link(obj, parent=None):
    col.objects.link(obj)
    if parent: obj.parent = parent
    return obj

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.2
    e.location = loc
    return link(e, parent)

def box(name, size, loc, m, parent=None, bevel=0.04, rot=(0, 0, 0), segs=3):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    me.materials.append(m)
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL"); md.width = min(bevel, min(size) * 0.45); md.segments = segs
        md.limit_method = "NONE"; md.harden_normals = False
    for poly in me.polygons: poly.use_smooth = True
    return link(o, parent)

def sphere(name, scale, loc, m, parent=None, segs=24):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1.0)
    bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale
    me.materials.append(m)
    return link(o, parent)

def cyl(name, r, depth, loc, m, parent=None, segs=32, r2=None, rot=(0, 0, 0), mesh=None):
    if mesh is None:
        mesh = bpy.data.meshes.new(name); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r,
                              radius2=r if r2 is None else r2, depth=depth)
        bm.to_mesh(mesh); bm.free()
        for poly in mesh.polygons: poly.use_smooth = len(poly.vertices) == 4
        mesh.materials.append(m)
    o = bpy.data.objects.new(name, mesh); o.location = loc; o.rotation_euler = rot
    return link(o, parent)

def plane(name, w, h, loc, m, parent=None, rot=(math.radians(90), 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(); uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = c
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    return link(o, parent)

def curve_line(name, pts, depth, m, parent=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.bevel_depth = depth; cu.bevel_resolution = 4; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); o.location = loc; cu.materials.append(m)
    return link(o, parent)

def key(obj, path, t, value=None, index=-1):
    if value is not None:
        if index >= 0: getattr(obj, path)[index] = value
        else: setattr(obj, path, value)
    obj.keyframe_insert(data_path=path, frame=fr(t), index=index)

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except AttributeError:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []

def visible(obj, t, on):
    obj.hide_render = not on; obj.hide_viewport = not on
    obj.keyframe_insert("hide_render", frame=fr(t)); obj.keyframe_insert("hide_viewport", frame=fr(t))
    for ch in obj.children: visible(ch, t, on)

def ease_back(p, s=1.9):
    p -= 1; return 1 + p * p * ((s + 1) * p + s)

# ------------------------------------------------------------------ materials
M = dict(
    skin=mat("skin", (246, 212, 166), 0.38),
    hair=mat("hair", (40, 30, 26), 0.42),
    jacket=mat("jacket", (40, 92, 212), 0.32),
    jacket_d=mat("jacket_d", (28, 62, 160), 0.35),
    shirt=mat("shirt", (236, 236, 240), 0.4),
    pants=mat("pants", (36, 40, 62), 0.5),
    gold=mat("gold", (236, 176, 50), 0.25, metal=0.6),
    black=mat("eye", (12, 10, 12), 0.15, spec=1.0),
    white=mat("eye_white", (250, 250, 250), 0.2),
    hl=mat("highlight", (255, 255, 255), 0.2, emit=2.0),
    mouth=mat("mouth", (80, 26, 30), 0.4),
    tongue=mat("tongue", (220, 90, 100), 0.4),
    booth=mat("booth", (150, 26, 24), 0.32, spec=0.7),
    booth_d=mat("booth_d", (110, 18, 18), 0.4),
    wood=wood_mat("wood", (128, 68, 36), (88, 44, 22)),
    wood_dark=wood_mat("wood_dark", (84, 42, 22), (56, 26, 14), 4.0),
    wall=wood_mat("wall", (118, 58, 32), (92, 44, 24), 1.5, 0.6),
    shade=mat("shade", (210, 70, 34), 0.35),
    bulb=mat("bulb", (255, 214, 150), 0.3, emit=12.0),
    cord=mat("cord", (30, 22, 18), 0.6),
    poster=mat("poster", (255, 255, 255), 0.5, image="poster.png"),
    city=mat("city", (255, 255, 255), 0.6, emit=1.6, image="city.png", emit_img=True),
    art=mat("art", (255, 255, 255), 0.6, image="art.png"),
    tape=mat("tape", (236, 226, 192), 0.55),
    tape_core=mat("tape_core", (130, 92, 60), 0.6),
    plate=mat("plate", (244, 246, 250), 0.12, spec=0.8),
    plate_rim=mat("plate_rim", (90, 130, 200), 0.2),
    grime=mat("grime", (130, 96, 52), 0.7),
    sweat=mat("sweat", (150, 210, 255), 0.05, spec=1.0),
    table=mat("table", (60, 32, 20), 0.4),
    floor=mat("floor", (70, 36, 24), 0.45),
)
M["sweat"].node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.4

# ------------------------------------------------------------------ set
plane("floor", 30, 30, (0, 0, 0), M["floor"], rot=(0, 0, 0))
plane("ceiling", 30, 30, (0, 0, 4.6), M["wood_dark"], rot=(math.radians(180), 0, 0))
box("back_wall", (20, 0.3, 4.8), (0, 7.2, 2.4), M["wall"], bevel=0)
for i in range(-10, 11):                                    # wall slats
    box(f"slat{i}", (0.05, 0.06, 4.6), (i * 0.9, 7.03, 2.3), M["wood_dark"], bevel=0.01)
box("beam", (20, 0.5, 0.35), (0, 6.9, 4.4), M["wood_dark"], bevel=0.02)

for wx in (-3.2, 3.6):                                      # windows with night city
    plane(f"city{wx}", 2.4, 2.0, (wx, 7.0, 2.6), M["city"])
    for dx, dz, w, h in [(0, 1.05, 2.6, 0.12), (0, -1.05, 2.6, 0.12), (-1.25, 0, 0.12, 2.2),
                         (1.25, 0, 0.12, 2.2), (0, 0, 0.08, 2.0), (0, 0, 2.4, 0.08)]:
        box(f"wf{wx}{dx}{dz}{w}", (w, 0.12, h), (wx + dx, 6.95, 2.6 + dz), M["wood_dark"], bevel=0.02)

box("art_frame", (1.1, 0.06, 1.15), (0.3, 7.0, 2.7), M["wood_dark"], bevel=0.02)
plane("art", 0.95, 1.0, (0.3, 6.96, 2.7), M["art"])

# pillar (poster lives on its front face)
box("pillar", (1.3, 0.6, 4.6), (1.5, 2.95, 2.3), M["wood"], bevel=0.03)
box("pillar_base", (1.4, 0.7, 0.25), (1.5, 2.95, 0.12), M["wood_dark"], bevel=0.02)
POSTER = plane("poster", 0.78, 0.745, (1.5, 2.635, 2.6), M["poster"], rot=(math.radians(90), math.radians(-4), 0))

# booth row behind Leo (skips the pillar)
x = -7.0
while x < 7.0:
    if not (0.75 < x < 2.25):
        box(f"booth{x:.2f}", (0.56, 0.36, 1.05), (x, 3.2, 0.95), M["booth"], bevel=0.12, segs=4)
        box(f"seam{x:.2f}", (0.03, 0.3, 1.0), (x + 0.29, 3.18, 0.95), M["booth_d"], bevel=0.01)
    x += 0.6
for xa, xb in [(-7.3, 0.85), (2.15, 7.3)]:
    cyl(f"roll{xa}", 0.15, xb - xa, ((xa + xb) / 2, 3.2, 1.55), M["booth"], rot=(0, math.radians(90), 0))
    box(f"booth_base{xa}", (xb - xa, 0.5, 0.45), ((xa + xb) / 2, 3.15, 0.22), M["wood_dark"], bevel=0.02)

# diners and tables beyond the booths
rng = random.Random(4)
for dx, c in [(-2.7, (70, 120, 96)), (-1.1, (126, 84, 150)), (3.0, (160, 116, 60)), (4.4, (90, 110, 150))]:
    box(f"tbl{dx}", (1.2, 0.8, 0.08), (dx + 0.4, 4.7, 1.15), M["table"], bevel=0.02)
    d = empty(f"diner{dx}", (dx, 5.3, 0))
    box("t", (0.7, 0.4, 0.75), (0, 0, 1.45), mat(f"dc{dx}", c, 0.4), d, bevel=0.06)
    box("nk", (0.2, 0.2, 0.2), (0, 0, 1.85), M["skin"], d, bevel=0.02)
    box("h", (0.5, 0.45, 0.48), (0, 0, 2.15), M["skin"], d, bevel=0.06)
    box("hr", (0.54, 0.5, 0.16), (0, 0.02, 2.42), M["hair"], d, bevel=0.05)
    d.rotation_euler[2] = math.radians(rng.choice([150, 200, 180]))

# pendant lamps (+ one close to camera for foreground bokeh)
for i, (lx, ly, lz) in enumerate([(-2.4, 4.4, 3.35), (0.5, 4.6, 3.45), (3.4, 4.2, 3.3),
                                  (-5.0, 4.6, 3.4), (-1.6, 0.4, 3.55)]):
    cyl(f"cord{i}", 0.012, 4.6 - lz, (lx, ly, (4.6 + lz) / 2 + 0.15), M["cord"], segs=8)
    cyl(f"shade{i}", 0.42, 0.34, (lx, ly, lz), M["shade"], r2=0.08)
    cyl(f"bulb{i}", 0.36, 0.02, (lx, ly, lz - 0.17), M["bulb"])
    L = bpy.data.lights.new(f"lamp{i}", "POINT"); L.energy = 140 if i < 4 else 60
    L.color = (1.0, 0.62, 0.32); L.shadow_soft_size = 0.25; L.use_shadow = i in (1, 4)
    link(bpy.data.objects.new(f"lamp{i}", L)).location = (lx, ly, lz - 0.35)

# key / fill / rim lights on Leo
def area(name, loc, target, energy, colr, size):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.color = colr; L.size = size
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    c = o.constraints.new("TRACK_TO"); c.target = empty(name + "_aim", target)
    c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o
area("key", (-2.6, -3.0, 3.6), (0.4, 2.0, 2.2), 520, (1.0, 0.86, 0.72), 2.5)
area("fill", (3.2, -2.4, 2.0), (0.4, 2.0, 2.0), 140, (0.75, 0.8, 1.0), 3.0)
area("rim", (1.0, 4.2, 3.6), (0.4, 2.0, 2.2), 380, (1.0, 0.55, 0.25), 1.5)

world = bpy.data.worlds.new("world"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = srgb(30, 16, 12)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

# ------------------------------------------------------------------ Leo
leo = empty("Leo", (0.55, 2.0, 0))
box("legL", (0.42, 0.42, 1.0), (-0.24, 0, 0.5), M["pants"], leo, 0.05)
box("legR", (0.42, 0.42, 1.0), (0.24, 0, 0.5), M["pants"], leo, 0.05)
box("torso", (1.0, 0.52, 1.02), (0, 0, 1.5), M["jacket"], leo, 0.08, segs=4)
box("shirt", (0.24, 0.04, 0.96), (0, -0.25, 1.5), M["shirt"], leo, 0.02)
box("lapelL", (0.14, 0.04, 0.5), (-0.18, -0.27, 1.74), M["jacket_d"], leo, 0.02, rot=(0, math.radians(-18), 0))
box("lapelR", (0.14, 0.04, 0.5), (0.18, -0.27, 1.74), M["jacket_d"], leo, 0.02, rot=(0, math.radians(18), 0))
box("collar", (0.62, 0.46, 0.12), (0, 0.02, 2.02), M["jacket_d"], leo, 0.04)
box("pocketL", (0.22, 0.03, 0.02), (-0.3, -0.27, 1.3), M["jacket_d"], leo, 0.005)
box("pocketR", (0.22, 0.03, 0.02), (0.3, -0.27, 1.3), M["jacket_d"], leo, 0.005)
box("neck", (0.3, 0.3, 0.24), (0, 0, 2.1), M["skin"], leo, 0.03)

head = empty("head", (0, 0, 2.08), leo)
box("skull", (0.8, 0.72, 0.74), (0, 0, 0.42), M["skin"], head, 0.1, segs=4)
# hair
box("hair_cap", (0.86, 0.8, 0.2), (0, 0.02, 0.8), M["hair"], head, 0.07)
box("hair_back", (0.86, 0.14, 0.56), (0, 0.36, 0.56), M["hair"], head, 0.05)
box("hair_sideL", (0.07, 0.5, 0.2), (-0.41, 0.1, 0.72), M["hair"], head, 0.03)
box("hair_sideR", (0.07, 0.5, 0.2), (0.41, 0.1, 0.72), M["hair"], head, 0.03)
hr = random.Random(11)
for i in range(9):
    hx = -0.32 + (i % 3) * 0.32 + hr.uniform(-.05, .05); hy = -0.24 + (i // 3) * 0.26
    box(f"tuft{i}", (0.3, 0.3, 0.16 + hr.uniform(0, .08)), (hx, hy, 0.9 + hr.uniform(0, .03)), M["hair"], head, 0.06,
        rot=(hr.uniform(-.2, .2), hr.uniform(-.25, .25), hr.uniform(-.3, .3)))
for i, (fx, fl, ang) in enumerate([(-0.27, 0.13, 12), (-0.08, 0.16, -6), (0.12, 0.13, 10), (0.3, 0.11, -14)]):
    box(f"fringe{i}", (0.2, 0.07, fl), (fx, -0.345, 0.8 - fl / 2), M["hair"], head, 0.03,
        rot=(0, math.radians(ang), 0))
# face
FY = -0.365
eyes_n = []
for sx in (-1, 1):
    e = sphere(f"eye{sx}", (0.055, 0.03, 0.085), (sx * 0.16, FY, 0.42), M["black"], head)
    sphere(f"eye_hl{sx}", (0.35, 0.4, 0.22), (-0.35, -0.7, 0.45), M["hl"], e, segs=12)
    eyes_n.append(e)
eyes_s = []
for sx in (-1, 1):
    e = sphere(f"eyeS{sx}", (0.1, 0.03, 0.12), (sx * 0.17, FY, 0.44), M["white"], head)
    sphere(f"pupil{sx}", (0.36, 0.5, 0.3), (0, -0.75, -0.15), M["black"], e, segs=16)
    eyes_s.append(e)
brows = [box(f"brow{sx}", (0.2, 0.05, 0.055), (sx * 0.17, FY - 0.005, 0.585), M["hair"], head, 0.02) for sx in (-1, 1)]
mouths = {
    "smile": curve_line("m_smile", [(-0.11, 0, 0.035), (0, 0, -0.035), (0.11, 0, 0.035)], 0.018, M["mouth"], head, (0, FY, 0.22)),
    "det": curve_line("m_det", [(-0.08, 0, -0.005), (0.05, 0, 0.0), (0.11, 0, 0.04)], 0.018, M["mouth"], head, (0.02, FY, 0.22)),
    "neutral": curve_line("m_neu", [(-0.08, 0, 0), (0.08, 0, 0)], 0.018, M["mouth"], head, (0, FY, 0.22)),
    "shock": sphere("m_shock", (0.075, 0.03, 0.1), (0, FY + 0.005, 0.2), M["mouth"], head),
}
sphere("tongue", (0.6, 0.5, 0.35), (0, -0.4, -0.5), M["tongue"], mouths["shock"], segs=12)
sweat = sphere("sweat", (0.05, 0.035, 0.075), (0.36, -0.39, 0.62), M["sweat"], head)

def make_arm(name, sx):
    piv = empty(name, (sx * 0.62, 0, 1.86), leo)
    box(name + "_shoulder", (0.38, 0.4, 0.38), (0, 0, -0.08), M["jacket"], piv, 0.12, segs=4)
    box(name + "_sleeve", (0.34, 0.36, 0.78), (0, 0, -0.45), M["jacket"], piv, 0.08)
    box(name + "_cuff", (0.37, 0.39, 0.08), (0, 0, -0.8), M["gold"], piv, 0.02)
    hand = box(name + "_hand", (0.3, 0.32, 0.3), (0, 0, -0.98), M["skin"], piv, 0.08)
    tgt = empty(name + "_target", (0, 0, 0))
    c = piv.constraints.new("DAMPED_TRACK"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"
    return piv, hand, tgt
armL, handL, tgtL = make_arm("armL", -1)
armR, handR, tgtR = make_arm("armR", 1)
tape_roll = cyl("tape_roll", 0.17, 0.09, (0, -0.2, -0.05), M["tape"], handL, rot=(math.radians(90), 0, 0))
cyl("tape_core", 0.09, 0.1, (0, 0, 0), M["tape_core"], tape_roll)

# ------------------------------------------------------------------ props
tapes = []
for i, (tx, tz, ang) in enumerate([(1.14, 2.95, 40), (1.86, 2.95, -40)]):
    tp = box(f"tape{i}", (0.2, 0.012, 0.07), (tx, 2.625, tz), M["tape"], bevel=0.004,
             rot=(0, math.radians(ang), 0))
    tapes.append(tp)

TOWERS = [(-2.35, 30, 14.6), (-1.6, 40, 15.0), (-0.9, 25, 15.4)]     # x, plates, settle time
LANDS = [lt - 0.6 + 0.6 / 2.75 for _, _, lt in TOWERS]
plate_mesh = None
towers = []
for tx, n, lt in TOWERS:
    te = empty(f"tower{tx}", (tx, 1.7, 0))
    tr = random.Random(int(tx * 100))
    for i in range(n):
        o = cyl("plate", 0.33, 0.045, (tr.uniform(-.02, .02), tr.uniform(-.02, .02), 0.03 + i * 0.056),
                M["plate"], te, segs=40, mesh=plate_mesh)
        plate_mesh = o.data
        if tr.random() < .3:
            sphere("grime", (0.08, 0.06, 0.012), (tr.uniform(-.12, .12), tr.uniform(-.12, .12), 0.03 + i * 0.056 + 0.022),
                   M["grime"], te, segs=10)
    towers.append((te, lt))

# ------------------------------------------------------------------ animation
X0, X1, X2 = 0.55, 0.85, 0.25           # Leo's x positions
def down_targets(x):  return (x + 0.8, 2.0, 0.55), (x - 0.8, 2.0, 0.55)

# root position / turn
for t, x, rz in [(0, X0, 40), (4.0, X0, 40), (4.8, X1, 40), (7.0, X1, 40), (7.8, X2, 40), (8.0, X2, 40),
                 (8.5, X2, 0), (20, X2, 0)]:
    leo.location = (x, 2.0, 0); leo.rotation_euler = (0, 0, math.radians(rz))
    key(leo, "location", t); key(leo, "rotation_euler", t)
for t, rz, rx in [(0, 28, -14), (8.0, 28, -14), (8.5, 0, 0), (13.0, 0, 0), (14.22, 0, 0), (14.4, 0, -6), (20, 0, -6)]:
    head.rotation_euler = (math.radians(rx), 0, math.radians(rz)); key(head, "rotation_euler", t)
# breathing / idle bob on the head
for i in range(0, 41):
    t = i * 0.5
    head.location = (0, 0, 2.08 + 0.012 * math.sin(i * math.pi / 2)); key(head, "location", t)

# right hand
R_keys = [(0, (1.15, 2.45, 2.55)), (3.0, (1.15, 2.45, 2.55)), (3.6, (1.18, 2.45, 2.92)), (4.0, (1.18, 2.45, 2.92)),
          (4.8, (1.85, 2.45, 2.92)), (5.3, (1.75, 2.45, 2.6))]
for i in range(5):                                          # smoothing strokes
    R_keys.append((5.3 + 0.375 * (i + 1), ((1.3, 2.45, 2.55) if i % 2 == 0 else (1.75, 2.45, 2.62))))
R_keys += [(7.0, (1.6, 2.4, 2.4)), (7.8, down_targets(X2)[0]), (10.8, down_targets(X2)[0]),
           (11.15, (X2 + 0.7, 1.7, 3.6)), (12.6, (X2 + 0.75, 1.7, 3.55)), (13.0, down_targets(X2)[0]),
           (LANDS[0], down_targets(X2)[0]), (LANDS[0] + 0.2, (X2 + 1.4, 1.7, 3.25))]
for t, v in R_keys:
    tgtR.location = v; key(tgtR, "location", t)
L_keys = [(0, (X0 - 0.1, 1.0, 1.25)), (4.0, (X0 - 0.1, 1.0, 1.25)), (4.8, (X1 - 0.1, 1.0, 1.25)),
          (7.0, (X1 - 0.1, 1.0, 1.25)), (7.8, down_targets(X2)[1]), (LANDS[0], down_targets(X2)[1]),
          (LANDS[0] + 0.2, (X2 - 1.4, 1.7, 3.25))]
for t, v in L_keys:
    tgtL.location = v; key(tgtL, "location", t)
# panic tremble
t = LANDS[0] + 0.25; s = 1
while t < 20:
    for tg, base in [(tgtR, (X2 + 1.4, 1.7, 3.25)), (tgtL, (X2 - 1.4, 1.7, 3.25))]:
        tg.location = (base[0] + 0.05 * s, base[1], base[2] + 0.03 * s); key(tg, "location", t)
    t += 2 / FPS; s = -s

visible(tape_roll, 0, True); visible(tape_roll, 8.0, False)
for tp, t0 in zip(tapes, (3.8, 5.0)):
    tp.scale = (0.001, 0.001, 0.001); key(tp, "scale", t0 - 0.01)
    for dt in (0.06, 0.1, 0.14, 0.18):
        s_ = ease_back(dt / 0.18); tp.scale = (s_, s_, s_); key(tp, "scale", t0 + dt)

for te, lt in towers:
    te.location.z = 7.0; key(te, "location", lt - 0.6, index=2)
    te.location.z = 0.0; key(te, "location", lt, index=2)
    for fc in fcurves(te):
        for kp in fc.keyframe_points:
            kp.interpolation = "BOUNCE"; kp.easing = "EASE_OUT"

# expressions
EXPR = [(0, "det"), (8.4, "smile"), (10.6, "det"), (13.0, "smile"), (13.6, "neutral"), (LANDS[0], "shock")]
BROW = {"det": (14, 0.0), "smile": (-5, 0.015), "neutral": (0, 0.0), "shock": (-10, 0.06)}
for t, ex in EXPR:
    for name, o in mouths.items(): visible(o, t, name == ex)
    for o in eyes_n: visible(o, t, ex != "shock")
    for o in eyes_s: visible(o, t, ex == "shock")
    ang, dz = BROW[ex]
    for sx, b in zip((-1, 1), brows):
        b.rotation_euler = (0, math.radians(ang * -sx), 0); b.location.z = 0.585 + dz
        key(b, "rotation_euler", t); key(b, "location", t)
        key(b, "rotation_euler", t + 0.12); key(b, "location", t + 0.12)
for o in eyes_n:                                            # blinks
    for bt in (1.6, 9.7, 12.3):
        for dt, sz in [(-0.08, 0.085), (0, 0.01), (0.08, 0.085)]:
            o.scale = (0.055, 0.03, sz); key(o, "scale", bt + dt)
visible(sweat, 0, False); visible(sweat, 15.4, True)
sweat.location = (0.36, -0.39, 0.66); key(sweat, "location", 15.4)
sweat.location = (0.36, -0.39, 0.4); key(sweat, "location", 17.2)

# ------------------------------------------------------------------ cameras
def camera(name, lens, fstop):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cd.dof.focus_object = bpy.data.objects["skull"]
    o = link(bpy.data.objects.new(name, cd))
    aim = empty(name + "_aim")
    c = o.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return o, aim

def shot(cam, aim, keys):
    for t, loc, tgt in keys:
        cam.location = loc; key(cam, "location", t)
        aim.location = tgt; key(aim, "location", t)

c1, a1 = camera("cam_wide1", 45, 1.4)
shot(c1, a1, [(0, (0.6, -6.6, 2.35), (0.75, 2.5, 2.15)), (3.0, (0.65, -6.0, 2.35), (0.8, 2.5, 2.15))])
c2, a2 = camera("cam_poster", 66, 1.0)
shot(c2, a2, [(3.0, (1.3, -3.9, 2.6), (1.35, 2.6, 2.55)), (8.0, (1.35, -3.6, 2.6), (1.35, 2.6, 2.55))])
c3, a3 = camera("cam_med", 62, 1.0)
shot(c3, a3, [(8.0, (0.5, -4.4, 2.35), (0.75, 2.0, 2.25)), (13.0, (0.5, -4.1, 2.35), (0.75, 2.0, 2.25))])
c4, a4 = camera("cam_wide2", 40, 2.0)
shot(c4, a4, [(13.0, (-0.2, -6.6, 2.3), (-0.3, 2.5, 2.0)), (17.5, (-0.2, -6.3, 2.3), (-0.3, 2.5, 2.0))])
rs = random.Random(3)                                       # landing shakes
for lt in LANDS:
    for i in range(10):
        t = lt + i / FPS; amp = 0.07 * math.exp(-i * 0.45)
        a4.location = (-0.3 + rs.uniform(-amp, amp), 2.5, 2.0 + rs.uniform(-amp, amp)); key(a4, "location", t)
    a4.location = (-0.3, 2.5, 2.0); key(a4, "location", lt + 10 / FPS)
c5, a5 = camera("cam_push", 40, 1.2)
shot(c5, a5, [(17.5, (-0.2, -6.3, 2.3), (-0.3, 2.5, 2.0)), (19.2, (0.25, -4.2, 2.5), (0.25, 2.0, 2.5)),
              (20.0, (0.25, -4.05, 2.5), (0.25, 2.0, 2.5))])
c5.data.lens = 40; c5.data.keyframe_insert("lens", frame=fr(17.5))
c5.data.lens = 85; c5.data.keyframe_insert("lens", frame=fr(19.2))
c5.data.lens = 90; c5.data.keyframe_insert("lens", frame=fr(20.0))
for t, cam in [(0, c1), (3.0, c2), (8.0, c3), (13.0, c4), (17.5, c5)]:
    scene.timeline_markers.new(cam.name, frame=fr(t)).camera = cam
scene.camera = c1

# ------------------------------------------------------------------ render settings
r = scene.render
r.engine = "BLENDER_EEVEE"
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
r.fps = FPS; scene.frame_start = 1; scene.frame_end = fr(20.0) - 1
r.use_motion_blur = True
r.image_settings.file_format = "PNG"
ee = scene.eevee
samples = int(ARGS[ARGS.index("--samples") + 1]) if "--samples" in ARGS else 48
ee.taa_render_samples = samples
for attr, val in [("use_raytracing", True), ("use_shadows", True), ("use_gtao", True), ("shadow_pool_size", "1024")]:
    if hasattr(ee, attr): setattr(ee, attr, val)
scene.view_settings.view_transform = "AgX"
for look in ("AgX - Punchy", "AgX - Medium High Contrast"):
    try: scene.view_settings.look = look; break
    except TypeError: pass
scene.view_settings.exposure = 0.4

out_dir = os.path.join(HERE, "frames3d"); os.makedirs(out_dir, exist_ok=True)
if "--save" in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, ARGS[ARGS.index("--save") + 1]))
if "--stills" in ARGS:
    sd = os.path.join(HERE, "stills3d"); os.makedirs(sd, exist_ok=True)
    for s in ARGS[ARGS.index("--stills") + 1].split(","):
        scene.frame_set(fr(float(s)))
        r.filepath = os.path.join(sd, f"t{float(s):05.2f}.png")
        bpy.ops.render.render(write_still=True)
        print("still", s, flush=True)
if "--anim" in ARGS:
    r.filepath = os.path.join(out_dir, "f_")
    r.use_file_extension = True; r.use_overwrite = "--resume" not in ARGS; r.use_placeholder = False
    bpy.ops.render.render(animation=True)
print("SCENE3D DONE", flush=True)
