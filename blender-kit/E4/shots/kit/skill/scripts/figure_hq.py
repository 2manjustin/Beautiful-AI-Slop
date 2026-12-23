"""figure_hq.py — high-detail brick-toy minifigure (v2).

Same rig interface as brick_engine.Figure (root, hips, legs, torso, arms, head, face, mouths, brows,
extra_toggle, props['handL'/'handR'], robot), but with:
  - heavily rounded molded parts (multi-segment bevels), tapered torso, rounded shoulders
  - sculpted metaball hair (quiff, bun, curls, swept, pigtails)
  - clothing detail: open jacket with lapels, chest pockets, zipper, gold cuff stripes, collar,
    cardigan knit + buttons, tweed, apron with pocket, jeans seams, two-tone sneakers
  - C-shaped claw hands, printed oval eyes with glints, curved brows, blush, wrinkles
  - fabric / knit / tweed micro-bump materials, glossy ABS plastic with coat
"""
import math, random
import bpy, bmesh
import brick_engine as E
from brick_engine import empty, sphere, cyl, disc, arc_ribbon, hexc, _link

_TEX = {}


def tmat(name, color, kind="plastic", rough=None, coat=None):
    """Material with procedural micro-surface. kind: plastic|fabric|knit|tweed|denim|skin|metal|print"""
    key = f"{name}|{kind}"
    if key in _TEX:
        return _TEX[key]
    c = hexc(color) if isinstance(color, str) else color
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = tuple(c) + (1,)
    presets = {"plastic": (0.22, 0.7), "skin": (0.3, 0.55), "fabric": (0.62, 0.08), "knit": (0.75, 0.0),
               "tweed": (0.7, 0.05), "denim": (0.55, 0.12), "metal": (0.2, 0.3), "print": (0.35, 0.35), "hair": (0.42, 0.25)}
    r0, c0 = presets.get(kind, (0.3, 0.5))
    b.inputs["Roughness"].default_value = r0 if rough is None else rough
    b.inputs["Coat Weight"].default_value = c0 if coat is None else coat
    if kind == "metal":
        b.inputs["Metallic"].default_value = 1.0
    if kind == "skin":
        b.inputs["Subsurface Weight"].default_value = 0.08
        b.inputs["Subsurface Radius"].default_value = (0.3, 0.12, 0.08)
    if kind in ("fabric", "knit", "tweed", "denim", "plastic", "skin", "hair"):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bump = nt.nodes.new("ShaderNodeBump")
        if kind == "hair":  # sculpted strand grooves
            tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type = "BANDS"; tex.bands_direction = "X"
            tex.inputs["Scale"].default_value = 9; tex.inputs["Distortion"].default_value = 6
            tex.inputs["Detail"].default_value = 2; strength = 0.22
        elif kind == "knit":
            tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type = "BANDS"; tex.bands_direction = "X"
            tex.inputs["Scale"].default_value = 28; tex.inputs["Distortion"].default_value = 3
            strength = 0.35
        elif kind == "tweed":
            tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type = "BANDS"; tex.bands_direction = "DIAGONAL"
            tex.inputs["Scale"].default_value = 45; tex.inputs["Distortion"].default_value = 1.5
            tex.inputs["Detail"].default_value = 4; strength = 0.3
            # colour variation
            ramp = nt.nodes.new("ShaderNodeMixRGB"); ramp.blend_type = "MULTIPLY"; ramp.inputs[0].default_value = 0.35
            ramp.inputs[1].default_value = tuple(c) + (1,)
            nt.links.new(tex.outputs["Fac"], ramp.inputs[2]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
        elif kind == "denim":
            tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type = "BANDS"; tex.bands_direction = "DIAGONAL"
            tex.inputs["Scale"].default_value = 60; strength = 0.12
        elif kind == "fabric":
            tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 220
            tex.inputs["Detail"].default_value = 6; strength = 0.1
        else:  # plastic / skin: very subtle molding imperfection
            tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 18
            tex.inputs["Detail"].default_value = 2; strength = 0.015
        nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
        out = tex.outputs["Fac"] if "Fac" in tex.outputs else tex.outputs[0]
        nt.links.new(out, bump.inputs["Height"])
        bump.inputs["Strength"].default_value = strength
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _TEX[key] = m
    return m


def rbox(name, size, loc, material, parent=None, bevel=0.1, seg=4, rot=(0, 0, 0), taper=None):
    """Rounded box. taper=(top_x_scale, top_y_scale) narrows the top face."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        if taper and v.co.z > 0:
            v.co.x *= taper[0]; v.co.y *= taper[1]
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(material)
    _link(o, parent)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = "NONE"
        md.harden_normals = False
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def torus_arc(name, R, r, arc, material, parent, loc=(0, 0, 0), rot=(0, 0, 0), nu=24, nv=12):
    """Partial torus in the XY plane (around Z) spanning `arc` degrees, centred on -Y opening (+Y gap)."""
    verts, faces = [], []
    a0 = math.radians(90 + (360 - arc) / 2)
    for i in range(nu + 1):
        a = a0 + math.radians(arc) * i / nu
        cx, cy = R * math.cos(a), R * math.sin(a)
        for j in range(nv):
            b = 2 * math.pi * j / nv
            d = R + r * math.cos(b)
            verts.append((d * math.cos(a), d * math.sin(a), r * math.sin(b)))
    for i in range(nu):
        for j in range(nv):
            a = i * nv + j; b_ = i * nv + (j + 1) % nv
            faces.append((a, b_, b_ + nv, a + nv))
    # caps
    faces.append(tuple(range(nv))[::-1]); faces.append(tuple(range(nu * nv, nu * nv + nv)))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(material); _link(o, parent)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def meta(name, parent, material, balls, resolution=0.03, threshold=None, smooth=8):
    """Fused sculpted blob (hair, moustache, chef hat): union of ellipsoids -> voxel remesh -> smooth.
    balls: list of (x, y, z, radius[, (sx, sy, sz)]) where s* scale the radius per axis."""
    bm = bmesh.new()
    for bl in balls:
        x, y, z, rad = bl[:4]
        sx, sy, sz = bl[4] if len(bl) > 4 else (1, 1, 1)
        ret = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=rad)
        for v in ret["verts"]:
            v.co.x = v.co.x * sx + x; v.co.y = v.co.y * sy + y; v.co.z = v.co.z * sz + z
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.data.materials.append(material)
    _link(o, parent)
    rm = o.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = resolution; rm.use_smooth_shade = True
    sm = o.modifiers.new("smooth", "CORRECTIVE_SMOOTH"); sm.iterations = smooth; sm.factor = 0.6
    sm.use_only_smooth = True
    return o


class Figure:
    def __init__(self, name, spec):
        self.name = name; self.spec = spec
        self.scale = spec.get("scale", 1.0)
        self.robot = spec.get("type") == "robot"
        self.mouths, self.brows, self.props, self.extra_toggle = {}, {}, {}, {}
        self.legs, self.arms = {}, {}
        self.root = empty(f"{name}_root"); self.root.scale = (self.scale,) * 3
        if self.robot:
            self._robot()
        else:
            self._human()

    def c(self, key, default):
        v = self.spec.get(key, default)
        return v if isinstance(v, str) else default

    # ------------------------------------------------------------------ human (v3: matches the reference sheet)
    # Proportions (feet at z=0): shoes 0-0.28, legs to 1.78, hips 1.75-2.05, torso 2.05-3.55,
    # head 3.67-4.67 (centre ~4.17), hair to ~5.0. Arms are square blocks flush with the torso.
    def _human(self):
        s, n = self.spec, self.name
        skin = tmat(f"{n}_skin", self.c("skin", "#F2C29B"), "skin")
        shirt_kind = s.get("shirt_kind", "fabric")
        shirt = tmat(f"{n}_shirt", self.c("shirt", "#FFFFFF"), shirt_kind)
        pants = tmat(f"{n}_pants", self.c("pants", "#2B3F6B"), s.get("pants_kind", "fabric"))
        jacket = tmat(f"{n}_jacket", self.c("jacket_c", "#2F6BD8"), s.get("jacket_kind", "fabric")) if s.get("jacket") else None
        inner = tmat(f"{n}_inner", self.c("inner", "#F4F4F0"), "fabric")
        shoe = tmat(f"{n}_shoe", self.c("shoes", "#1C1C1C"), "plastic")
        sole = tmat(f"{n}_sole", self.c("sole", "#F0F0F0" if s.get("sneakers") else "#151515"), "plastic", rough=0.45)
        seam = tmat(f"{n}_seam", self.c("seam", "#000000"), "print", rough=0.7, coat=0.0)
        seam.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
        tw, td, th = 1.34, 0.76, 1.4
        FL = 1.2          # leg length (reference sheets: legs ~1.08x torso width incl. shoes)
        hips_z = FL + 0.35

        # ---- hips + legs
        self.hips = empty(f"{n}_hips", (0, 0, hips_z), self.root); self.hips_z = hips_z
        rbox(f"{n}_pelvis", (tw - 0.18, td, 0.3), (0, 0, 0.05), pants, self.hips, 0.05, seg=3)
        if s.get("belt"):
            rbox(f"{n}_belt", (tw + 0.02, td + 0.02, 0.1), (0, 0, 0.14), tmat(f"{n}_beltc", self.c("belt", "#3A2416"), "plastic"), self.hips, 0.02)
            rbox(f"{n}_buckle", (0.2, 0.04, 0.12), (0, -td / 2 - 0.01, 0.14), tmat("gold_buckle", "#C9A24A", "metal"), self.hips, 0.02)
        for side, sx in (("L", -1), ("R", 1)):
            piv = empty(f"{n}_leg{side}", (sx * 0.29, 0, -0.07), self.hips)
            leg_h = FL if not s.get("capri") else FL - 0.22
            rbox(f"{n}_leg{side}_m", (0.56, td - 0.02, leg_h), (0, 0, -leg_h / 2 - 0.02), pants, piv, 0.05, seg=3)
            if s.get("capri"):
                rbox(f"{n}_ankle{side}", (0.5, 0.56, 0.26), (0, 0, -(FL - 0.07)), skin, piv, 0.04)
            if s.get("pants_kind") == "denim":  # jeans seams + front pocket line
                rbox(f"{n}_jseam{side}", (0.012, 0.004, leg_h - 0.1), (sx * 0.0, -td / 2 + 0.002, -leg_h / 2), seam, piv, 0)
                arc_ribbon(f"{n}_jpock{side}", 0.22, 270 if sx > 0 else 180, 360 if sx > 0 else 270, 0.012, seam, piv,
                           (sx * -0.26, -td / 2 + 0.003, -0.02))
            else:  # trouser crease
                rbox(f"{n}_crease{side}", (0.01, 0.004, leg_h - 0.15), (0, -td / 2 + 0.002, -leg_h / 2), seam, piv, 0)
            if s.get("sneakers"):
                rbox(f"{n}_shoe{side}", (0.64, 0.92, 0.22), (0, -0.08, -(FL + 0.16)), shoe, piv, 0.08)
                rbox(f"{n}_stripe{side}", (0.645, 0.5, 0.08), (0, 0.0, -(FL + 0.14)), sole, piv, 0.02)
                rbox(f"{n}_sole{side}", (0.66, 0.94, 0.07), (0, -0.08, -(FL + 0.26)), tmat("sole_white", "#F4F4F4", "plastic"), piv, 0.02)
                rbox(f"{n}_toe{side}", (0.6, 0.12, 0.1), (0, -0.52, -(FL + 0.2)), tmat("sole_white", "#F4F4F4", "plastic"), piv, 0.03)
            else:
                rbox(f"{n}_shoe{side}", (0.64, 0.9, 0.24), (0, -0.07, -(FL + 0.16)), shoe, piv, 0.08)
                rbox(f"{n}_sole{side}", (0.66, 0.92, 0.06), (0, -0.07, -(FL + 0.27)), sole, piv, 0.02)
            self.legs[side] = piv

        # ---- torso
        self.torso = empty(f"{n}_torso", (0, 0, 0.2), self.hips)
        T = self.torso
        round_body = s.get("round_body", False)
        rbox(f"{n}_torso_m", (tw, td, th), (0, 0, th / 2), shirt if jacket else shirt, T, 0.16 if round_body else 0.07, seg=4)
        front = -td / 2
        if jacket:
            jw = tw + 0.06
            # back + side shell and two front panels leaving an open front
            rbox(f"{n}_jback", (jw, td * 0.7, th + 0.02), (0, td * 0.17, th / 2), jacket, T, 0.07)
            for side, sx in (("L", -1), ("R", 1)):
                rbox(f"{n}_jpanel{side}", (jw * 0.37, 0.08, th + 0.02), (sx * jw * 0.315, front - 0.01, th / 2), jacket, T, 0.03)
                if s.get("lapels"):  # notched blazer lapel
                    lap = rbox(f"{n}_lapel{side}", (0.2, 0.05, 0.62), (sx * 0.27, front - 0.06, th - 0.38), jacket, T, 0.02,
                               rot=(0, math.radians(-sx * 20), 0), taper=(1.5, 1.0))
                    rbox(f"{n}_lapseam{side}", (0.01, 0.004, 0.6), (sx * 0.35, front - 0.09, th - 0.4), seam, T, 0,
                         rot=(0, math.radians(-sx * 20), 0))
                    rbox(f"{n}_hipflap{side}", (0.34, 0.04, 0.08), (sx * 0.4, front - 0.06, 0.3), jacket, T, 0.02)
                    rbox(f"{n}_hipseam{side}", (0.34, 0.004, 0.01), (sx * 0.4, front - 0.085, 0.27), seam, T, 0)
                else:  # denim: collar + chest flap pockets
                    rbox(f"{n}_collar{side}", (0.3, 0.1, 0.2), (sx * 0.3, front - 0.02, th - 0.06), jacket, T, 0.04,
                         rot=(0, math.radians(sx * -25), 0))
                    rbox(f"{n}_pocket{side}", (0.34, 0.03, 0.3), (sx * 0.4, front - 0.06, th - 0.5), jacket, T, 0.03)
                    rbox(f"{n}_flap{side}", (0.36, 0.05, 0.1), (sx * 0.4, front - 0.07, th - 0.33), jacket, T, 0.02)
                    rbox(f"{n}_flapseam{side}", (0.34, 0.004, 0.01), (sx * 0.4, front - 0.097, th - 0.38), seam, T, 0)
                if s.get("zipper"):
                    rbox(f"{n}_zip{side}", (0.025, 0.01, th - 0.25), (sx * 0.2, front - 0.06, th / 2 + 0.05), tmat("zip_metal", "#B8BCC2", "metal"), T, 0)
            if s.get("cuff"):  # striped hem band (gold / white / gold)
                gold = tmat(f"{n}_cuffc", self.c("cuff", "#D4A94A"), "plastic"); wht = tmat("band_white", "#F2F0EA", "plastic")
                for k, (dz, m_) in enumerate(((0.05, gold), (0.1, wht), (0.15, gold))):
                    for side, sx in (("L", -1), ("R", 1)):
                        rbox(f"{n}_hem{k}{side}", (jw * 0.37, 0.09, 0.045), (sx * jw * 0.315, front - 0.015, dz), m_, T, 0.01)
                    rbox(f"{n}_hemb{k}", (jw + 0.005, td * 0.7, 0.045), (0, td * 0.17, dz), m_, T, 0.01)
        if jacket and s.get("jacket_closed"):
            rbox(f"{n}_jfront", (jw * 0.8, 0.07, th - 0.42), (0, front - 0.03, (th - 0.42) / 2), jacket, T, 0.03)
            bc = tmat(f"{n}_jbtn", self.c("jbtn_c", "#6B5034"), "plastic")
            for i in range(3):
                cyl(f"{n}_jb{i}", 0.04, 0.03, (0, front - 0.075, th - 0.55 - i * 0.32), bc, T, rot=(math.radians(90), 0, 0), seg=14)
            rbox(f"{n}_jfseam", (0.01, 0.004, th - 0.5), (0.03, front - 0.067, (th - 0.5) / 2), seam, T, 0)
        if s.get("tee_visible", bool(jacket)):
            rbox(f"{n}_tee", (0.44, 0.02, th - 0.1), (0, front - 0.005, th / 2 - 0.02), inner, T, 0.01)
            rbox(f"{n}_teecollar", (0.48, 0.05, 0.06), (0, front - 0.01, th - 0.06), inner, T, 0.02)
            if s.get("shirt_buttons"):
                for i in range(4):
                    cyl(f"{n}_sb{i}", 0.03, 0.02, (0, front - 0.02, th - 0.3 - i * 0.3), tmat("btn_white", "#FFFFFF", "plastic"), T, rot=(math.radians(90), 0, 0), seg=12)
        if s.get("keyhole"):  # blouse neckline
            rbox(f"{n}_keyhole", (0.09, 0.01, 0.12), (0, front - 0.004, th - 0.07), tmat(f"{n}_skin", self.c("skin", "#F2C29B"), "skin"), T, 0.02)
        if s.get("cardigan"):
            # V-neck opening with blouse + collar, cable knit, button band
            rbox(f"{n}_blouse", (0.5, 0.02, 0.5), (0, front - 0.004, th - 0.25), inner, T, 0.02)
            for side, sx in (("L", -1), ("R", 1)):
                rbox(f"{n}_vband{side}", (0.09, 0.06, 0.62), (sx * 0.16, front - 0.02, th - 0.3), shirt, T, 0.02,
                     rot=(0, math.radians(sx * 22), 0))
                rbox(f"{n}_bcollar{side}", (0.26, 0.05, 0.14), (sx * 0.14, front - 0.03, th - 0.06),
                     tmat(f"{n}_collarc", self.c("collar_c", "#EAE0C8"), "fabric"), T, 0.03, rot=(0, math.radians(sx * -20), 0))
                for k in range(2):  # cable ribs
                    rbox(f"{n}_cable{side}{k}", (0.07, 0.03, th - 0.7), (sx * (0.34 + k * 0.2), front - 0.01, (th - 0.7) / 2 + 0.05), shirt, T, 0.03)
            rbox(f"{n}_band", (0.12, 0.04, th - 0.62), (0, front - 0.015, (th - 0.62) / 2), shirt, T, 0.02)
            bc = tmat(f"{n}_btn", self.c("buttons_c", "#2E5A34"), "plastic")
            for i in range(4):
                cyl(f"{n}_btn{i}", 0.035, 0.03, (0, front - 0.04, th - 0.72 - i * 0.2), bc, T, rot=(math.radians(90), 0, 0), seg=14)
            rbox(f"{n}_rib", (tw + 0.02, td + 0.02, 0.14), (0, 0, 0.07), shirt, T, 0.04)
        if s.get("apron"):
            ap = tmat(f"{n}_apron", self.c("apron_c", "#C8323A"), "fabric")
            rbox(f"{n}_apronbib", (tw * 0.62, 0.035, 1.0), (0, front - 0.02, th - 0.6), ap, T, 0.02)
            rbox(f"{n}_apronskirt", (tw * 0.8, 0.04, 1.4), (0, front - 0.03, -0.15), ap, T, 0.02, taper=(0.8, 1.0))
            rbox(f"{n}_apronpocket", (tw * 0.54, 0.03, 0.3), (0, front - 0.055, -0.15), ap, T, 0.02)
            rbox(f"{n}_apronseam", (tw * 0.54, 0.004, 0.01), (0, front - 0.072, 0.0), seam, T, 0)
            for side, sx in (("L", -1), ("R", 1)):
                rbox(f"{n}_strap{side}", (0.09, 0.05, 0.36), (sx * 0.34, front - 0.02, th + 0.02), ap, T, 0.01)
                rbox(f"{n}_aprontie{side}", (0.06, td + 0.06, 0.07), (sx * (tw / 2 + 0.005), 0, 0.42), ap, T, 0.01)
        if s.get("bowtie"):
            bt = tmat(f"{n}_bowtie", self.c("bowtie_c", "#B3202A"), "fabric")
            for side, sx in (("L", -1), ("R", 1)):
                rbox(f"{n}_bow{side}", (0.22, 0.08, 0.18), (sx * 0.12, front - 0.06, th - 0.15), bt, T, 0.05, taper=(1.0, 1.0))
            rbox(f"{n}_bowknot", (0.08, 0.1, 0.1), (0, front - 0.07, th - 0.15), bt, T, 0.03)
        if s.get("tie"):
            rbox(f"{n}_tie", (0.16, 0.03, 0.85), (0, front - 0.03, th - 0.55), tmat(f"{n}_tiec", self.c("tie_c", "#7A1E24"), "fabric"), T, 0.03, taper=(0.65, 1))
        if s.get("double_breasted"):
            bc = tmat(f"{n}_dbtn", "#E3E3E3", "plastic")
            rbox(f"{n}_dbflap", (0.06, 0.01, th - 0.3), (0.18, front - 0.006, th / 2), seam, T, 0)
            for i in range(3):
                for sx in (-0.26, 0.3):
                    cyl(f"{n}_db{i}{sx}", 0.04, 0.03, (sx, front - 0.02, th - 0.35 - i * 0.3), bc, T, rot=(math.radians(90), 0, 0), seg=14)
            rbox(f"{n}_chefcollar", (0.6, td * 0.75, 0.12), (0, 0, th - 0.01), shirt, T, 0.04)

        # ---- arms: square blocks flush with the torso
        sleeve = jacket or tmat(f"{n}_sleeve", self.c("sleeve", self.c("shirt", "#FFFFFF")), shirt_kind)
        aw, ad, ah = 0.56, 0.72, 1.3
        for side, sx in (("L", -1), ("R", 1)):
            piv = empty(f"{n}_arm{side}", (sx * (tw / 2 + aw / 2 + 0.02), 0, th - 0.12), T)
            if s.get("short_sleeves"):
                rbox(f"{n}_cap{side}", (aw + 0.06, ad + 0.06, 0.5), (0, 0, -0.12), sleeve, piv, 0.1, seg=4)
                rbox(f"{n}_forearm{side}", (aw - 0.04, ad - 0.06, ah - 0.4), (0, 0, -0.62 - 0.12), skin, piv, 0.05)
            else:
                rbox(f"{n}_armm{side}", (aw, ad, ah), (0, 0, -ah / 2 + 0.12), sleeve, piv, 0.06, seg=3)
                if s.get("cuff") and jacket:
                    gold = tmat(f"{n}_cuffc", self.c("cuff", "#D4A94A"), "plastic"); wht = tmat("band_white", "#F2F0EA", "plastic")
                    for k, (dz, m_) in enumerate(((-1.06, gold), (-1.11, wht), (-1.16, gold))):
                        rbox(f"{n}_cuff{side}{k}", (aw + 0.012, ad + 0.012, 0.045), (0, 0, dz), m_, piv, 0.01)
                if s.get("shirt_cuffs"):
                    rbox(f"{n}_scuff{side}", (aw - 0.06, ad - 0.06, 0.1), (0, 0, -ah + 0.1), inner, piv, 0.02)
            # blocky C-slot hand
            hand = empty(f"{n}_hand{side}", (0, -0.04, -ah + 0.0), piv)
            hb = rbox(f"{n}_handm{side}", (0.46, 0.5, 0.42), (0, 0, -0.16), skin, hand, 0.09, seg=4)
            cut = rbox(f"{n}_handcut{side}", (0.6, 0.34, 0.13), (0, -0.2, -0.2), skin, hand, 0)
            cut.hide_render = True; cut.hide_viewport = False; cut.display_type = "WIRE"
            bo = hb.modifiers.new("slot", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"
            hb.modifiers.move(len(hb.modifiers) - 1, 0)
            self.arms[side] = piv; self.props[f"hand{side}"] = hand

        # ---- head
        self.head = empty(f"{n}_head", (0, 0, th), T)
        cyl(f"{n}_neck", 0.3, 0.16, (0, 0, 0.06), skin, self.head, seg=28)
        hsz = s.get("head", 1.16)  # reference heads are big: ~0.8x torso width before hair
        self.hp = empty(f"{n}_headgeo", (0, 0, 0), self.head); self.hp.scale = (hsz,) * 3
        hs = 1.0; self.hs = hs
        self.head_z = hips_z + 0.2 + th + (0.12 + 0.5) * hsz   # head centre above the feet (unscaled figure)
        rbox(f"{n}_headm", (hs * 1.02, hs * 0.96, hs), (0, 0, 0.12 + hs / 2), skin, self.hp, s.get("head_bevel", 0.27), seg=8)
        self._face(hs)
        if s.get("ears"):
            for sx in (-1, 1):
                sphere(f"{n}_ear{sx}", 0.13, (sx * hs * 0.52, 0.02, 0.12 + hs / 2 - 0.02), skin, self.hp, scale=(0.4, 0.7, 1.0))
        self._hair(s.get("hair", "short"), tmat(f"{n}_hair", self.c("hair_color", "#1A1A1A"), "hair"), hs)
        for acc in s.get("accessories", []):
            self._acc(acc, hs)

    def _face(self, hs):
        n, s = self.name, self.spec
        ink = tmat("ink", "#17120F", "print", rough=0.3, coat=0.6)
        white = tmat("ink_white", "#FFFFFF", "print")
        browc = tmat(f"{n}_brow", self.c("brow", "#2A1C14"), "print")
        fz = 0.12 + hs / 2
        face = empty(f"{n}_face", (0, -hs * 0.48 - 0.005, fz), self.hp); self.face = face
        ex = s.get("eye_x", 0.2); ez = 0.08
        for side, x in (("L", -ex), ("R", ex)):
            disc(f"{n}_eye{side}", 0.05, 0.068, ink, face, (x, 0, ez))
            disc(f"{n}_glint{side}", 0.017, 0.02, white, face, (x + 0.016, -0.002, ez + 0.025))
            if s.get("lashes"):
                o = arc_ribbon(f"{n}_lash{side}", 0.06, 20, 70, 0.016, ink, face, (x + (0.0 if x > 0 else 0.0), 0, ez + 0.0))
                if x < 0:
                    o.scale = (-1, 1, 1)
        bt = 0.03 if s.get("bushy_brows") else 0.02
        def brows(key, tilt, dz):
            objs = []
            for side, x, sg in (("L", -ex, 1), ("R", ex, -1)):
                if s.get("bushy_brows"):
                    o = rbox(f"{n}_brow{side}_{key}", (0.17, 0.02, 0.05), (x, -0.004, 0.22 + dz), browc, face, 0.02)
                else:
                    o = arc_ribbon(f"{n}_brow{side}_{key}", 0.09, 45, 135, bt, browc, face, (x, -0.001, 0.14 + dz))
                o.rotation_euler = (0, math.radians(tilt * sg), 0)
                objs.append(o)
            return objs
        self.brows = {"neutral": brows("n", 0, 0.0), "raised": brows("r", 0, 0.05),
                      "worried": brows("w", -18, 0.02), "angry": brows("a", 20, -0.02)}
        mz = -0.17
        tongue = tmat("tongue", "#C9505A", "print"); teeth = tmat("teeth", "#FFFFFF", "print")
        lip = tmat(f"{n}_lip", self.c("lip", "#17120F"), "print")
        M = {}
        M["smile"] = [arc_ribbon(f"{n}_ms", 0.12, 215, 325, 0.026, lip, face, (0, 0, mz + 0.09))]
        M["grin"] = [disc(f"{n}_mg", 0.15, 0.11, ink, face, (0, 0, mz + 0.03), 180, 360),
                     disc(f"{n}_mgt", 0.075, 0.04, tongue, face, (0, -0.002, mz - 0.055), 0, 180),
                     disc(f"{n}_mgte", 0.125, 0.025, teeth, face, (0, -0.002, mz + 0.027), 180, 360)]
        M["open"] = [disc(f"{n}_mo", 0.06, 0.08, ink, face, (0, 0, mz - 0.01)),
                     disc(f"{n}_mot", 0.04, 0.025, tongue, face, (0, -0.002, mz - 0.05), 0, 180)]
        M["frown"] = [arc_ribbon(f"{n}_mf", 0.1, 35, 145, 0.026, lip, face, (0, 0, mz - 0.08))]
        M["flat"] = [rbox(f"{n}_mfl", (0.14, 0.006, 0.026), (0, 0, mz), lip, face, 0.01)]
        M["smirk"] = [arc_ribbon(f"{n}_msm", 0.12, 250, 340, 0.026, lip, face, (0.04, 0, mz + 0.07))]
        M["talk"] = [disc(f"{n}_mt", 0.1, 0.07, ink, face, (0, 0, mz), 180, 360),
                     disc(f"{n}_mtt", 0.055, 0.025, tongue, face, (0, -0.002, mz - 0.04), 0, 180)]
        M["shock"] = [disc(f"{n}_msh", 0.08, 0.1, ink, face, (0, 0, mz - 0.02))]
        M["worried"] = [arc_ribbon(f"{n}_mw", 0.09, 40, 140, 0.024, lip, face, (0, 0, mz - 0.07))]
        M["sad"] = M["frown"]
        self.mouths = M
        sweat = tmat("sweat", "#8FD3F5", "plastic", rough=0.05, coat=1.0)
        self.extra_toggle["sweat"] = [sphere(f"{n}_sweat", 0.05, (0.38, -0.02, 0.18), sweat, face, scale=(0.8, 0.4, 1.3))]
        blush = tmat("blush", "#F0A090", "print", rough=0.6, coat=0.1)
        self.extra_toggle["blush"] = [disc(f"{n}_blL", 0.075, 0.04, blush, face, (-0.3, 0.001, -0.06)),
                                      disc(f"{n}_blR", 0.075, 0.04, blush, face, (0.3, 0.001, -0.06))]
        line = tmat(f"{n}_line", self.c("line", "#C08C6A"), "print")
        arc_ribbon(f"{n}_nose", 0.035, 215, 325, 0.012, line, face, (0, 0, -0.02))
        if s.get("wrinkles"):
            for i, z in enumerate((0.3, 0.34)):
                rbox(f"{n}_wr{i}", (0.22 - i * 0.05, 0.004, 0.01), (0, 0, z), line, face, 0)
            for side, x in (("L", -0.34), ("R", 0.34)):
                for k in range(2):
                    rbox(f"{n}_crow{side}{k}", (0.06, 0.004, 0.01), (x, 0, 0.1 - k * 0.04), line, face, 0, rot=(0, math.radians((15 - k * 30) * (1 if x > 0 else -1)), 0))
            for side, x in (("L", -0.18), ("R", 0.18)):
                arc_ribbon(f"{n}_cheek{side}", 0.08, 200 if x < 0 else 260, 280 if x < 0 else 340, 0.01, line, face, (x, 0, -0.08))
        if s.get("droopy"):
            skinm = tmat(f"{n}_skin", self.c("skin", "#F2C29B"), "skin")
            for side, x in (("L", -ex), ("R", ex)):
                rbox(f"{n}_lid{side}", (0.13, 0.006, 0.05), (x, -0.002, ez + 0.05), skinm, face, 0.01)
                arc_ribbon(f"{n}_bag{side}", 0.06, 210, 330, 0.012, line, face, (x, 0, ez - 0.02))

    def _hair(self, style, hm, hs):
        n, p = self.name, self.hp
        top = 0.12 + hs          # top of skull
        mid = 0.12 + hs / 2
        rng = random.Random(sum(map(ord, n)))
        B = []
        if style == "swoop":  # Leo: thick black crop, wavy top locks, fringe over the forehead, squared sideburns
            B += [(0, 0.02, top - 0.12, 0.56, (1.1, 1.0, 0.66)), (0, 0.3, mid + 0.1, 0.54, (1.08, 0.38, 0.95))]
            for sx in (-1, 1):
                B += [(sx * 0.52, 0.05, mid + 0.3, 0.32, (0.26, 1.45, 0.95)), (sx * 0.52, -0.32, mid + 0.17, 0.13, (0.5, 0.6, 1.5))]
            for x, dz in ((-0.36, 0.1), (-0.12, 0.17), (0.12, 0.2), (0.36, 0.12)):
                B += [(x, -0.02, top + dz, 0.2, (1.0, 2.1, 0.8)), (x + 0.04, -0.36, top + dz - 0.08, 0.17, (1.1, 0.9, 0.9))]
            for i, x in enumerate((-0.38, -0.2, -0.02, 0.16, 0.34)):
                B.append((x, -0.44, top - 0.06 - 0.03 * (i % 2), 0.13, (1.0, 0.55, 1.0)))
        elif style == "bun":  # Mom: side part, swept bangs, jaw-length sides framing the face, low bun at the back
            B += [(0, 0.12, top - 0.1, 0.58, (1.16, 1.0, 0.6)), (0, 0.3, mid + 0.0, 0.56, (1.12, 0.4, 1.1))]
            for sx in (-1, 1):
                B += [(sx * 0.58, 0.04, mid + 0.1, 0.3, (0.42, 1.0, 1.7)), (sx * 0.56, -0.32, mid - 0.04, 0.15, (0.6, 0.65, 2.6)),
                      (sx * 0.61, 0.02, mid - 0.32, 0.17, (0.62, 1.5, 0.8))]
            # side part on the left; bangs sweep across to the right temple, forehead left open
            B += [(0.16, -0.43, top - 0.06, 0.2, (1.45, 0.55, 0.8)), (0.42, -0.4, top - 0.22, 0.13, (0.8, 0.6, 1.25)),
                  (-0.43, -0.41, top - 0.12, 0.13, (0.7, 0.6, 1.1)), (-0.1, -0.2, top + 0.1, 0.26, (1.6, 1.2, 0.55))]
            B += [(0.18, 0.6, mid - 0.28, 0.27, (1.0, 0.85, 0.9)), (0.05, 0.62, mid - 0.36, 0.2)]
        elif style == "curly":  # big curly cloud, wider than the head
            for i in range(70):
                a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.1, 0.66)
                B.append((math.cos(a) * r, math.sin(a) * r * 0.85 + 0.06, top - 0.02 + rng.uniform(-0.08, 0.16) - r * 0.15, rng.uniform(0.12, 0.17)))
            for sx in (-1, 1):
                for j in range(16):
                    B.append((sx * rng.uniform(0.52, 0.68), rng.uniform(-0.3, 0.45), mid + rng.uniform(-0.28, 0.42), rng.uniform(0.13, 0.18)))
            for j in range(10):
                B.append((rng.uniform(-0.5, 0.5), rng.uniform(0.4, 0.55), mid + rng.uniform(-0.1, 0.4), 0.15))
        elif style == "side":  # Grandpa (ref sheet): tall swept-back white pompadour, combed ridges, full sides over the ears
            B += [(0, 0.06, top - 0.04, 0.56, (1.05, 1.0, 0.72)),            # base cap hugging the skull
                  (0.04, -0.24, top + 0.2, 0.36, (1.32, 0.85, 0.9)),          # rounded front pompadour, rising high
                  (0, 0.06, top + 0.18, 0.42, (1.18, 1.1, 0.78)),             # crown volume
                  (0, 0.36, mid + 0.22, 0.5, (1.06, 0.42, 1.0))]              # back of the head
            for k, x in enumerate((-0.36, -0.22, -0.08, 0.06, 0.2, 0.34)):     # combed strands running front -> back,
                sw = 0.05 * (x + 0.36)                                          # sweeping slightly to one side
                B.append((x + sw, -0.04 + 0.02 * k, top + 0.29 - 0.08 * abs(x) / 0.36, 0.11, (0.8, 3.1, 0.72)))
            for sx in (-1, 1):
                B += [(sx * 0.55, 0.1, mid + 0.22, 0.3, (0.46, 1.2, 1.0)),    # full sides swept back over the ears
                      (sx * 0.47, 0.12, top + 0.04, 0.3, (0.62, 1.25, 0.72)),  # wings flowing back from the temples
                      (sx * 0.53, -0.22, mid + 0.02, 0.14, (0.45, 0.6, 1.3))]  # short sideburns
        elif style == "bald":  # fringe of hair around the back, puffed above the ears
            for sx in (-1, 1):
                B += [(sx * 0.53, 0.14, mid + 0.18, 0.26, (0.32, 1.05, 0.8)), (sx * 0.42, 0.42, mid + 0.12, 0.2, (0.6, 0.4, 0.8))]
            B += [(0, 0.48, mid + 0.1, 0.34, (1.3, 0.3, 0.5))]
        elif style == "pigtails":  # Mei: black cap + bangs, high side pigtails that spray up and out
            B += [(0, 0.04, top - 0.1, 0.56, (1.02, 0.98, 0.55)), (0, 0.3, mid + 0.05, 0.5, (1.03, 0.36, 0.95))]
            for i, x in enumerate((-0.38, -0.2, -0.02, 0.16, 0.34)):
                B.append((x, -0.44, top - 0.08 - 0.03 * (i % 2), 0.13, (1.0, 0.55, 1.0)))
            for sx in (-1, 1):
                B += [(sx * 0.5, 0.0, mid + 0.15, 0.24, (0.3, 0.9, 1.05))]
                B += [(sx * 0.78, 0.1, top + 0.06, 0.19), (sx * 0.96, 0.12, top + 0.12, 0.18, (1.2, 0.9, 0.9)),
                      (sx * 1.12, 0.12, top + 0.02, 0.15, (1.1, 0.9, 1.0)), (sx * 1.22, 0.12, top - 0.15, 0.12, (0.9, 0.8, 1.3)),
                      (sx * 1.24, 0.14, top - 0.33, 0.08, (0.7, 0.7, 1.4)), (sx * 1.04, 0.08, top + 0.28, 0.1, (1.0, 0.8, 1.3)),
                      (sx * 1.16, 0.2, top - 0.05, 0.1, (0.8, 0.8, 1.3))]
            tie = tmat(f"{n}_tie", self.c("tie_color", "#F2C230"), "plastic")
            for sx in (-1, 1):
                cyl(f"{n}_tie{sx}", 0.12, 0.09, (sx * 0.66, 0.1, top + 0.02), tie, p, rot=(0, math.radians(90 - sx * 30), 0), seg=20)
        elif style == "short":
            B += [(0, 0.05, top - 0.03, 0.55, (1.02, 0.98, 0.42)), (0, 0.33, mid + 0.1, 0.5, (1.02, 0.3, 0.8))]
        if B:
            meta(f"{n}_hair", p, hm, B, resolution=0.024)

    def _acc(self, acc, hs):
        n, face, p = self.name, self.face, self.hp
        if acc == "glasses":
            g = tmat("glasses_m", "#8C8C8C", "metal")
            for side, x in (("L", -0.2), ("R", 0.2)):
                torus_arc(f"{n}_rim{side}", 0.115, 0.013, 360, g, face, (x, -0.025, 0.08), rot=(math.radians(90), 0, 0), nu=32, nv=8)
            rbox(f"{n}_bridge", (0.1, 0.02, 0.02), (0, -0.025, 0.11), g, face, 0.005)
            for sx in (-1, 1):
                rbox(f"{n}_temple{sx}", (0.02, 0.5, 0.02), (sx * 0.5, 0.23, 0.1), g, face, 0.005)
        elif acc == "moustache_white":
            w = tmat(f"{n}_must", "#F2F2F2", "hair")
            meta(f"{n}_must", face, w, [(-0.13, -0.04, -0.08, 0.13, (1.3, 0.45, 0.6)), (0.13, -0.04, -0.08, 0.13, (1.3, 0.45, 0.6)),
                                       (-0.3, -0.03, -0.13, 0.09, (1.1, 0.45, 0.6)), (0.3, -0.03, -0.13, 0.09, (1.1, 0.45, 0.6))], resolution=0.015)
        elif acc == "moustache_handlebar":
            k = tmat(f"{n}_must", "#1A1410", "hair")
            meta(f"{n}_must", face, k, [(-0.15, -0.04, -0.08, 0.16, (1.25, 0.45, 0.6)), (0.15, -0.04, -0.08, 0.16, (1.25, 0.45, 0.6)),
                                       (-0.36, -0.03, -0.04, 0.1, (0.8, 0.45, 0.9)), (0.36, -0.03, -0.04, 0.1, (0.8, 0.45, 0.9)),
                                       (-0.42, -0.03, 0.05, 0.075), (0.42, -0.03, 0.05, 0.075)], resolution=0.015)
        elif acc == "chef_hat":
            w = tmat("chef_white", "#FAFAFA", "fabric", rough=0.75)
            top = 0.12 + hs
            cyl(f"{n}_hatband", hs * 0.5, 0.2, (0, 0, top + 0.04), w, p, seg=40, bevel=0.03)
            rng = random.Random(9)
            balls = [(0, 0, top + 0.38, 0.42, (1.28, 1.2, 0.6))]
            for i in range(7):
                a = i / 7 * 2 * math.pi
                balls.append((math.cos(a) * 0.4, math.sin(a) * 0.36, top + 0.34 + rng.uniform(-0.03, 0.03), 0.2))
            meta(f"{n}_puff", p, w, balls, resolution=0.03)

    # ------------------------------------------------------------------ robot
    def _robot(self):  # matches the reference: big wide TV head, boxy body, wheeled skirt, red bow tie
        n = self.name
        white = tmat("robot_white", "#F4F4F2", "plastic", rough=0.18, coat=1.0)
        grey = tmat("robot_grey", "#B4B9BE", "metal")
        dark = tmat("robot_dark", "#24272B", "plastic")
        screen = tmat("robot_screen", "#06080B", "plastic", rough=0.08, coat=1.0)
        eye = E.mat("robot_eye", hexc("#4FD8FF"), emit=hexc("#4FD8FF"), emit_strength=7.0)
        self.hips = empty(f"{n}_hips", (0, 0, 0.0), self.root); self.hips_z = 0.0
        for i, x in enumerate((-0.56, 0.56)):
            for j, y in enumerate((-0.36, 0.36)):
                cyl(f"{n}_wheel{i}{j}", 0.2, 0.18, (x, y, 0.2), dark, self.hips, rot=(0, math.radians(90), 0), bevel=0.05)
                cyl(f"{n}_hub{i}{j}", 0.08, 0.19, (x, y, 0.2), grey, self.hips, rot=(0, math.radians(90), 0), seg=16)
        rbox(f"{n}_skirt", (1.42, 1.1, 0.5), (0, 0, 0.56), white, self.hips, 0.16, seg=4)
        rbox(f"{n}_skirtband", (1.44, 1.12, 0.08), (0, 0, 0.36), grey, self.hips, 0.04)
        self.torso = empty(f"{n}_torso", (0, 0, 0.84), self.hips)
        cyl(f"{n}_waist", 0.42, 0.14, (0, 0, 0.02), grey, self.torso, seg=32)
        rbox(f"{n}_body", (1.24, 0.92, 0.8), (0, 0, 0.48), white, self.torso, 0.22, seg=6)
        for k in range(3):
            c = ["#4FD8FF", "#7CFF8A", "#FFC94F"][k]
            cyl(f"{n}_led{k}", 0.03, 0.03, (-0.12 + k * 0.12, -0.465, 0.3), E.mat(f"robot_led{k}", hexc(c), emit=hexc(c), emit_strength=4), self.torso, rot=(math.radians(90), 0, 0), seg=12)
        bt = tmat("robot_bow", "#C8202A", "plastic")
        for sx in (-1, 1):
            rbox(f"{n}_bow{sx}", (0.26, 0.1, 0.22), (sx * 0.14, -0.5, 0.72), bt, self.torso, 0.06)
        rbox(f"{n}_bowk", (0.09, 0.12, 0.11), (0, -0.51, 0.72), bt, self.torso, 0.03)
        for side, sx in (("L", -1), ("R", 1)):
            piv = empty(f"{n}_arm{side}", (sx * 0.74, 0, 0.66), self.torso)
            sphere(f"{n}_shoulder{side}", 0.15, (0, 0, 0), grey, piv)
            rbox(f"{n}_armm{side}", (0.26, 0.3, 0.5), (sx * 0.04, 0, -0.3), white, piv, 0.1)
            cyl(f"{n}_elbow{side}", 0.1, 0.3, (sx * 0.04, 0, -0.56), grey, piv, rot=(0, math.radians(90), 0), seg=16)
            hand = empty(f"{n}_hand{side}", (sx * 0.04, -0.03, -0.66), piv)
            torus_arc(f"{n}_claw{side}", 0.1, 0.055, 280, grey, hand, rot=(math.pi, math.radians(90), 0))
            self.arms[side] = piv; self.props[f"hand{side}"] = hand
        self.head = empty(f"{n}_head", (0, 0, 0.9), self.torso)
        cyl(f"{n}_neck", 0.2, 0.16, (0, 0, 0.04), grey, self.head, seg=24)
        rbox(f"{n}_headm", (1.46, 1.0, 1.02), (0, 0, 0.62), white, self.head, 0.3, seg=6)
        rbox(f"{n}_screen", (1.16, 0.06, 0.74), (0, -0.49, 0.62), screen, self.head, 0.2, seg=5)
        for sx in (-1, 1):
            cyl(f"{n}_ear{sx}", 0.2, 0.12, (sx * 0.76, 0, 0.62), grey, self.head, rot=(0, math.radians(90), 0), bevel=0.04)
            torus_arc(f"{n}_earring{sx}", 0.13, 0.025, 360, eye, self.head, (sx * 0.825, 0, 0.62), rot=(0, math.radians(90), 0), nu=32, nv=8)
        self.head_z = 0.84 + 0.9 + 0.62
        self.face = empty(f"{n}_face", (0, -0.525, 0.62), self.head)
        shapes = {"smile": (0.11, 0.13, 0), "grin": (0.13, 0.07, 0), "open": (0.12, 0.16, 0), "flat": (0.14, 0.03, 0),
                  "frown": (0.11, 0.08, 0), "worried": (0.1, 0.12, 0), "sad": (0.11, 0.06, 0), "shock": (0.14, 0.18, 0),
                  "smirk": (0.12, 0.08, 0), "talk": (0.11, 0.13, 0)}
        for k, (sx, sz, _) in shapes.items():
            objs = []
            for side, x in (("L", -0.25), ("R", 0.25)):
                if k in ("grin", "smirk"):
                    objs.append(arc_ribbon(f"{n}_e_{k}{side}", sx, 20, 160, 0.06, eye, self.face, (x, 0, -0.02)))
                elif k in ("sad", "worried"):
                    o = disc(f"{n}_e_{k}{side}", sx, sz, eye, self.face, (x, 0, 0.0)); o.rotation_euler = (0, math.radians(18 if x < 0 else -18), 0); objs.append(o)
                else:
                    objs.append(disc(f"{n}_e_{k}{side}", sx, sz, eye, self.face, (x, 0, 0.02)))
            self.mouths[k] = objs
        self.brows = {"neutral": [], "raised": [], "worried": [], "angry": []}
