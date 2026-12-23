"""Shared Blender helpers: geometry primitives, materials, colour conversion.
Runs inside Blender (bpy). Deterministic: no unseeded randomness anywhere."""
import bpy, bmesh, math
from mathutils import Vector, Matrix


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


WHITE_SCALE = (0.84, 0.8)   # (scale, luminance threshold) - overwritten from canon render_calibration


def hex_lin(h, a=1.0):
    h = h.lstrip("#")
    return tuple(srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (a,)


def albedo(h):
    """Linear albedo for a canon swatch, with the render calibration for near-whites."""
    c = hex_lin(h); lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    if lum > WHITE_SCALE[1] ** 2.2: c = tuple(v * WHITE_SCALE[0] for v in c[:3]) + (1.0,)
    return c


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


# ----------------------------------------------------------------- geometry
def rbox(name, sx, sy, sz, loc=(0, 0, 0), bevel=0.02, seg=4, mat=None, coll=None, taper_top=1.0):
    """Rounded box centred at loc with full extents sx, sy, sz (metres)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx * (taper_top if v.co.z > 0 else 1.0); v.co.y *= sy; v.co.z *= sz
    bev = min(bevel, sx / 2.05, sy / 2.05, sz / 2.05)
    if bev > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=seg, profile=0.5, affect='EDGES')
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
    ob = bpy.data.objects.new(name, me); ob.location = loc
    if mat: me.materials.append(mat)
    return link(ob, coll)


def cyl(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), seg=24, mat=None, coll=None, r2=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(35)
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = rot
    if mat: me.materials.append(mat)
    return link(ob, coll)


def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, coll=None, seg=24):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.scale = scale
    if mat: me.materials.append(mat)
    return link(ob, coll)


def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, coll=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    seg, ring = 40, 10
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; row = []
        for j in range(ring):
            b = 2 * math.pi * j / ring
            row.append(bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        verts.append(row)
    for i in range(seg):
        for j in range(ring):
            f = bm.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % ring], verts[i][(j + 1) % ring]))
            f.smooth = True
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = loc; ob.rotation_euler = rot
    if mat: me.materials.append(mat)
    return link(ob, coll)


def plane(name, sx, sz, loc, mat=None, coll=None):
    """Vertical plane facing -Y (front), UV 0..1."""
    me = bpy.data.meshes.new(name)
    v = [(-sx / 2, 0, -sz / 2), (sx / 2, 0, -sz / 2), (sx / 2, 0, sz / 2), (-sx / 2, 0, sz / 2)]
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for li, (u, w) in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[li].uv = (u, w)
    ob = bpy.data.objects.new(name, me); ob.location = loc
    if mat: me.materials.append(mat)
    return link(ob, coll)


def metaball_mesh(name, elements, resolution=0.012, threshold=0.6, mat=None, coll=None):
    """elements: list of dict(type='BALL'|'ELLIPSOID'|'CAPSULE'|'CUBE', co, radius, size=(x,y,z), rot=(euler)).
    Converted to a real mesh immediately so geometry is frozen."""
    mb = bpy.data.metaballs.new(name + "_mb"); mb.resolution = resolution; mb.render_resolution = resolution; mb.threshold = threshold
    VIS = 0.57   # visible-surface radius / influence radius at threshold 0.6, stiffness 2
    for e in elements:
        el = mb.elements.new(); el.type = e.get("type", "BALL"); el.co = e["co"]
        if "ext" in e:   # desired VISIBLE half-extents (x, y, z) in metres -> ellipsoid
            el.type = 'ELLIPSOID'; m = max(e["ext"]); el.radius = m / VIS
            el.size_x, el.size_y, el.size_z = (c / m for c in e["ext"])
        else:            # BALL / CAPSULE: 'radius' = desired visible radius
            el.radius = e["radius"] / VIS
            if "size" in e: el.size_x, el.size_y, el.size_z = e["size"]
        if "rot" in e:
            from mathutils import Euler
            el.rotation = Euler(e["rot"]).to_quaternion()
        el.stiffness = e.get("stiffness", 2.0)
    tmp = bpy.data.objects.new(name + "_tmp", mb); link(tmp, coll)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    me.name = name
    bpy.data.objects.remove(tmp); bpy.data.metaballs.remove(mb)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if mat: me.materials.append(mat)
    return link(ob, coll)


# ----------------------------------------------------------------- materials
def _bsdf(m):
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF"); return nt, b


def mat_plastic(name, hexcol, rough=0.38, spec=0.5, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt, b = _bsdf(m)
    b.inputs["Base Color"].default_value = albedo(hexcol); b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.25
    m.diffuse_color = hex_lin(hexcol)
    return m


def mat_fabric(name, hexcol, kind="knit", scale=1.0, rough=0.75, strength=0.35):
    """Procedural fabric: kind in knit | tweed | denim | cotton | leather | hair."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = hex_lin(hexcol)
    nt, b = _bsdf(m); N = nt.nodes; L = nt.links
    b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = 0.35
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); L.new(tc.outputs["Object"], mp.inputs["Vector"])
    base = albedo(hexcol)
    ramp = N.new("ShaderNodeValToRGB")
    dark = tuple(c * 0.62 for c in base[:3]) + (1,); light = tuple(min(1, c * 1.18) for c in base[:3]) + (1,)
    ramp.color_ramp.elements[0].color = dark; ramp.color_ramp.elements[1].color = light
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength; bump.inputs["Distance"].default_value = 0.002
    if kind == "knit":   # vertical cable ribs + stitch loops
        mp.inputs["Scale"].default_value = (60 * scale, 60 * scale, 140 * scale)
        w = N.new("ShaderNodeTexWave"); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs["Scale"].default_value = 1.0
        w.inputs["Distortion"].default_value = 2.0; w.inputs["Detail"].default_value = 1.0
        L.new(mp.outputs["Vector"], w.inputs["Vector"]); src = w.outputs["Fac"]
    elif kind == "tweed":   # herringbone approximation
        mp.inputs["Scale"].default_value = (70 * scale, 70 * scale, 70 * scale)
        w1 = N.new("ShaderNodeTexWave"); w1.wave_type = 'BANDS'; w1.bands_direction = 'DIAGONAL'; w1.wave_profile = 'SAW'
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(mp.outputs["Vector"], sep.inputs[0])
        stripe = N.new("ShaderNodeMath"); stripe.operation = 'PINGPONG'; stripe.inputs[1].default_value = 0.5
        L.new(sep.outputs["X"], stripe.inputs[0])
        comb = N.new("ShaderNodeCombineXYZ"); L.new(stripe.outputs[0], comb.inputs["X"]); L.new(sep.outputs["Z"], comb.inputs["Z"]); L.new(sep.outputs["Y"], comb.inputs["Y"])
        L.new(comb.outputs[0], w1.inputs["Vector"]); w1.inputs["Scale"].default_value = 1.5
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; L.new(mp.outputs["Vector"], nz.inputs["Vector"])
        mix = N.new("ShaderNodeMix"); mix.data_type = 'FLOAT'; mix.inputs["Factor"].default_value = 0.3
        L.new(w1.outputs["Fac"], mix.inputs["A"]); L.new(nz.outputs["Fac"], mix.inputs["B"]); src = mix.outputs["Result"]
    elif kind == "denim":
        mp.inputs["Scale"].default_value = (300 * scale, 300 * scale, 300 * scale)
        w = N.new("ShaderNodeTexWave"); w.bands_direction = 'DIAGONAL'; w.inputs["Scale"].default_value = 0.5
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08
        L.new(mp.outputs["Vector"], w.inputs["Vector"]); L.new(mp.outputs["Vector"], nz.inputs["Vector"])
        mix = N.new("ShaderNodeMix"); mix.data_type = 'FLOAT'; mix.inputs["Factor"].default_value = 0.5
        L.new(w.outputs["Fac"], mix.inputs["A"]); L.new(nz.outputs["Fac"], mix.inputs["B"]); src = mix.outputs["Result"]
        strength *= 0.5
    elif kind == "hair":   # soft strand streaks, glossy
        mp.inputs["Scale"].default_value = (90 * scale, 90 * scale, 12 * scale)
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 4
        L.new(mp.outputs["Vector"], nz.inputs["Vector"]); src = nz.outputs["Fac"]
        b.inputs["Specular IOR Level"].default_value = 0.6
    else:   # cotton / leather: fine noise only
        mp.inputs["Scale"].default_value = (120 * scale,) * 3
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0
        L.new(mp.outputs["Vector"], nz.inputs["Vector"]); src = nz.outputs["Fac"]
        strength *= 0.3
    L.new(src, ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    L.new(src, bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_emission(name, hexcol, strength=5.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt, b = _bsdf(m)
    b.inputs["Base Color"].default_value = hex_lin(hexcol)
    b.inputs["Emission Color"].default_value = hex_lin(hexcol); b.inputs["Emission Strength"].default_value = strength
    return m


def assign_vgroup(ob, group):
    vg = ob.vertex_groups.new(name=group); vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')


def apply_transform(ob):
    """Bake location/rotation/scale into mesh data (no operator context needed)."""
    ob.data.transform(ob.matrix_basis); ob.matrix_basis = Matrix.Identity(4)
