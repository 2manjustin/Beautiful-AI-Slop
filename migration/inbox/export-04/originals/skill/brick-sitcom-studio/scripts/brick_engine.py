"""brick_engine.py — procedural brick-toy minifigures, sets, cameras and lighting in Blender (bpy).

No external assets, no AI services. Everything is built from primitives so characters stay
100% consistent across every shot and episode.

Conventions: Z up. A figure faces -Y in its local space (rot 0 = facing the camera that sits at -Y).
Figure height ~4 units (legs 1.4, torso 1.4, head 1.0, hair on top).
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Euler

# ----------------------------------------------------------------------------- materials
_MATS = {}

def mat(name, color, rough=0.28, coat=0.6, emit=None, emit_strength=0.0, metallic=0.0, alpha=1.0):
    key = name
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    c = tuple(color) + (1.0,) if len(color) == 3 else tuple(color)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    for nm in ("Coat Weight", "Clearcoat"):
        if nm in b.inputs:
            b.inputs[nm].default_value = coat
            break
    if emit is not None:
        ec = tuple(emit) + (1.0,)
        for nm in ("Emission Color", "Emission"):
            if nm in b.inputs:
                b.inputs[nm].default_value = ec
                break
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    _MATS[key] = m
    return m

def hexc(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in srgb)

# ----------------------------------------------------------------------------- primitives
def _link(obj, parent=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    o.empty_display_size = 0.3
    return _link(o, parent)

def box(name, size, loc, material, parent=None, bevel=0.06, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(material)
    _link(o, parent)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "NONE"
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def sphere(name, radius, loc, material, parent=None, scale=(1, 1, 1), seg=24):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=radius)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc; o.scale = scale
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return _link(o, parent)

def cyl(name, radius, depth, loc, material, parent=None, rot=(0, 0, 0), seg=32, scale=(1, 1, 1), bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    o.data.materials.append(material)
    _link(o, parent)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2; md.limit_method = "ANGLE"
    for p in o.data.polygons:
        p.use_smooth = True
    return o

def cone(name, r1, r2, depth, loc, material, parent=None, rot=(0, 0, 0), seg=32):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=depth)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    return _link(o, parent)

def mesh_from(name, verts, faces, material, parent=None, loc=(0, 0, 0), solidify=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.data.materials.append(material)
    _link(o, parent)
    if solidify:
        md = o.modifiers.new("sol", "SOLIDIFY"); md.thickness = solidify
    return o

def arc_ribbon(name, r, a0, a1, width, material, parent, loc, n=16):
    """Flat printed arc in the XZ plane (face decal). angles in degrees, 0 = +X, -90 = down."""
    vs, fs = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        for rr in (r - width / 2, r + width / 2):
            vs.append((rr * math.cos(a), 0, rr * math.sin(a)))
    for i in range(n):
        fs.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return mesh_from(name, vs, fs, material, parent, loc)

def disc(name, rx, rz, material, parent, loc, a0=0, a1=360, n=24):
    vs = [(0, 0, 0)]
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        vs.append((rx * math.cos(a), 0, rz * math.sin(a)))
    fs = [(0, i, i + 1) for i in range(1, n + 1)]
    return mesh_from(name, vs, fs, material, parent, loc)

def text3d(name, body, loc, material, parent=None, size=0.5, rot=(math.radians(90), 0, 0), extrude=0.01, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(material)
    return _link(o, parent)

# ----------------------------------------------------------------------------- figure
BLACK = None

class Figure:
    """A minifigure rig built from parts. Pivot empties: root, hips, legL/R, torso, armL/R, head."""

    EXPRESSIONS = ("smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock")

    def __init__(self, name, spec):
        self.name = name
        self.spec = spec
        self.scale = spec.get("scale", 1.0)
        self.robot = spec.get("type") == "robot"
        self.mouths = {}
        self.brows = {}
        self.props = {}
        self.extra_toggle = {}
        self.build()

    # -- colours
    def m(self, key, default):
        c = self.spec.get(key, default)
        if not isinstance(c, (str, tuple, list)):
            c = default
        return mat(f"{self.name}_{key}", hexc(c) if isinstance(c, str) else c)

    def build(self):
        s = self.spec
        global BLACK
        BLACK = mat("print_black", hexc("#141414"), rough=0.35, coat=0.3)
        self.root = empty(f"{self.name}_root")
        self.root.scale = (self.scale,) * 3
        if self.robot:
            return self.build_robot()
        skin = self.m("skin", "#F2C29B")
        shirt = self.m("shirt", "#FFFFFF")
        pants = self.m("pants", "#2B3F6B")
        shoes = self.m("shoes", "#1C1C1C")
        jacket = self.m("jacket_c", s.get("shirt", "#FFFFFF")) if s.get("jacket") else None

        self.hips = empty(f"{self.name}_hips", (0, 0, 1.4), self.root)
        box(f"{self.name}_pelvis", (1.2, 0.62, 0.22), (0, 0, 0.02), pants, self.hips, 0.05)
        self.legs = {}
        for side, x in (("L", -0.3), ("R", 0.3)):
            piv = empty(f"{self.name}_leg{side}", (x, 0, -0.05), self.hips)
            box(f"{self.name}_leg{side}_m", (0.56, 0.6, 1.2), (0, 0, -0.62), pants, piv, 0.06)
            box(f"{self.name}_shoe{side}", (0.58, 0.72, 0.18), (0, -0.06, -1.27), shoes, piv, 0.05)
            self.legs[side] = piv
        if s.get("skirt"):
            box(f"{self.name}_skirt", (1.26, 0.7, 0.75), (0, 0, -0.35), self.m("skirt_c", "#222222"), self.hips, 0.06)

        self.torso = empty(f"{self.name}_torso", (0, 0, 0.12), self.hips)
        tw = s.get("torso_w", 1.3)
        box(f"{self.name}_torso_m", (tw, 0.66, 1.35), (0, 0, 0.68), jacket or shirt, self.torso, 0.08)
        if jacket:  # open jacket shows shirt stripe
            box(f"{self.name}_shirt_stripe", (0.42, 0.02, 1.25), (0, -0.335, 0.66), shirt, self.torso, 0.0)
            if s.get("cuff"):
                pass
        if s.get("apron"):
            ap = self.m("apron_c", "#C8323A")
            box(f"{self.name}_apron", (tw * 0.8, 0.03, 1.6), (0, -0.345, 0.25), ap, self.torso, 0.02)
            box(f"{self.name}_apron_strapL", (0.12, 0.03, 0.5), (-0.38, -0.345, 1.15), ap, self.torso, 0.0)
            box(f"{self.name}_apron_strapR", (0.12, 0.03, 0.5), (0.38, -0.345, 1.15), ap, self.torso, 0.0)
        if s.get("bowtie"):
            bt = self.m("bowtie", "#B3202A")
            box(f"{self.name}_bowL", (0.2, 0.08, 0.17), (-0.11, -0.36, 1.2), bt, self.torso, 0.04, rot=(0, math.radians(15), 0))
            box(f"{self.name}_bowR", (0.2, 0.08, 0.17), (0.11, -0.36, 1.2), bt, self.torso, 0.04, rot=(0, math.radians(-15), 0))
        if s.get("buttons"):
            for i in range(3):
                sphere(f"{self.name}_btn{i}", 0.04, (0.0 if not jacket else 0.25, -0.34, 0.95 - i * 0.3), self.m("buttons_c", "#D9C9A3"), self.torso)
        if s.get("tie"):
            box(f"{self.name}_tie", (0.14, 0.03, 0.8), (0, -0.345, 0.8), self.m("tie_c", "#7A1E24"), self.torso, 0.02)

        self.arms = {}
        sleeve = jacket or self.m("sleeve", s.get("sleeve", s.get("shirt", "#FFFFFF")))
        for side, x in (("L", -(tw / 2 + 0.2)), ("R", tw / 2 + 0.2)):
            piv = empty(f"{self.name}_arm{side}", (x, 0, 1.2), self.torso)
            arm_skin = s.get("short_sleeves")
            if arm_skin:
                box(f"{self.name}_sleeve{side}", (0.42, 0.5, 0.45), (0, 0, -0.18), sleeve, piv, 0.06)
                box(f"{self.name}_arm{side}_m", (0.36, 0.44, 0.75), (0, 0, -0.68), skin, piv, 0.06)
            else:
                box(f"{self.name}_arm{side}_m", (0.4, 0.48, 1.1), (0, 0, -0.5), sleeve, piv, 0.06)
                if s.get("cuff"):
                    box(f"{self.name}_cuff{side}", (0.42, 0.5, 0.08), (0, 0, -1.0), mat(f"{self.name}_cuffc", hexc(s.get("cuff") if isinstance(s.get("cuff"), str) else "#C9A24A")), piv, 0.02)
            # claw hand: a short cylinder ring opening forward
            hand = empty(f"{self.name}_hand{side}", (0, -0.05, -1.18), piv)
            cyl(f"{self.name}_hand{side}_m", 0.17, 0.3, (0, 0, 0), skin, hand, rot=(0, 0, 0), seg=20)
            self.arms[side] = piv
            self.props[f"hand{side}"] = hand

        self.head = empty(f"{self.name}_head", (0, 0, 1.42), self.torso)
        box(f"{self.name}_neck", (0.4, 0.4, 0.15), (0, 0, 0.0), skin, self.head, 0.03)
        hs = s.get("head", 0.98)
        self.hs = hs
        box(f"{self.name}_head_m", (hs, hs * 0.92, hs * 0.95), (0, 0, 0.55), skin, self.head, 0.14)
        self.build_face(hs)
        self.build_hair(s.get("hair", "short"), self.m("hair_c", s.get("hair_color", "#1A1A1A")), hs)
        for acc in s.get("accessories", []):
            self.build_accessory(acc, hs)

    def build_face(self, hs):
        y = -hs * 0.46 - 0.012
        fz = 0.55
        face = empty(f"{self.name}_face", (0, y, fz), self.head)
        self.face = face
        ex = 0.2
        eye_mat = BLACK
        for side, x in (("L", -ex), ("R", ex)):
            disc(f"{self.name}_eye{side}", 0.065, 0.085, eye_mat, face, (x, 0, 0.08))
            disc(f"{self.name}_glint{side}", 0.02, 0.02, mat("print_white", (1, 1, 1), emit=(1, 1, 1), emit_strength=0.3), face, (x + 0.02, -0.002, 0.11))
        # brows: neutral / raised / worried / angry
        def brow_pair(key, tilt, dz):
            objs = []
            for side, x, sgn in (("L", -ex, 1), ("R", ex, -1)):
                b = box(f"{self.name}_brow{side}_{key}", (0.16, 0.01, 0.035), (x, 0, 0.24 + dz), BLACK, face, 0.0,
                        rot=(0, math.radians(tilt * sgn), 0))
                objs.append(b)
            return objs
        self.brows = {"neutral": brow_pair("n", 0, 0), "raised": brow_pair("r", 0, 0.05),
                      "worried": brow_pair("w", -18, 0.02), "angry": brow_pair("a", 20, -0.01)}
        mz = -0.17
        red = mat("print_mouth", hexc("#5A1A1A"), rough=0.4)
        self.mouths = {
            "smile": [arc_ribbon(f"{self.name}_m_smile", 0.15, 200, 340, 0.035, BLACK, face, (0, 0, mz + 0.08))],
            "grin": [disc(f"{self.name}_m_grin", 0.17, 0.13, BLACK, face, (0, 0, mz + 0.03), 180, 360),
                     disc(f"{self.name}_m_tongue", 0.08, 0.04, red, face, (0, -0.002, mz - 0.07), 0, 180)],
            "open": [disc(f"{self.name}_m_open", 0.07, 0.09, BLACK, face, (0, 0, mz))],
            "frown": [arc_ribbon(f"{self.name}_m_frown", 0.13, 20, 160, 0.035, BLACK, face, (0, 0, mz - 0.1))],
            "flat": [box(f"{self.name}_m_flat", (0.18, 0.01, 0.035), (0, 0, mz), BLACK, face, 0.0)],
            "smirk": [arc_ribbon(f"{self.name}_m_smirk", 0.14, 240, 345, 0.035, BLACK, face, (0.04, 0, mz + 0.06))],
            "talk": [disc(f"{self.name}_m_talk", 0.12, 0.08, BLACK, face, (0, 0, mz), 180, 360)],
            "shock": [disc(f"{self.name}_m_shock", 0.09, 0.12, BLACK, face, (0, 0, mz - 0.02))],
        }
        self.mouths["worried"] = [arc_ribbon(f"{self.name}_m_worried", 0.1, 30, 150, 0.03, BLACK, face, (0, 0, mz - 0.08))]
        self.mouths["sad"] = self.mouths["frown"]
        sweat = mat("sweat", hexc("#8FD3F5"), rough=0.1, coat=1.0)
        self.extra_toggle["sweat"] = [sphere(f"{self.name}_sweat", 0.05, (0.36, 0, 0.2), sweat, face, scale=(0.8, 0.4, 1.3))]
        blush = mat("blush", hexc("#F08C8C"), rough=0.5)
        self.extra_toggle["blush"] = [disc(f"{self.name}_blushL", 0.07, 0.04, blush, face, (-0.3, 0.001, -0.05)),
                                      disc(f"{self.name}_blushR", 0.07, 0.04, blush, face, (0.3, 0.001, -0.05))]
        if self.spec.get("wrinkles"):
            for i, z in enumerate((0.33, 0.37)):
                box(f"{self.name}_wr{i}", (0.3, 0.005, 0.012), (0, 0, z), mat("wrinkle", hexc("#B98A6A")), face, 0.0)
        if self.spec.get("droopy"):
            for side, x in (("L", -ex), ("R", ex)):
                box(f"{self.name}_lid{side}", (0.17, 0.01, 0.05), (x, -0.001, 0.13), mat(f"{self.name}_lid", hexc(self.spec.get("skin", "#F2C29B"))), face, 0.0)
                arc_ribbon(f"{self.name}_bag{side}", 0.07, 200, 340, 0.015, mat("wrinkle", hexc("#B98A6A")), face, (x, 0, 0.03))

    def build_hair(self, style, hm, hs):
        p = self.head; n = self.name; top = 0.55 + hs * 0.47
        if style == "swoop":  # teen: tall swoopy black hair
            box(f"{n}_hair_top", (hs * 1.06, hs * 1.0, 0.36), (0, 0.03, top + 0.05), hm, p, 0.15)
            for i, (x, z) in enumerate(((-0.3, 0.28), (0.0, 0.34), (0.3, 0.26), (0.15, 0.4), (-0.15, 0.38))):
                sphere(f"{n}_hair_puff{i}", 0.26, (x, -0.05, top + z - 0.08), hm, p, scale=(1.2, 1.3, 0.8))
            box(f"{n}_hair_back", (hs * 1.06, 0.3, 0.75), (0, hs * 0.38, top - 0.3), hm, p, 0.12)
            for side, x in (("L", -hs * 0.5), ("R", hs * 0.5)):
                box(f"{n}_hair_side{side}", (0.1, hs * 0.85, 0.45), (x, 0.06, top - 0.17), hm, p, 0.04)
            box(f"{n}_fringe", (hs * 0.85, 0.16, 0.2), (0.08, -hs * 0.42, top - 0.02), hm, p, 0.08, rot=(0, math.radians(-8), 0))
        elif style == "bun":  # mom
            box(f"{n}_hair_cap", (hs * 1.05, hs * 0.98, 0.3), (0, 0.04, top), hm, p, 0.13)
            box(f"{n}_hair_back", (hs * 1.05, 0.35, 0.8), (0, hs * 0.36, top - 0.35), hm, p, 0.12)
            for side, x in (("L", -hs * 0.5), ("R", hs * 0.5)):
                box(f"{n}_hair_side{side}", (0.1, hs * 0.8, 0.55), (x, 0.05, top - 0.25), hm, p, 0.04)
            box(f"{n}_part", (hs * 0.9, 0.12, 0.16), (-0.05, -hs * 0.42, top - 0.04), hm, p, 0.06, rot=(0, math.radians(10), 0))
            sphere(f"{n}_bun", 0.25, (0, hs * 0.5, top - 0.05), hm, p)
        elif style == "curly":  # grandma
            random.seed(7)
            for i in range(26):
                a = random.uniform(0, 2 * math.pi); r = random.uniform(0.25, 0.5)
                x = math.cos(a) * r; y = math.sin(a) * r * 0.9 + 0.08
                sphere(f"{n}_curl{i}", random.uniform(0.17, 0.22), (x, y, top + random.uniform(-0.1, 0.12)), hm, p, seg=12)
            for side, x in (("L", -0.52), ("R", 0.52)):
                for j in range(3):
                    sphere(f"{n}_curl{side}{j}", 0.17, (x, 0.05 + j * 0.12, top - 0.25 - j * 0.12), hm, p, seg=12)
        elif style == "side":  # grandpa: white swept hair
            box(f"{n}_hair_top", (hs * 1.0, hs * 0.95, 0.28), (0, 0.06, top), hm, p, 0.12)
            sphere(f"{n}_hair_wave", 0.3, (-0.15, -0.2, top + 0.08), hm, p, scale=(1.6, 1.0, 0.7))
            for side, x in (("L", -hs * 0.5), ("R", hs * 0.5)):
                box(f"{n}_hair_side{side}", (0.12, hs * 0.75, 0.5), (x, 0.08, top - 0.25), hm, p, 0.05)
        elif style == "bald":  # sad customer: tufts at sides
            for side, x in (("L", -hs * 0.5), ("R", hs * 0.5)):
                box(f"{n}_tuft{side}", (0.12, hs * 0.6, 0.32), (x, 0.12, top - 0.3), hm, p, 0.05)
        elif style == "pigtails":
            box(f"{n}_hair_cap", (hs * 1.04, hs * 0.98, 0.3), (0, 0.04, top), hm, p, 0.13)
            box(f"{n}_bangs", (hs * 0.95, 0.12, 0.22), (0, -hs * 0.43, top - 0.06), hm, p, 0.06)
            box(f"{n}_hair_back", (hs * 1.04, 0.3, 0.6), (0, hs * 0.38, top - 0.25), hm, p, 0.12)
            tie = mat(f"{n}_tie", hexc(self.spec.get("tie_color", "#F2C230")))
            for side, x in (("L", -1), ("R", 1)):
                sphere(f"{n}_tail{side}", 0.24, (x * 0.68, 0.1, top + 0.05), hm, p, scale=(1.3, 1.0, 0.9))
                sphere(f"{n}_tie{side}", 0.08, (x * 0.48, 0.1, top + 0.05), tie, p)
        elif style == "short":
            box(f"{n}_hair_top", (hs * 1.04, hs * 0.98, 0.28), (0, 0.04, top), hm, p, 0.12)

    def build_accessory(self, acc, hs):
        n = self.name; p = self.head; face = self.face
        if acc == "glasses":
            g = mat("glasses", hexc("#8A8A8A"), rough=0.2, metallic=1.0)
            for side, x in (("L", -0.2), ("R", 0.2)):
                arc_ribbon(f"{n}_lens{side}", 0.12, 0, 360, 0.025, g, face, (x, -0.01, 0.08), n=28)
            box(f"{n}_bridge", (0.12, 0.01, 0.02), (0, -0.01, 0.1), g, face, 0.0)
        elif acc == "moustache_white":
            w = mat(f"{n}_must", hexc("#F2F2F2"))
            sphere(f"{n}_mustL", 0.14, (-0.12, -0.03, -0.06), w, face, scale=(1.3, 0.4, 0.6))
            sphere(f"{n}_mustR", 0.14, (0.12, -0.03, -0.06), w, face, scale=(1.3, 0.4, 0.6))
        elif acc == "moustache_handlebar":
            k = mat(f"{n}_must", hexc("#1A1A1A"))
            sphere(f"{n}_mustL", 0.16, (-0.15, -0.03, -0.06), k, face, scale=(1.4, 0.4, 0.55))
            sphere(f"{n}_mustR", 0.16, (0.15, -0.03, -0.06), k, face, scale=(1.4, 0.4, 0.55))
            sphere(f"{n}_curlL", 0.07, (-0.36, -0.03, 0.02), k, face)
            sphere(f"{n}_curlR", 0.07, (0.36, -0.03, 0.02), k, face)
        elif acc == "chef_hat":
            w = mat("chef_white", hexc("#FAFAFA"), rough=0.7, coat=0.1)
            top = 0.55 + hs * 0.47
            cyl(f"{n}_hatband", hs * 0.55, 0.35, (0, 0, top + 0.1), w, p, seg=32)
            for i, (x, y) in enumerate(((0, 0), (-0.25, 0.1), (0.25, 0.1), (0, -0.2), (0, 0.25))):
                sphere(f"{n}_puff{i}", 0.38, (x, y, top + 0.55), w, p, scale=(1, 1, 0.8))

    def build_robot(self):
        n = self.name
        white = mat("robot_white", hexc("#F4F4F2"), rough=0.2, coat=1.0)
        grey = mat("robot_grey", hexc("#9AA0A6"), rough=0.3, metallic=0.6)
        screen = mat("robot_screen", hexc("#0B0E12"), rough=0.15, coat=1.0)
        eye = mat("robot_eye", hexc("#4FD8FF"), emit=hexc("#4FD8FF"), emit_strength=6.0)
        self.hips = empty(f"{n}_hips", (0, 0, 0.0), self.root)
        for i, x in enumerate((-0.45, 0.45)):
            cyl(f"{n}_wheel{i}", 0.25, 0.2, (x, 0, 0.25), mat("tyre", hexc("#222")), self.hips, rot=(0, math.radians(90), 0))
        box(f"{n}_base", (1.3, 1.0, 0.4), (0, 0, 0.55), grey, self.hips, 0.1)
        self.torso = empty(f"{n}_torso", (0, 0, 0.75), self.hips)
        box(f"{n}_body", (1.25, 0.95, 1.0), (0, 0, 0.5), white, self.torso, 0.25)
        bt = mat("robot_bow", hexc("#C8202A"))
        box(f"{n}_bowL", (0.22, 0.1, 0.18), (-0.12, -0.5, 0.92), bt, self.torso, 0.05, rot=(0, math.radians(15), 0))
        box(f"{n}_bowR", (0.22, 0.1, 0.18), (0.12, -0.5, 0.92), bt, self.torso, 0.05, rot=(0, math.radians(-15), 0))
        self.arms = {}
        for side, x in (("L", -0.75), ("R", 0.75)):
            piv = empty(f"{n}_arm{side}", (x, 0, 0.75), self.torso)
            box(f"{n}_arm{side}_m", (0.22, 0.3, 0.65), (0, 0, -0.3), grey, piv, 0.08)
            hand = empty(f"{n}_hand{side}", (0, -0.05, -0.65), piv)
            sphere(f"{n}_hand{side}_m", 0.13, (0, 0, 0), white, hand)
            self.arms[side] = piv
            self.props[f"hand{side}"] = hand
        self.head = empty(f"{n}_head", (0, 0, 1.05), self.torso)
        box(f"{n}_head_m", (1.15, 0.9, 0.85), (0, 0, 0.45), white, self.head, 0.25)
        box(f"{n}_screen", (0.95, 0.05, 0.62), (0, -0.44, 0.45), screen, self.head, 0.12)
        for side, x in (("L", -1), ("R", 1)):
            cyl(f"{n}_ear{side}", 0.14, 0.12, (x * 0.6, 0, 0.45), grey, self.head, rot=(0, math.radians(90), 0))
        self.face = empty(f"{n}_face", (0, -0.475, 0.45), self.head)
        self.mouths = {}
        for k, (sx, sz) in {"smile": (0.09, 0.11), "grin": (0.1, 0.06), "open": (0.1, 0.14), "flat": (0.11, 0.03),
                            "frown": (0.09, 0.07), "worried": (0.08, 0.09), "sad": (0.09, 0.05), "shock": (0.11, 0.15),
                            "smirk": (0.1, 0.08), "talk": (0.09, 0.11)}.items():
            objs = []
            for side, x in (("L", -0.2), ("R", 0.2)):
                objs.append(disc(f"{n}_eye_{k}{side}", sx, sz, eye, self.face, (x, 0, 0.02)))
            self.mouths[k] = objs
        self.brows = {"neutral": [], "raised": [], "worried": [], "angry": []}
        self.extra_toggle = {}
        self.legs = {}

    # ------------------------------------------------------------------ posing helpers
    def all_toggle_objs(self):
        out = []
        for v in list(self.mouths.values()) + list(self.brows.values()) + list(self.extra_toggle.values()):
            out += v
        return list({o.name: o for o in out}.values())


# ----------------------------------------------------------------------------- props
def make_props():
    P = {}
    steel = mat("steel", hexc("#C8CCD0"), rough=0.18, metallic=1.0)
    white_cer = mat("ceramic", hexc("#F7F5EF"), rough=0.15, coat=1.0)
    dough = mat("dough", hexc("#F3E6CF"), rough=0.55, coat=0.2)
    bamboo = mat("bamboo", hexc("#C99A5B"), rough=0.6, coat=0.1)
    laptop_al = mat("laptop", hexc("#B9BDC2"), rough=0.25, metallic=0.8)
    paper = mat("paper", hexc("#F5F1E6"), rough=0.8, coat=0.0)

    def group(name):
        return empty(f"prop_{name}", (0, 0, -100))

    g = group("tray")  # tray of dumplings, held at hand height
    cyl("tray_plate", 0.75, 0.06, (0, -0.55, 0), steel, g)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        r = 0 if i == 0 else 0.42
        sphere(f"tray_dump{i}", 0.2, (math.cos(a) * r, -0.55 + math.sin(a) * r, 0.12), dough, g, scale=(1, 1, 0.8), seg=14)
    P["tray"] = g

    g = group("carafe")
    cyl("carafe_body", 0.22, 0.75, (0, -0.25, 0.05), steel, g)
    cone("carafe_top", 0.22, 0.1, 0.18, (0, -0.25, 0.5), steel, g)
    box("carafe_handle", (0.06, 0.05, 0.5), (0, 0.0, 0.1), mat("black_plastic", hexc("#202020")), g, 0.02)
    P["carafe"] = g

    g = group("teapot")
    sphere("teapot_body", 0.3, (0, -0.3, 0.05), white_cer, g, scale=(1, 1, 0.8))
    cyl("teapot_spout", 0.05, 0.35, (0.32, -0.3, 0.12), white_cer, g, rot=(0, math.radians(50), 0))
    P["teapot"] = g

    g = group("cards")  # flashcards
    for i in range(3):
        box(f"card{i}", (0.45, 0.02, 0.3), (0.03 * i, -0.2 - 0.01 * i, 0.1 + 0.02 * i), paper, g, 0.01)
    P["cards"] = g

    g = group("note")  # receipt / note / letter
    box("note_m", (0.3, 0.01, 0.42), (0, -0.2, 0.1), paper, g, 0.005)
    P["note"] = g

    g = group("letter")
    box("letter_env", (0.6, 0.02, 0.4), (0, -0.25, 0.15), mat("envelope", hexc("#F0E3C2"), rough=0.7), g, 0.01)
    box("letter_seal", (0.12, 0.01, 0.12), (0, -0.265, 0.15), mat("seal", hexc("#8E1B22")), g, 0.02)
    P["letter"] = g

    g = group("laptop")  # sits on table, origin at base
    box("lap_base", (1.1, 0.75, 0.05), (0, 0, 0.03), laptop_al, g, 0.02)
    lid = box("lap_lid", (1.1, 0.05, 0.72), (0, 0.38, 0.38), laptop_al, g, 0.02, rot=(math.radians(-15), 0, 0))
    scr = mat("laptop_screen", hexc("#CFE6FF"), emit=hexc("#CFE6FF"), emit_strength=2.5)
    box("lap_screen", (1.0, 0.01, 0.62), (0, 0.345, 0.38), scr, g, 0.0, rot=(math.radians(-15), 0, 0))
    sphere("lap_logo", 0.05, (0, 0.41, 0.4), mat("logo_grey", hexc("#E5E5E5")), g)
    P["laptop"] = g
    # screen light (glow on face)
    ld = bpy.data.lights.new("laptop_glow", "AREA"); ld.energy = 0; ld.color = (0.75, 0.87, 1.0); ld.size = 0.8
    lo = bpy.data.objects.new("laptop_glow", ld); _link(lo, g)
    lo.location = (0, 0.3, 0.45); lo.rotation_euler = (math.radians(-75), 0, 0)
    P["laptop_light"] = lo

    g = group("plates")  # tall stack of empty plates
    for i in range(9):
        cyl(f"plate{i}", 0.5, 0.05, (0, 0, 0.04 + i * 0.07), white_cer, g, bevel=0.02)
    P["plates"] = g

    g = group("plate")  # plate of dumplings on a table
    cyl("plate_m", 0.55, 0.05, (0, 0, 0.03), white_cer, g, bevel=0.02)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        sphere(f"pdump{i}", 0.17, (math.cos(a) * 0.28, math.sin(a) * 0.28, 0.14), dough, g, scale=(1, 1, 0.8), seg=14)
    P["plate"] = g

    g = group("steamer")
    cyl("steamer_m", 0.5, 0.3, (0, 0, 0.15), bamboo, g)
    P["steamer"] = g

    g = group("jacket")  # blue jacket draped (used in ep4)
    box("jacket_drape", (1.6, 0.9, 0.12), (0, 0, 0), mat("TEEN_jacket", hexc("#2F6BD8")), g, 0.06, rot=(math.radians(10), 0, 0))
    P["jacket"] = g

    g = group("bowtie_prop")
    bt = mat("bowtie_prop_m", hexc("#B3202A"))
    box("bp_L", (0.22, 0.08, 0.18), (-0.12, -0.2, 0.1), bt, g, 0.04)
    box("bp_R", (0.22, 0.08, 0.18), (0.12, -0.2, 0.1), bt, g, 0.04)
    P["bowtie"] = g

    g = group("teacups")
    for i, x in enumerate((-0.4, 0.4)):
        cyl(f"cup{i}", 0.13, 0.18, (x, 0, 0.09), white_cer, g)
    P["teacups"] = g
    return P


# ----------------------------------------------------------------------------- set
MARKS = {}

def mark(name, x, y, rot=0, pose="stand", z=0.0):
    MARKS[name] = {"pos": (x, y, z), "rot": rot, "pose": pose}

def build_restaurant(school="IVY HALL"):
    """Cozy family Chinese restaurant diorama. Returns dict of light groups."""
    wood = mat("wood", hexc("#6B3E22"), rough=0.45, coat=0.4)
    wood_dark = mat("wood_dark", hexc("#3E2314"), rough=0.5, coat=0.3)
    wall = mat("wall", hexc("#B0906E"), rough=0.8, coat=0.0)
    floor = mat("floor", hexc("#8A5A3A"), rough=0.35, coat=0.5)
    vinyl = mat("vinyl", hexc("#B5161E"), rough=0.22, coat=0.9)
    table = mat("table", hexc("#7A4A2A"), rough=0.3, coat=0.7)
    ceiling = mat("ceiling", hexc("#E3CFAE"), rough=0.9, coat=0.0)
    red_paper = mat("lantern", hexc("#D21F1F"), rough=0.6, coat=0.0, emit=hexc("#FF5A2A"), emit_strength=2.0)
    gold = mat("gold", hexc("#D9A441"), rough=0.3, metallic=0.9)
    scroll = mat("scroll", hexc("#B01C1C"), rough=0.7, coat=0.0)
    navy = mat("pennant", hexc("#173A73"), rough=0.6, coat=0.0)
    white_txt = mat("pennant_txt", hexc("#F2F2F2"), rough=0.6, coat=0.0)
    kitchen = mat("kitchen_tile", hexc("#D7D9D4"), rough=0.3, coat=0.5)
    steelk = mat("steel_k", hexc("#9EA3A8"), rough=0.25, metallic=0.9)

    S = {}
    box("floor", (40, 30, 0.2), (0, -3, -0.1), floor, bevel=0)
    # planks
    for i in range(-20, 21, 2):
        box(f"plank{i}", (0.03, 30, 0.01), (i, -3, 0.005), wood_dark, bevel=0)
    box("ceiling", (40, 30, 0.2), (0, -3, 12.1), ceiling, bevel=0)
    box("wall_back", (40, 0.3, 12), (0, 8.15, 6), wall, bevel=0)
    box("wall_left", (0.3, 30, 12), (-14.15, -3, 6), wall, bevel=0)
    box("wall_right", (0.3, 30, 12), (14.15, -3, 6), wall, bevel=0)
    box("wainscot_back", (40, 0.1, 3.2), (0, 7.95, 1.6), wood, bevel=0)
    box("wainscot_left", (0.1, 30, 3.2), (-13.95, -3, 1.6), wood, bevel=0)
    box("wainscot_right", (0.1, 30, 3.2), (13.95, -3, 1.6), wood, bevel=0)
    box("rail_back", (40, 0.2, 0.15), (0, 7.9, 3.25), wood_dark, bevel=0.03)
    # kitchen pass-through window (back wall, right of centre)
    kx = 4.0
    box("kitchen_frame", (5.6, 0.5, 3.0), (kx, 7.85, 5.0), wood_dark, bevel=0.05)
    box("kitchen_hole", (5.0, 1.2, 2.5), (kx, 7.85, 5.0), mat("dark_void", hexc("#000000")), bevel=0)
    box("kitchen_back", (6, 0.2, 5), (kx, 11.5, 5.0), kitchen, bevel=0)
    box("kitchen_hood", (5.0, 2.0, 0.5), (kx, 10.5, 7.2), steelk, bevel=0.05)
    box("kitchen_counter", (5.6, 1.0, 0.2), (kx, 7.4, 3.55), wood, bevel=0.05)
    for i in range(3):
        cyl(f"bowlstack{i}", 0.35, 0.18, (kx - 2.0, 8.6, 3.85 + i * 0.2), mat("ceramic", hexc("#F7F5EF")))
    S["kitchen_x"] = kx
    # (actually cut the hole: hide the void box so we see through to the kitchen)
    bpy.data.objects["kitchen_hole"].hide_render = True
    bpy.data.objects["wall_back"].modifiers.new("cut", "BOOLEAN").object = bpy.data.objects["kitchen_hole"]
    bpy.data.objects["kitchen_frame"].modifiers.new("cut", "BOOLEAN").object = bpy.data.objects["kitchen_hole"]
    # entrance door (back wall, far right)
    box("door_frame", (3.2, 0.4, 6.6), (11.0, 7.9, 3.3), wood_dark, bevel=0.05)
    box("door", (2.6, 0.3, 6.0), (11.0, 7.85, 3.0), mat("door", hexc("#4A2A18"), rough=0.4), bevel=0.04)
    box("door_glass", (1.6, 0.32, 2.4), (11.0, 7.85, 4.3), mat("glass", hexc("#1A2A3A"), rough=0.05, coat=1.0, emit=hexc("#2A3F5A"), emit_strength=0.6), bevel=0.02)
    # scrolls & paintings
    for i, x in enumerate((-11.5, -2.0, 8.0)):
        box(f"scroll{i}", (0.9, 0.05, 2.6), (x, 7.95, 6.3), scroll, bevel=0.01)
        for j in range(4):
            box(f"scroll{i}_c{j}", (0.35, 0.02, 0.35), (x, 7.92, 7.2 - j * 0.6), mat("ink_gold", hexc("#E7C66A")), bevel=0)
    for i, x in enumerate((-6.5, 0.8)):
        box(f"paint{i}", (2.8, 0.1, 1.8), (x, 7.95, 6.6), gold, bevel=0.03)
        box(f"paint{i}_c", (2.5, 0.12, 1.5), (x, 7.95, 6.6), mat("painting", hexc("#7E9C8A"), rough=0.8, coat=0), bevel=0)
        box(f"paint{i}_m", (1.4, 0.13, 0.6), (x - 0.3, 7.95, 6.3), mat("mountain", hexc("#4D6B5B"), rough=0.8, coat=0), bevel=0, rot=(0, math.radians(25), 0))
    # pillar with pennant (family booth landmark)
    px, py = -8.6, 3.6
    box("pillar", (1.0, 1.0, 12), (px, py, 6), wood, bevel=0.04)
    vs = [(0, 0, 0.55), (2.6, 0, 0.0), (0, 0, -0.55)]
    mesh_from("pennant", vs, [(0, 1, 2)], navy, None, (px + 0.5, py - 0.52, 5.6), solidify=0.02)
    text3d("pennant_text", school, (px + 1.2, py - 0.56, 5.6), white_txt, size=0.32, extrude=0.005)
    S["pennant"] = (px, py)

    # booths: (name, x, y) table centre; benches on +y (facing camera) and -y (facing away)
    def booth(name, x, y, w=4.6):
        box(f"{name}_table", (w - 0.6, 2.2, 0.15), (x, y, 2.0), table, bevel=0.05)
        box(f"{name}_tleg", (0.4, 0.4, 1.9), (x, y, 1.0), wood_dark, bevel=0.03)
        for side, dy, face in (("back", 1.9, 1), ("front", -1.9, -1)):
            box(f"{name}_{side}_seat", (w, 1.4, 0.5), (x, y + dy, 1.0), vinyl, bevel=0.12)
            box(f"{name}_{side}_rest", (w, 0.5, 2.6), (x, y + dy + face * 0.85, 2.3), vinyl, bevel=0.18)
            box(f"{name}_{side}_base", (w, 1.4, 0.75), (x, y + dy, 0.38), wood_dark, bevel=0.04)
            for k in range(5):  # tufting
                sphere(f"{name}_{side}_tuft{k}", 0.05, (x - w / 2 + 0.5 + k * (w - 1) / 4, y + dy + face * 0.6, 2.6), mat("tuft", hexc("#7A0E14")))
        mark(f"{name}_back_l", x - 1.1, y + 1.75, 0, "sit")
        mark(f"{name}_back_c", x, y + 1.75, 0, "sit")
        mark(f"{name}_back_r", x + 1.1, y + 1.75, 0, "sit")
        mark(f"{name}_front_l", x - 1.1, y - 1.75, 180, "sit")
        mark(f"{name}_front_r", x + 1.1, y - 1.75, 180, "sit")
        mark(f"{name}_table", x, y, 0, "prop", 2.08)
        mark(f"{name}_aisle", x + w / 2 + 0.9, y - 0.6, -60)
    booth("family", -5.0, 3.6)
    booth("b2", 3.5, 3.6)
    booth("b3", -5.0, -4.2)
    booth("b4", 3.5, -4.2)
    mark("window", kx, 8.9, 0, "stand", 1.0)  # behind the kitchen pass, lifted so head shows
    mark("door_in", 11.0, 6.4, 0)
    mark("door_out", 11.0, 10.5, 0)
    mark("aisle_mid", -0.7, 0.0, 0)
    mark("aisle_front", -0.7, -2.5, 0)
    mark("aisle_kitchen", 0.5, 6.2, 0)
        # lone table (for the sad customer) + chairs
    box("lone_table_top", (2.2, 2.2, 0.12), (9.0, -1.0, 2.0), table, bevel=0.04)
    box("lone_table_leg", (0.3, 0.3, 1.9), (9.0, -1.0, 1.0), wood_dark)
    for i, (cx, cy) in enumerate(((9.0, 0.6), (9.0, -2.6))):
        box(f"chair{i}_seat", (1.2, 1.2, 0.15), (cx, cy, 1.0), wood, bevel=0.03)
        for lx in (-0.5, 0.5):
            for ly in (-0.5, 0.5):
                box(f"chair{i}_leg{lx}{ly}", (0.12, 0.12, 1.0), (cx + lx, cy + ly, 0.5), wood_dark, bevel=0)
    box("chair0_back", (1.2, 0.15, 1.6), (9.0, 1.2, 1.9), wood, bevel=0.03)
    mark("lone_seat", 9.0, 0.55, 0, "sit")
    mark("lone_table", 9.0, -1.0, 0, "prop", 2.08)
    mark("lone_opposite", 9.0, -2.6, 180, "sit")
    mark("lone_side", 7.4, -1.0, 90)
    mark("door_inside", 10.2, 4.5, 0)
    mark("center_front", 0.0, -6.0, 0)
    mark("family_side", -1.7, 3.0, -90)
    # lanterns
    lanterns = []
    random.seed(3)
    for i, (x, y) in enumerate([(-10, 5), (-5.5, 5.5), (-1.5, 4.5), (2.5, 5.5), (7, 4.5), (11, 5.5),
                                (-10, 0), (-6, -1), (-1, 0.5), (4, -0.5), (8.5, 0.5), (12, -1),
                                (-9, -5), (-4, -6), (1, -5), (6, -6), (11, -5)]):
        z = 9.6 + random.uniform(-0.4, 0.4)
        cyl(f"lan{i}_cord", 0.02, 12.2 - z - 0.8, (x, y, (12.2 + z + 0.8) / 2), mat("cord", hexc("#2A1A10")))
        sphere(f"lan{i}", 0.75, (x, y, z), red_paper, scale=(1, 1, 0.85))
        cyl(f"lan{i}_capT", 0.32, 0.1, (x, y, z + 0.62), gold)
        cyl(f"lan{i}_capB", 0.32, 0.1, (x, y, z - 0.62), gold)
        cyl(f"lan{i}_tassel", 0.09, 0.6, (x, y, z - 1.0), gold)
        ld = bpy.data.lights.new(f"lanL{i}", "POINT"); ld.color = (1.0, 0.55, 0.3); ld.shadow_soft_size = 0.6
        lo = bpy.data.objects.new(f"lanL{i}", ld); lo.location = (x, y, z - 0.9); _link(lo)
        lanterns.append(lo)
    S["lanterns"] = lanterns
    # key / fill lights
    def area(name, loc, rot, size, color):
        ld = bpy.data.lights.new(name, "AREA"); ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld); lo.location = loc; lo.rotation_euler = rot; _link(lo)
        return lo
    S["key"] = area("key", (-4, -12, 10), (math.radians(55), 0, math.radians(-20)), 10, (1.0, 0.78, 0.55))
    S["fill"] = area("fill", (8, -10, 6), (math.radians(65), 0, math.radians(30)), 12, (1.0, 0.85, 0.7))
    S["kitchen_light"] = area("kitchen_light", (kx, 10.0, 7.0), (0, 0, 0), 4, (1.0, 0.95, 0.85))
    S["moon"] = area("moon", (0, -8, 11), (math.radians(40), 0, 0), 20, (0.35, 0.55, 1.0))
    S["door_light"] = area("door_light", (11, 6.0, 7.5), (0, 0, 0), 2, (1.0, 0.92, 0.75))
    return S


def set_lighting(S, mode, focus_lantern=None):
    """mode: 'day' | 'night' | 'dawn'. Returns nothing; sets light energies + world."""
    w = bpy.context.scene.world
    bg = w.node_tree.nodes["Background"]
    if mode == "day":
        for lo in S["lanterns"]:
            lo.data.energy = 120
        S["key"].data.energy = 2600; S["fill"].data.energy = 900
        S["kitchen_light"].data.energy = 900; S["moon"].data.energy = 0; S["door_light"].data.energy = 0
        bg.inputs[0].default_value = (0.35, 0.22, 0.14, 1); bg.inputs[1].default_value = 0.35
        mat("lantern", None).node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.0
    elif mode == "night":
        for i, lo in enumerate(S["lanterns"]):
            lo.data.energy = 260 if i == (focus_lantern if focus_lantern is not None else 1) else 0
        S["key"].data.energy = 0; S["fill"].data.energy = 260   # faint warm fill keeps faces readable
        S["kitchen_light"].data.energy = 0; S["moon"].data.energy = 1500; S["door_light"].data.energy = 0
        bg.inputs[0].default_value = (0.05, 0.08, 0.18, 1); bg.inputs[1].default_value = 0.45
        mat("lantern", None).node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
    elif mode == "doorway":  # night + light spilling from the door
        set_lighting(S, "night", focus_lantern)
        S["door_light"].data.energy = 1500


# ----------------------------------------------------------------------------- scene setup
def reset_scene(res=(1280, 720), fps=12, engine="EEVEE", samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear(); MARKS.clear()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    if engine == "CYCLES":
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        if os.environ.get("BRICK_GPU"):  # opt-in: OPTIX/CUDA/HIP/METAL, falls back to CPU if none works
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
                try:
                    prefs.compute_device_type = kind
                    prefs.get_devices()
                    gpus = [d for d in prefs.devices if d.type == kind]
                except Exception:
                    continue
                if gpus:
                    for d in prefs.devices:
                        d.use = d.type == kind
                    sc.cycles.device = "GPU"
                    print("Cycles GPU:", kind, [d.name for d in gpus])
                    break
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 4
    else:
        for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                sc.render.engine = eng
                break
            except TypeError:
                continue
        try:
            sc.eevee.taa_render_samples = samples
        except Exception:
            pass
    # (enum listing is unreliable in the bpy wheel, so set directly and fall back)
    for vt in (os.environ.get("BRICK_VIEW", "Khronos PBR Neutral"), "AgX", "Filmic"):
        try:
            sc.view_settings.view_transform = vt; break
        except TypeError:
            continue
    try:
        sc.view_settings.look = os.environ.get("BRICK_LOOK", "AgX - Punchy" if sc.view_settings.view_transform == "AgX" else "None")
    except TypeError:
        pass
    print("color:", sc.view_settings.view_transform, sc.view_settings.look)
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("World"); w.use_nodes = True; sc.world = w
    cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); _link(cam)
    sc.camera = cam
    cam_d.dof.use_dof = True
    cam_d.sensor_width = 36
    tgt = empty("cam_target")
    tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    cam_d.dof.focus_object = tgt
    return cam, tgt
