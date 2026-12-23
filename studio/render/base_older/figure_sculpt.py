"""figure_sculpt.py - DESIGN A: fully sculpted minifigures (no sheet projection).
Same rig interface as figure_ref.Figure: root, hips, hips_z, legs, torso, arms, elbows, head, head_z, face, props hand*,
faces {(expr, talking): [objs]}, mouths, brows, extra_toggle, robot, scale. So director.py can drive it unchanged.
Arms are square blocks with a true mitred elbow (shape key driven by the elbow's X rotation), so they survive animation.
Local figure frame: Z up, faces -Y. +X = viewer's right when seen from the front."""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
import brick_engine as E
from brick_engine import empty, hexc, _link
from ref_specs import SPECS, K

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.abspath(os.path.join(HERE, "..", "..", "tex"))
EXPRS = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry", "squint"]
_M = {}


def reset():
    _M.clear()


# ------------------------------------------------------------------ materials
def pmat(name, col, rough=0.45, coat=0.08, bump=0.0, bscale=6.0, sss=0.0, ao=None, metallic=0.0, spec=0.4, mottle=0.0):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
    c = hexc(col) if isinstance(col, str) else col
    b.inputs["Base Color"].default_value = tuple(c) + (1,); b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.3
    b.inputs["Metallic"].default_value = metallic; b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1, .35, .2); b.inputs["Subsurface Scale"].default_value = 0.06
    if bump or mottle:
        tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = bscale; nz.inputs["Detail"].default_value = 4
        L.new(tc.outputs["Object"], nz.inputs["Vector"])
        if bump:
            bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05
            L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
        if mottle:
            mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7
            mr.inputs["To Min"].default_value = 1 - mottle; mr.inputs["To Max"].default_value = 1 + mottle; L.new(nz.outputs["Fac"], mr.inputs["Value"])
            vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs[0].default_value = c; L.new(mr.outputs[0], vm.inputs["Scale"]); L.new(vm.outputs[0], b.inputs["Base Color"])
    if ao:   # darken creases: ao = (crease colour, distance)
        a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = ao[1]; a.samples = 6
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        e[0].position = .2; e[0].color = tuple(hexc(ao[0])) + (1,); e[1].position = .8; e[1].color = tuple(c) + (1,)
        L.new(a.outputs["AO"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    _M[name] = m; return m


def texmat(name, img, scale, rough=0.75, bump=0.4, himg=None, coat=0.0, gain=1.0):
    """weave material on the mesh's UVs (UVs are in world units; scale = tiles per unit)"""
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
    uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, 1)
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img), check_existing=True); t.interpolation = "Cubic"
    L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], t.inputs[0])
    out = t.outputs["Color"]
    # broad tonal drift so big flat faces never look like wallpaper
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .3; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = .85 * gain; mr.inputs["To Max"].default_value = 1.12 * gain
    L.new(nz.outputs["Fac"], mr.inputs["Value"]); vm = N.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; L.new(out, vm.inputs[0]); L.new(mr.outputs[0], vm.inputs["Scale"])
    L.new(vm.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = .3
    h = t
    if himg:
        h = N.new("ShaderNodeTexImage"); h.image = bpy.data.images.load(os.path.join(TEX, himg), check_existing=True); h.image.colorspace_settings.name = "Non-Color"; L.new(mp.outputs[0], h.inputs[0])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
    L.new(h.outputs["Color"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
    _M[name] = m; return m


def imgmat(name, path, rough=0.5, alpha=True, coat=0.05, emit=0.0):
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = "CLIP" if alpha else "EXTEND"; t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha: nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = .4
    _M[name] = m; return m


# ------------------------------------------------------------------ mesh helpers
def _uvbox(me, off=(0, 0)):
    uv = me.uv_layers.new(name="UVMap").data
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((c.y, c.z) if ax == 0 else (c.x, c.z) if ax == 1 else (c.x, c.y))


def _finish(name, me, mat, parent, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0, seg=4, angle=35, smooth=True, wn=True):
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    _link(o, parent)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = "ANGLE"; md.angle_limit = math.radians(angle); md.use_clamp_overlap = False
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bevel and wn: o.modifiers.new("wn", "WEIGHTED_NORMAL")
    return o


def block(name, size, loc, mat, parent, bevel=0.07, seg=4, rot=(0, 0, 0), taper=(1, 1)):
    x, y, z = [s / 2 for s in size]; tx, ty = taper
    v = [(sx * x * (tx if sz > 0 else 1), sy * y * (ty if sz > 0 else 1), sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); _uvbox(me)
    return _finish(name, me, mat, parent, loc, rot, min(bevel, min(size) * .49), seg)


def plate(name, pts, y, thick, mat, parent, bevel=0.012, seg=2, rot=(0, 0, 0), loc=(0, 0, 0)):
    """polygon in the XZ plane, front face at y, extruded back by `thick`"""
    ar = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if ar < 0: pts = pts[::-1]
    n = len(pts); v = [(x, y, z) for x, z in pts] + [(x, y + thick, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); _uvbox(me)
    return _finish(name, me, mat, parent, loc, rot, bevel, seg)


def stroke(name, pts, r, mat, parent, closed=False, loc=(0, 0, 0)):
    """thin raised seam / wire through 3D points"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = closed; cu.materials.append(mat); o = bpy.data.objects.new(name, cu); o.location = loc
    return _link(o, parent)


def ring(name, R, r, mat, parent, loc, axis="Y", nu=40, sx=1.0, sz=1.0):
    pts = [(R * sx * math.cos(a), 0, R * sz * math.sin(a)) if axis == "Y" else (R * sx * math.cos(a), R * sz * math.sin(a), 0) for a in [2 * math.pi * i / nu for i in range(nu)]]
    return stroke(name, pts, r, mat, parent, True, loc)


def dome(name, r, h, loc, mat, parent, rot=(0, 0, 0)):
    o = E.sphere(name, r, loc, mat, parent, scale=(1, h / r, 1), seg=20); o.rotation_euler = rot; return o


def _cr(P, t):
    n = len(P) - 1; f = min(max(t, 0) * n, n - 1e-6); i = int(f); u = f - i
    a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
    return .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)


class Locks:
    """collects swept hair locks into one mesh. Lock = tapered, grooved, flattened tube lying on the skull."""
    def __init__(self, cen=(0, .05, 0)): self.V, self.F, self.cen = [], [], Vector(cen)

    def add(self, pts, w, h, groove=.22, strands=3, tip=.15, root=.55, seg=22, ring=26, peak=.35, sharp=False, up=None):
        P = [Vector(p) for p in pts]; V, F = self.V, self.F; base = len(V)
        for i in range(seg + 1):
            t = i / seg; c = _cr(P, t); tan = (_cr(P, min(1, t + .02)) - _cr(P, max(0, t - .02))).normalized()
            out = Vector(up) if up else c - self.cen
            out = (out - tan * out.dot(tan)).normalized(); side = tan.cross(out)
            k = root + (1 - root) * math.sin(min(1, t / peak) * math.pi / 2) if t < peak else 1 - (1 - tip) * ((t - peak) / (1 - peak)) ** 2.0
            ca = 1.0
            if t < .06: ca = math.sqrt(max(0, 1 - (1 - t / .06) ** 2))
            if t > .94 and not sharp: ca = math.sqrt(max(0, 1 - ((t - .94) / .06) ** 2))
            k = max(.012, k * ca)
            for j in range(ring):
                a = 2 * math.pi * j / ring; u, v = math.cos(a), math.sin(a)
                su = math.copysign(abs(u) ** .8, u); g = 1.0
                if v > 0: g = 1 - groove * (.5 - .5 * math.cos(2 * math.pi * strands * (u * .5 + .5)))
                V.append(c + side * (w * k * su) + out * (h * k ** .7 * v * g))
        for i in range(seg):
            for j in range(ring):
                a, b = base + i * ring + j, base + i * ring + (j + 1) % ring; F.append((a, b, b + ring, a + ring))
        F.append(tuple(base + j for j in range(ring))[::-1]); F.append(tuple(base + seg * ring + j for j in range(ring)))
        return self

    def build(self, name, mat, parent, loc=(0, 0, 0), fuse=0, smooth=4):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in self.V], [], self.F); me.update()
        if fuse: me = _fuse(name, me, fuse, smooth)
        return _finish(name, me, mat, parent, loc)


def blob(name, balls, mat, parent, loc=(0, 0, 0), voxel=.016, smooth=4):
    """fused lobes: ellipsoids (x, y, z, rx, ry, rz) -> voxel remesh -> light smooth -> baked static mesh"""
    bm = bmesh.new()
    for b in balls:
        r = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in r["verts"]: v.co = Vector((v.co.x * b[3] + b[0], v.co.y * b[4] + b[1], v.co.z * b[5] + b[2]))
    me = bpy.data.meshes.new(name + "_src"); bm.to_mesh(me); bm.free()
    return _finish(name, _fuse(name, me, voxel, smooth), mat, parent, loc)


def _fuse(name, me, voxel, smooth):
    """voxel remesh + light smooth, baked to a static mesh: overlapping locks become one soft vinyl sculpt"""
    t = bpy.data.objects.new(name + "_src", me); _link(t)
    rm = t.modifiers.new("r", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel; rm.use_smooth_shade = True
    s = t.modifiers.new("s", "SMOOTH"); s.factor = .6; s.iterations = smooth
    dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); m2.name = name
    bpy.data.objects.remove(t, do_unlink=True); m2.materials.clear(); return m2


def claw(name, w, d, mat, parent, loc, sq=3.4, h=1.06, slot=.15, hole=.215, rot=(0, 0, 0)):
    """open C-hand: thick rounded block, slot opening away from the wrist (-Z). wrist at z=0, extruded along Y"""
    H = w * h; g = w * slot; r = w * hole; hz = -H * .56; pts = []
    def se(a):
        c, s = math.cos(a), math.sin(a); return (w / 2 * math.copysign(abs(c) ** (2 / sq), c), -H / 2 + H / 2 * math.copysign(abs(s) ** (2 / sq), s))
    n = 64; ring_ = [se(-math.pi / 2 + 2 * math.pi * i / n) for i in range(n + 1)]
    outer = [p for p in ring_ if not (abs(p[0]) < g and p[1] < -H / 2)]
    zb = -H
    a0 = math.asin(min(1, g / r))
    inner = [(-g, zb * .97)] + [(r * math.sin(-a0 - (2 * math.pi - 2 * a0) * i / 20), hz - r * math.cos(-a0 - (2 * math.pi - 2 * a0) * i / 20)) for i in range(21)] + [(g, zb * .97)]
    pts = outer + inner
    clean = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, clean[-1]) > w * .012: clean.append(p)
    o = plate(name, clean, -d / 2, d, mat, parent, bevel=w * .075, seg=4, loc=loc, rot=rot)
    o.modifiers["bev"].angle_limit = math.radians(50); o.modifiers["bev"].use_clamp_overlap = True
    return o


# ------------------------------------------------------------------ looks
LOOK = {
 "TEEN": dict(skin="#EAB892", hair="#17181C", crease="#050506", main="#2A66BE", aw=.70, bevel=.07, dt=.86, sq=3.6),
 "GRANDPA": dict(skin="#E9B691", hair="#C6CACF", crease="#5E646E", aw=.70, bevel=.08, dt=.88, sq=3.6),
 "GRANDMA": dict(skin="#E3B089", hair="#9C9FA4", crease="#4A4D53", aw=.56, bevel=.13, dt=.86, sq=2.3),
 "MOM": dict(skin="#EBB992", hair="#17171B", crease="#050506", aw=.64, bevel=.07, dt=.80, sq=3.8),
 "GIRL": dict(skin="#ECB892", hair="#17171B", crease="#050506", aw=.42, bevel=.10, dt=.78, sq=2.3),
}


class Figure:
    def __init__(self, name, spec=None, cid=None):
        self.name = name; self.cid = cid or name; self.S = SPECS[self.cid]; self.L = LOOK[self.cid]
        self.scale = 1.0; self.robot = False; self.claws = {}
        self.mouths, self.brows, self.props, self.extra_toggle, self.faces, self.legs, self.arms, self.elbows = {}, {}, {}, {}, {}, {}, {}, {}
        n, S, L, c = self.name, self.S, self.L, self.cid
        self.root = empty(f"{n}_root")
        self.skin = pmat(f"{c}_skin", L["skin"], .48, .04, bump=.03, bscale=3, sss=.12)
        self.hairm = pmat(f"{c}_hair", L["hair"], .5 if c in ("TEEN", "MOM", "GIRL") else .45, .0 if c in ("TEEN", "MOM", "GIRL") else .08, ao=(L["crease"], .10), spec=.35)
        tx0, tx1, ty0, ty1 = S["torso"]; self.tw, self.th = (tx1 - tx0) * K, (ty1 - ty0) * K; self.dt = L["dt"]
        lx0, lx1, ly0, ly1 = S["legs"]; g = S["ground"]
        self.hips_z = (g - ly0) * K
        self.hips = empty(f"{n}_hips", (0, 0, self.hips_z), self.root)
        self.torso = empty(f"{n}_torso", (0, 0, (g - ty1) * K - self.hips_z), self.hips)
        self._legs((lx1 - lx0) * K)
        getattr(self, "_body_" + c)()
        self._arms()
        hx0, hx1, hy0, hy1 = S["head"]; self.hw, self.hh = (hx1 - hx0) * K, (hy1 - hy0) * K; self.hd = self.hw * .98
        self.head = empty(f"{n}_head", (0, 0, self.th), self.torso)
        self.hc = max(.02, (ty0 - hy1) * K) + .025 + self.hh / 2
        self.neck = E.cyl(f"{n}_neck", self.hw * .3, .22, (0, 0, .0), self.skin, self.head, seg=28)
        self.hb = .17 if c in ("GRANDPA", "GRANDMA") else .15
        block(f"{n}_headm", (self.hw, self.hd, self.hh), (0, 0, self.hc), self.skin, self.head, self.hb, seg=7)
        self.head_z = self.hips_z + self.torso.location.z + self.th + self.hc
        self.face = empty(f"{n}_face", (0, -self.hd / 2, self.hc), self.head)
        self.hp = empty(f"{n}_hairpivot", (0, 0, self.hc), self.head)
        self._faces(); getattr(self, "_hair_" + c)()

    # ---- legs
    def _legs(self, w):
        n, c = self.name, self.cid; S = self.S
        col = {"TEEN": "#2A5282", "GRANDPA": "#4B2E1F", "GRANDMA": "#1B1A1C", "MOM": "#1A1C28", "GIRL": "#223A66"}[c]
        m = pmat(f"{c}_pants", col, .6, 0, bump=.05, mottle=.08); sh = pmat(f"{c}_shoe", {"TEEN": "#C9CDD4", "GIRL": "#E8E6E2"}.get(c, "#151314"), .35, .3)
        d = self.dt * .92; lw = w / 2 - .02; self.legm = m
        block(f"{n}_pelvis", (w * .98, d, .3), (0, 0, -.12), m, self.hips, .05)
        Ln = self.hips_z - .05; sk = .28 if c in ("GIRL",) else .12 if c == "MOM" else 0
        for s, sx in (("L", -1), ("R", 1)):
            p = empty(f"{n}_leg{s}", (sx * w / 4, 0, -.05 - .16), self.hips); L_ = Ln - .16
            block(f"{n}_leg{s}m", (lw, d, L_ - .2 - sk), (0, 0, -(L_ - .2 - sk) / 2 + .14), m, p, .06)
            if sk: block(f"{n}_ank{s}", (lw * .9, d * .85, sk + .2), (0, 0, -(L_ - .3 - sk / 2) + .1), self.skin, p, .05)
            block(f"{n}_shoe{s}", (lw * 1.02, d * 1.22, .3), (0, -d * .1, -L_ + .15), sh, p, .09)
            if c == "TEEN": block(f"{n}_upper{s}", (lw * 1.0, d * .8, .22), (0, d * .06, -L_ + .32), pmat("teen_shoeb", "#3E6FB5", .6, 0), p, .06)
            self.legs[s] = p

    # ---- bodies
    def _torso_block(self, mat, bevel=None, taper=(1, 1)):
        return block(f"{self.name}_torsom", (self.tw, self.dt, self.th), (0, 0, self.th / 2), mat, self.torso, bevel or self.L["bevel"], taper=taper)

    def _body_TEEN(self):
        n, t = self.name, self.torso; w, h, f = self.tw, self.th, -self.dt / 2
        j = self.sleeve = pmat("TEEN_jacket", self.L["main"], .62, .0, bump=.10, bscale=2.6, mottle=.07, spec=.3)
        jd = pmat("TEEN_jacketD", "#123F8C", .7, 0); wh = pmat("TEEN_shirt", "#E6E1D8", .75, 0, bump=.06, bscale=3); gold = pmat("TEEN_gold", "#B5812A", .6, 0); wt = pmat("TEEN_white", "#EFEAE0", .6, 0)
        self._torso_block(j)
        x0, x1 = -.24, .26   # opening
        plate(f"{n}_shirt", [(x0 - .06, .0), (x1 + .06, .0), (x1 + .06, h - .03), (x0 - .06, h - .03)], f - .012, .05, wh, t)
        nb = [(-.16, h + .005), (.18, h + .005), (.14, h - .09), (.06, h - .13), (-.04, h - .13), (-.12, h - .09)]
        plate(f"{n}_nk", nb, f - .017, .05, self.skin, t, .004); stroke(f"{n}_nkr", [(x, f - .018, z) for x, z in nb[2:] + nb[:1]][0:4], .014, wt, t)
        for sx, a, b in ((-1, -w / 2 + .012, x0), (1, x1, w / 2 - .012)):
            top = [(a, .0), (b, .0), (b, h - .12), (b + sx * .10, h - .02), (a, h - .02)] if sx < 0 else [(a, 0), (b, 0), (b, h - .02), (a + .10, h - .02), (a, h - .12)]
            plate(f"{n}_pan{sx}", top, f - .05, .08, j, t, .02, 3)
            e = b if sx < 0 else a; o = w / 2 - .02
            col = [(e, h - .30), (e + sx * .02, h - .02), (sx * .52, h + .0), (sx * .44, h - .20)]
            plate(f"{n}_col{sx}", col, f - .072, .05, j, t, .014)
            pc = sx * .50; pz = h * .60
            plate(f"{n}_pk{sx}", [(pc - .16, pz - .2), (pc + .16, pz - .2), (pc + .16, pz + .14), (pc - .16, pz + .14)], f - .06, .04, j, t, .008)
            stroke(f"{n}_pks{sx}", [(pc - .165, f - .056, pz + .1), (pc - .165, f - .056, pz - .2), (pc + .165, f - .056, pz - .2), (pc + .165, f - .056, pz + .1)], .006, jd, t)
            plate(f"{n}_fl{sx}", [(pc - .18, pz + .06), (pc, pz + .01), (pc + .18, pz + .06), (pc + .18, pz + .17), (pc - .18, pz + .17)], f - .075, .04, j, t, .01)
            stroke(f"{n}_fls{sx}", [(pc - .18, f - .072, pz + .055), (pc, f - .072, pz + .005), (pc + .18, f - .072, pz + .055)], .006, jd, t)
            dome(f"{n}_pb{sx}", .022, .014, (pc, f - .078, pz + .065), wt, t)
            for (z, hh, m) in ((.235, .035, gold), (.19, .055, wt), (.145, .035, gold)):   # striped hem, open at the front
                xa, xb = (-w / 2 - .006, e) if sx < 0 else (e, w / 2 + .006)
                block(f"{n}_hem{sx}{z}", (xb - xa, self.dt + .115, hh), ((xa + xb) / 2, 0, z), m, t, .008, 2)
            block(f"{n}_hemb{sx}", ((xb - xa) * .999, self.dt + .105, .14), ((xa + xb) / 2, 0, .06), j, t, .02, 2)
        for i in range(24):   # zip teeth
            block(f"{n}_zip{i}", (.018, .012, .03), (x0 - .012, f - .053, .3 + i * (h - .5) / 24), wt, t, .004, 1)

    def _body_GRANDPA(self):
        n, t = self.name, self.torso; w, h, f = self.tw, self.th, -self.dt / 2
        tw = self.sleeve = texmat("tweed", "herring.png", 2.6, .85, .5); ln = pmat("GRANDPA_line", "#1F140D", .7, 0)
        wh = pmat("GRANDPA_shirt", "#E9E5DC", .7, 0, bump=.05, bscale=3); red = pmat("GRANDPA_bow", "#7E1219", .55, .05, bump=.08); brn = self.legm
        self._torso_block(tw); y = f - .012
        plate(f"{n}_shirt", [(-.36, h - .01), (.36, h - .01), (.19, .45), (.17, .12), (-.17, .12), (-.19, .45)], y, .05, wh, t)
        stroke(f"{n}_plk", [(.07, y - .002, h - .2), (.07, y - .002, .2)], .005, pmat("GRANDPA_shl", "#B9B3A6", .8, 0), t); stroke(f"{n}_plk2", [(-.07, y - .002, h - .2), (-.07, y - .002, .2)], .005, pmat("GRANDPA_shl", "#B9B3A6"), t)
        for i in range(4): dome(f"{n}_bt{i}", .026, .012, (0, y - .004, h - .42 - .24 * i), pmat("GRANDPA_shb", "#CFC8B8", .4, .2), t)
        for s in (-1, 1):   # collar wings, lapels, front edges
            plate(f"{n}_cw{s}", [(s * .05, h - .06), (s * .30, h + .01), (s * .36, h - .02), (s * .22, h - .23)], y - .03, .04, wh, t, .01)
            lap = [(s * .34, h - .0), (s * .56, h - .0), (s * .60, h - .30), (s * .50, h - .34), (s * .63, h - .42), (s * .50, h - .75), (s * .21, .40), (s * .19, .46)]
            plate(f"{n}_lap{s}", lap, f - .075, .08, tw, t, .012); stroke(f"{n}_lapl{s}", [(x, f - .072, z) for x, z in lap[1:7]], .011, ln, t); stroke(f"{n}_lape{s}", [(x, f - .072, z) for x, z in (lap[0], lap[7], lap[6])], .010, ln, t)
            stroke(f"{n}_fe{s}", [(s * .19, f - .004, .43), (s * .17, f - .004, .0)], .010, ln, t)
            stroke(f"{n}_lpk{s}", [(s * .34, f - .002, .22), (s * .70, f - .002, .24), (s * .70, f - .002, .13), (s * .34, f - .002, .11), (s * .34, f - .002, .22)], .009, ln, t)
        stroke(f"{n}_wpk", [(.42 + .16, f - .002, h * .52), (.72, f - .002, h * .55), (.72, f - .002, h * .50), (.58, f - .002, h * .47), (.58, f - .002, h * .52)], .009, ln, t)
        block(f"{n}_belt", (.34, .05, .1), (0, f + .005, .09), brn, t, .01); 
        bz = h - .16; by = f - .10
        bl = []
        for s in (-1, 1):
            pts = [(s * .02, bz + .05), (s * .15, bz + .125), (s * .235, bz + .12), (s * .25, bz), (s * .235, bz - .125), (s * .15, bz - .12), (s * .02, bz - .05)]
            plate(f"{n}_bow{s}", pts, by - .025, .10, red, t, .035, 4)
            for dz in (-.03, .035): stroke(f"{n}_bwf{s}{dz}", [(s * .05, by - .027, bz + dz * .5), (s * .17, by - .031, bz + dz * 1.5)], .008, pmat("GRANDPA_bowd", "#5E0B12", .6, 0), t)
        block(f"{n}_knot", (.11, .12, .13), (0, by + .02, bz), red, t, .035)

    def _body_GRANDMA(self):
        n, t = self.name, self.torso; w, h, f = self.tw * 1.02, self.th, -self.dt / 2; self.tw = w
        k = self.sleeve = texmat("knitG", "knitG.png", 2.7, .8, .55, "knitG_h.png"); dk = pmat("GRANDMA_line", "#123A1C", .8, 0)
        bl = pmat("GRANDMA_blouse", "#BDB396", .75, 0, bump=.04); bd = pmat("GRANDMA_blouseD", "#6E6449", .8, 0); btn = pmat("GRANDMA_btn", "#2F6B38", .35, .3)
        self._torso_block(k, .17, taper=(.88, .92)); y = f + .035
        rot = (math.radians(-2.0), 0, 0)
        g = empty(f"{n}_front", (0, y - .012, 0), t); g.rotation_euler = (math.radians(-1.6), 0, 0)
        vn = [(-.45, h - .02), (.45, h - .02), (.03, h - .78), (-.03, h - .78)]
        plate(f"{n}_vn", vn, -.012, .06, bl, g, .006)
        for s in (-1, 1):
            stroke(f"{n}_nb{s}", [(s * .47, .0, h - .02), (s * .26, -.02, h - .38), (s * .045, -.025, h - .79), (s * .045, -.02, .05)], .040, k, g)
            stroke(f"{n}_nl{s}", [(s * .525, .0, h - .02), (s * .315, -.022, h - .39), (s * .095, -.03, h - .80), (s * .095, -.024, .05)], .009, dk, g)
            c = [(s * .008, h - .15), (s * .06, h - .06), (s * .18, h - .0), (s * .36, h - .0), (s * .355, h - .09), (s * .33, h - .16), (s * .28, h - .225), (s * .20, h - .25), (s * .12, h - .235), (s * .05, h - .195)]
            plate(f"{n}_cl{s}", c, -.052, .05, bl, g, .014, 3); stroke(f"{n}_cll{s}", [(x, -.050, z) for x, z in c + c[:1]], .007, bd, g)
        stroke(f"{n}_bp", [(0, -.014, h - .2), (0, -.014, h - .7)], .005, bd, g)
        for i in range(2): dome(f"{n}_bb{i}", .022, .012, (0, -.018, h - .36 - .14 * i), pmat("GRANDMA_bb", "#C9BD9C", .4, .3), g)
        for i in range(4): E.cyl(f"{n}_btn{i}", .042, .03, (0, -.045 + .01 * (i == 3), h - .80 - i * .17), btn, g, rot=(math.pi / 2, 0, 0), bevel=.01); ring(f"{n}_btr{i}", .046, .007, dk, g, (0, -.05 + .01 * (i == 3), h - .80 - i * .17))
        block(f"{n}_hem", (w * 1.01, self.dt * 1.01, .13), (0, 0, .05), k, t, .05)

    def _body_MOM(self):
        n, t = self.name, self.torso; w, h, f = self.tw, self.th, -self.dt / 2
        s_ = self.sleeve = pmat("MOM_shirt", "#E8E3DA", .75, 0, bump=.08, bscale=2.4, spec=.3); a = pmat("MOM_apron", "#B23246", .65, 0, bump=.09, bscale=2.2, mottle=.05, spec=.3); ad = pmat("MOM_aprond", "#6E1020", .7, 0); g = pmat("MOM_grey", "#AFA79A", .8, 0)
        self._torso_block(s_)
        nk = [(-.27, h + .004), (.27, h + .004), (.17, h - .10), (.05, h - .15), (.0, h - .32), (-.05, h - .15), (-.17, h - .10)]
        plate(f"{n}_nk", nk, f - .006, .05, self.skin, t, .003); stroke(f"{n}_nkl", [(x, f - .008, z) for x, z in nk[1:] + nk[:1]], .012, s_, t); stroke(f"{n}_nkg", [(x * 1.12, f - .003, z - .02) for x, z in nk[1:] + nk[:1]], .005, g, t)
        top = h - .40; bib = [(-.42, top), (.42, top), (.45, top - .3), (.60, .42), (.60, .0), (-.60, .0), (-.60, .42), (-.45, top - .3)]
        plate(f"{n}_bib", bib, f - .05, .06, a, t, .02, 3); i = .035
        def dash(p, q, m=16):
            for j in range(m):
                A = Vector(p).lerp(Vector(q), (j + .2) / m); B = Vector(p).lerp(Vector(q), (j + .8) / m); stroke(f"{n}_st", [A, B], .005, ad, t)
        dash((-.38, f - .05, top - i), (.38, f - .05, top - i))
        for s in (-1, 1):
            plate(f"{n}_str{s}", [(s * .29, top - .02), (s * .41, top - .02), (s * .43, h + .012), (s * .31, h + .012)], f - .042, .06, a, t, .012); block(f"{n}_strb{s}", (.12, self.dt * .96, .03), (s * .37, 0, h + .006), a, t, .012, 2)
            dash((s * .40, f - .05, top - .04), (s * .43, f - .05, top - .3), 7); dash((s * .43, f - .05, top - .3), (s * .565, f - .05, .42), 8)
        block(f"{n}_sash", (w * 1.012, self.dt * 1.015, .11), (0, .0, .30), a, t, .02, 2)
        # skirt of the apron: follows the thighs when seated (driver on the left leg)
        fl = empty(f"{n}_flap", (0, f * .92, .02), t); p = plate(f"{n}_skirt", [(-.60, .02), (.60, .02), (.62, -.72), (.58, -.76), (-.58, -.76), (-.62, -.72)], -.085, .05, a, fl, .02, 3); self.flap = fl
        d = fl.driver_add("rotation_euler", 0).driver; v = d.variables.new(); v.name = "a"; v.type = "TRANSFORMS"; v.targets[0].id = self.legs["L"]; v.targets[0].transform_type = "ROT_X"; v.targets[0].transform_space = "LOCAL_SPACE"; d.expression = "min(0, a*0.93)"

    def _body_GIRL(self):
        n, t = self.name, self.torso; w, h, f = self.tw, self.th, -self.dt / 2
        k = self.sleeve = texmat("knitY", "knitY.png", 2.4, .8, .5, "knitY_h.png"); d = pmat("GIRL_line", "#B07A1E", .8, 0)
        self._torso_block(k, .11, taper=(.93, .95))
        block(f"{n}_hem", (w * 1.01, self.dt * 1.01, .15), (0, 0, .07), k, t, .05); stroke(f"{n}_hl", [(-w * .47, f - .012, .16), (w * .47, f - .012, .16)], .007, d, t)
        for r, z in ((.36, 0), (.30, .012), (.25, .02)): stroke(f"{n}_cr{r}", [(r * math.cos(q), f * .97 - .0 + .03 * (.36 - r), h - .02 - r * .52 * math.sin(q)) for q in [math.pi * i / 16 for i in range(17)]], .030 if r == .30 else .008, k if r == .30 else d, t)
        plate(f"{n}_nk", [(r_ * math.cos(q), h - .0 - r_ * .5 * math.sin(q)) for r_ in (.27,) for q in [math.pi * i / 14 for i in range(15)]], f + .008, .05, self.skin, t, .003)

    # ---- arms
    def _arms(self):
        n, c, S, L = self.name, self.cid, self.S, self.L; aw = L["aw"]; ad = min(self.dt * .96, aw * 1.0); b = L["bevel"]
        ref = S["armR"]; Ln = (ref[3] - ref[1]) * K; sm = self.sleeve
        soft = c in ("GRANDMA", "GIRL")
        for s, sx in (("L", -1), ("R", 1)):
            px = sx * (self.tw / 2 * (.88 if c == "GRANDMA" else .95 if c == "GIRL" else 1) + aw / 2 - (.05 if soft else .0)); r = aw * .5
            piv = empty(f"{n}_arm{s}", (px, 0, self.th - r - (.02 if soft else 0)), self.torso)
            geo = empty(f"{n}_armgeo{s}", (0, 0, 0), piv)
            if soft: geo.rotation_euler = (0, math.radians(-sx * (9 if c == "GRANDMA" else 5)), 0)
            up = Ln * .50 - r; zw = -(Ln - r) + up; elb = empty(f"{n}_elbow{s}", (0, 0, -up), geo)
            short = c == "MOM"
            tp = .96
            if short:
                self._arm(f"{n}_armm{s}", aw * .92, ad * .92, r * .5, up, zw, self.skin, geo, elb, b)
                block(f"{n}_slv{s}", (aw * 1.04, ad * 1.04, r + up * .45), (0, 0, (r - up * .45) / 2), sm, geo, b, 4, taper=(.97, .97))
            else:
                self._arm(f"{n}_armm{s}", aw, ad, r, up, zw + .02, sm, geo, elb, b)
            cz = zw; W, Dp = aw * 1.0, ad * 1.0
            if c == "TEEN":
                g, w_ = pmat("TEEN_gold", "#B5812A"), pmat("TEEN_white", "#EFEAE0")
                for z, hh, m in ((.20, .04, g), (.155, .055, w_), (.11, .04, g)): block(f"{n}_cf{s}{z}", (W * 1.035, Dp * 1.035, hh), (0, 0, cz + z), m, elb, .012, 2)
                block(f"{n}_cfe{s}", (W * 1.0, Dp * 1.0, .09), (0, 0, cz + .06), sm, elb, .03, 2)
            elif c == "GRANDPA":
                block(f"{n}_cf{s}", (W * .97, Dp * .97, .15), (0, 0, cz + .015), pmat("GRANDPA_cuff", "#E9E6DF", .6, 0), elb, .03, 3); stroke(f"{n}_cfl{s}", [(q[0] * W * .5, q[1] * Dp * .5, cz + .02) for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .001, pmat("GRANDPA_line", "#1F140D"), elb, True)
            elif soft:
                block(f"{n}_cf{s}", (W * 1.02, Dp * 1.02, .13), (0, 0, cz + .06), sm, elb, .05, 3)
            hand = empty(f"{n}_hand{s}", (0, 0, cz), elb)
            hw = aw * (.92 if not soft else .88); 
            self.claws[s] = claw(f"{n}_handm{s}", hw, ad * (.86 if not soft else .74), self.skin, hand, (0, 0, .03), sq=L["sq"], h=1.0 if not soft else 1.12)
            self.arms[s] = piv; self.elbows[s] = elb; self.props[f"hand{s}"] = hand

    def _arm(self, name, w, d, top, up, zw, mat, geo, elb, bevel):
        """ONE continuous square arm, shoulder to wrist (UVs run through the elbow). The elbow ring slides to the mitre plane
        (shape key, driven by the elbow angle), the wrist ring is hooked to the elbow empty, and a weighted bevel then rounds the
        elbow, so it is a solid bent block at every angle and animates from plain elbow keyframes."""
        x, y = w / 2, d / 2; R4 = ((-x, -y), (x, -y), (x, y), (-x, y)); V = [(a, b, top) for a, b in R4] + [(a, b, -up) for a, b in R4] + [(a, b, -up + zw) for a, b in R4]
        F = [(0, 1, 2, 3), (11, 10, 9, 8)] + [(k + 4 + i, k + 4 + (i + 1) % 4, k + (i + 1) % 4, k + i) for k in (0, 4) for i in range(4)]
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); _uvbox(me)
        bw = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in me.edges:
            i, j = sorted(e.vertices); mid = 4 <= i < 8 and 4 <= j < 8
            bw.data[e.index].value = 0.0 if mid and abs(V[i][0] - V[j][0]) < 1e-6 else 1.0
        o = bpy.data.objects.new(name, me); me.materials.append(mat); _link(o, geo)
        o.shape_key_add(name="Basis"); k = o.shape_key_add(name="mitre"); k.slider_min, k.slider_max = -10, 10
        for i in range(4, 8): k.data[i].co.z += V[i][1]
        dr = k.driver_add("value").driver; q = dr.variables.new(); q.name = "a"; q.type = "TRANSFORMS"; q.targets[0].id = elb; q.targets[0].transform_type = "ROT_X"; q.targets[0].transform_space = "LOCAL_SPACE"; dr.expression = "tan(a/2)"
        vg = o.vertex_groups.new(name="fore"); vg.add([8, 9, 10, 11], 1.0, "REPLACE")
        hk = o.modifiers.new("fore", "HOOK"); hk.object = elb; hk.vertex_group = "fore"; hk.falloff_type = "NONE"
        bpy.context.view_layer.update(); hk.matrix_inverse = elb.matrix_world.inverted() @ o.matrix_world
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel * 1.15; md.segments = 5; md.limit_method = "WEIGHT"; md.use_clamp_overlap = False
        for p in me.polygons: p.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL"); return o

    # ---- face
    def _faces(self):
        n, c = self.name, self.cid; W, H, b = self.hw, self.hh, self.hb; m = 28; v, f, uv = [], [], []
        for j in range(m + 1):
            for i in range(m + 1):
                x, z = (i / m - .5) * W * .985, (j / m - .5) * H * .985
                dx, dz = max(0, abs(x) - (W / 2 - b)), max(0, abs(z) - (H / 2 - b)); q = min(b * b * .97, dx * dx + dz * dz)
                v.append((x, b - math.sqrt(b * b - q) - .004, z)); uv.append((x / W + .5, z / H + .5))
        f = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(m) for i in range(m)]
        me = bpy.data.meshes.new(f"{n}_decal"); me.from_pydata(v, [], f); u = me.uv_layers.new(name="UVMap").data
        for l in me.loops: u[l.index].uv = uv[l.vertex_index]
        for p in me.polygons: p.use_smooth = True
        for e in EXPRS:
            for t in (False, True):
                mt = imgmat(f"{c}_f_{e}{t}", os.path.join(TEX, f"{c}_{e}{'_talk' if t else ''}.png"), .42)
                o = bpy.data.objects.new(f"{n}_face_{e}{'_t' if t else ''}", me.copy()); o.data.materials.append(mt); _link(o, self.face); o.visible_shadow = False
                o.hide_render = not (e == "smile" and not t); self.faces[(e, t)] = [o]

    def rest(self, s, yaw=0.0, bend=72.0, lift=0.0, roll=90.0, curl=-80.0, out=0.0):
        """brick-style arm pose (deg): upper arm hangs down (lift = swing forward, out = away from the body), forearm turned `yaw`
        inwards and bent up by `bend`. roll/curl orient the C-hand: 90/-80 = palm down hooked over a table, 0/0 = open C pointing on"""
        q = 1 if s == "L" else -1; r = math.radians
        self.arms[s].rotation_euler = (r(-lift), r(q * out), r(q * yaw)); self.elbows[s].rotation_euler = (r(-bend), 0, 0); self.grip(s, roll, curl)

    def grip(self, s, roll=0.0, curl=0.0):
        o = self.claws[s]; w = LOOK[self.cid]["aw"] * (.92 if self.cid not in ("GRANDMA", "GIRL") else .88); c = Vector((0, 0, -w * .52))
        M = Matrix.Rotation(math.radians(roll), 3, "Z") @ Matrix.Rotation(math.radians(curl), 3, "Y"); o.rotation_euler = M.to_euler(); o.location = c + Vector((0, 0, .03)) - M @ c

    def expr(self, e, talk=False):
        for (k, t), os_ in self.faces.items():
            for o in os_: o.hide_render = not (k == e and t == talk)

    def fx(self, px, py):   # face-canvas px (sheet px inside the head rect) -> face-local x, z
        return (px * K - self.hw / 2, self.hh / 2 - py * K)

    # ---- hair (head-centre frame; a, b, c = half sizes)
    def _hair_TEEN(self):
        n, hp, m = self.name, self.hp, self.hairm; a, b, c = self.hw / 2, self.hd / 2, self.hh / 2; B = []
        B += [(0, .05, c - .02, a * 1.10, b * 1.05, .22), (0, .08, c + .10, a * .80, b * .80, .26)]
        # fringe: broad upright lobes, shallow creases, overhanging the forehead and wrapping the corners
        for i, x in enumerate((-.53, -.27, .0, .27, .53)):
            B.append((x, -b - .0 + (.03 if abs(x) > .4 else 0), c - .035 + (.015 if i % 2 else -.01), .215, .19, .25))
        for s in (-1, 1):
            for y, z in ((-.42, .0), (-.10, .02), (.22, .02), (.50, -.01)): B.append((s * (a - .02), y, c - .06 + z, .17, .26, .21))
        for i, (x, y, z, r) in enumerate([(-.38, -.33, .07, .30), (.02, -.40, .11, .32), (.40, -.32, .07, .30), (-.24, -.02, .17, .36), (.20, .0, .18, .36), (-.42, .18, .07, .31), (.43, .20, .07, .31), (-.2, .38, .11, .34), (.22, .38, .10, .34)]):
            B.append((x, y, c + z - .03, r, r * 1.0, r * .72))
        for x in (-.40, .0, .40): B.append((x, b - .0, c - .08, .27, .16, .24))
        blob(f"{n}_hair", B, m, hp, voxel=.017, smooth=16)
        def slat(nm, sx, y, z1, w_=.215): block(f"{n}_sl{nm}", (.13, w_, c + .06 - z1), (sx * (a + .025), y, (c + .06 + z1) / 2), m, hp, .035, 4)
        for sx in (-1, 1):
            for i, (y, z) in enumerate(((-.36, .03), (-.17, .015), (.03, .02), (.23, -.33), (.42, -.34), (.58, -.35))): slat(f"{sx}{i}", sx, y, z, .215 if i < 5 else .16)
        for i in range(6): block(f"{n}_bk{i}", (.225, .13, c + .42), (-.50 + .2 * i, b + .03, (c - .36) / 2 + .03), m, hp, .035, 4)

    def _hair_GRANDPA(self):
        n, hp, m = self.name, self.hp, self.hairm; a, b, c = self.hw / 2, self.hd / 2, self.hh / 2
        blob(f"{n}_hair", [(0, .06, c - .04, a * 1.06, b * 1.02, .26), (-.12, .0, c + .06, a * .75, b * .85, .24), (-.20, -b + .10, c + .10, .40, .20, .20), (0, b - .12, .12, a * 1.04, .2, .58)] +
             [(s * (a - .08), .24, .22, .15, .40, .36) for s in (-1, 1)], m, hp, voxel=.02, smooth=10)
        Q = Locks((0, .05, 0)); P = .24     # part, viewer's right of centre
        # the big wave: every lock leaves the part, lifts, sweeps over to his right and back
        for (y, up, w_, dy) in ((-.50, .02, .17, .40), (-.34, .10, .19, .46), (-.12, .12, .20, .44), (.12, .08, .20, .36), (.34, .0, .19, .22)):
            Q.add([(P, y - .02, c + .06), (P - .12, y - .09, c + .22 + up), (-.18, y - .10 + dy * .1, c + .29 + up), (-.46, y + dy * .35, c + .16 + up * .7), (-a - .06, y + dy * .75, c - .16), (-a - .07, y + dy * 1.1, c - .42)], w_, .115, tip=.35, strands=4, groove=.34, root=.6)
        Q.add([(P + .02, -b - .01, c - .05), (.02, -b - .10, c + .10), (-.26, -b - .11, c + .10), (-.50, -b - .02, c - .02), (-a - .05, -.36, c - .16), (-a - .075, -.02, c - .24), (-a - .06, .30, c - .32)], .135, .11, tip=.15, strands=3, groove=.34, root=.7)
        for (y, w_, dy) in ((-.50, .13, .30), (-.30, .15, .34), (-.06, .17, .32), (.20, .18, .26)):
            Q.add([(P - .02, y, c + .08), (P + .12, y - .05, c + .23), (P + .28, y + .02, c + .16), (a + .05, y + dy * .6, c - .14), (a + .07, y + dy, c - .40)], w_, .10, tip=.4, strands=3, groove=.34, root=.6)
        for s in (-1, 1):
            for k in range(5):   # sides combed diagonally back and down, one overlapping sheet
                y = -.34 + .17 * k; Q.add([(s * (a + .0), y - .06, c - .08), (s * (a + .075), y + .05, c - .26), (s * (a + .08), y + .19, c - .40 - .03 * k), (s * (a + .055), min(b, y + .30), c - .52 - .07 * k), (s * (a + .02), min(b + .02, y + .36), c - .58 - .10 * k)], .15, .075, tip=.45, strands=2, root=.8)
            Q.add([(s * (a + .01), -.26, c - .16), (s * (a + .045), -.25, .10), (s * (a + .04), -.21, -.06), (s * (a + .03), -.16, -.17)], .105, .06, tip=.72, strands=2, root=.8)
            Q.add([(s * (a + .02), .34, .22), (s * (a + .05), .40, -.02), (s * (a + .03), .44, -.24), (s * (a + .0), .44, -.42)], .15, .07, tip=.6, strands=3, root=.8)
        for i in range(6):
            x = -.48 + .192 * i; Q.add([(x * .7, .30, c + .16), (x, b + .04, c - .06), (x * 1.04, b + .08, .1), (x, b + .04, -.2), (x * .96, b + .0, -.42)], .13, .08, tip=.6, strands=2)
        Q.build(f"{n}_locks", m, hp, fuse=.0115, smooth=2)
        # moustache: two swept wings, each three locks
        ms = pmat("GRANDPA_mous", "#E4E6E8", .45, .1, ao=("#9A9CA4", .05)); mq = Locks((0, .5, 0)); x0, z0 = self.fx(69, 83); 
        for s in (-1, 1):
            mq.add([(s * .0, .0, .035), (s * .10, -.035, .055), (s * .21, -.03, .02), (s * .31, .0, -.035), (s * .355, .01, -.012)], .062, .062, tip=.2, strands=2, up=(0, -1, 0))
            mq.add([(s * .0, .0, -.0), (s * .10, -.05, .008), (s * .20, -.04, -.032), (s * .28, -.005, -.062)], .055, .06, tip=.2, strands=2, up=(0, -1, 0))
            mq.add([(s * .015, .0, -.035), (s * .09, -.045, -.035), (s * .17, -.03, -.07)], .042, .05, tip=.2, strands=1, up=(0, -1, 0))
        mq.build(f"{n}_moustache", ms, self.face, (x0, -.015, z0))

    def _hair_GRANDMA(self):
        n, hp, m = self.name, self.hp, self.hairm; a, b, c = self.hw / 2, self.hd / 2, self.hh / 2; rng = random.Random(5)
        blob(f"{n}_hair", [(0, .08, c - .02, a * 1.18, b * 1.08, .40), (0, .12, c - .10, a * 1.26, b * 1.10, .34), (-.26, -b + .08, c + .03, .34, .17, .20), (.32, -b + .08, c + .02, .26, .17, .19), (0, .30, .05, a * 1.18, b * .85, .62)] + [(s * (a + .02), .20, .02, .20, .44, .46) for s in (-1, 1)], m, hp, voxel=.02, smooth=8)
        Q = Locks((0, .10, 0)); P = .13
        for s in (-1, 1):
            k = 1 if s > 0 else 1.0
            Q.add([(P, -b + .02, c + .02), (P + s * .16, -b - .10, c + .10), (s * .42 + P * .4, -b - .09, c - .02), (s * (a + .02), -b + .02, c - .22), (s * (a + .10), -b + .14, c - .42), (s * (a + .06), -b + .20, c - .58)], .145, .12, tip=.4, strands=3)
            for i, (y, up) in enumerate(((-.46, .02), (-.26, .09), (-.02, .12), (.22, .08), (.44, .0))):
                Q.add([(P, y, c + .14 + up * .5), (P + s * .14, y - .11, c + .29 + up), (P + s * .30, y + .04, c + .25 + up), (s * .52 + P * .2, y - .08, c + .20 + up * .6), (s * (a + .08), y + .07, c + .06), (s * (a + .20), y - .05, c - .12), (s * (a + .20), y + .05, c - .30)], .150, .125, tip=.35, strands=4, groove=.34)
        # shells: rows of hooked curls, each overlapping the one below
        def curl(p, nrm, r, flip):
            p = Vector(p); o = Vector(nrm).normalized(); e1 = Vector((0, 0, 1)); e1 = (e1 - o * e1.dot(o)).normalized(); e2 = o.cross(e1) * flip
            pts = [p + e1 * (r * 1.15) - e2 * (r * .55) - o * .02, p + e1 * (r * .75) + e2 * (r * .10) + o * .07, p + e1 * (r * .10) + e2 * (r * .50) + o * .115, p - e1 * (r * .60) + e2 * (r * .25) + o * .11, p - e1 * (r * .72) - e2 * (r * .45) + o * .07]
            Q.add(pts, r * .92, .105, groove=.20, strands=2, tip=.30, root=.6, seg=20, ring=26, peak=.5)
        for row, z in enumerate((-.36, -.18, .0, .18, .36)):
            rx, ry = a + (.13, .19, .22, .21, .17)[row], b + (.10, .16, .19, .18, .14)[row]
            N = 12; off = .5 * (row % 2)
            for i in range(N):
                th = math.radians(-22 + (224) * (i + off) / N)   # from right temple around the back to the left temple
                x, y = rx * math.cos(th) , ry * math.sin(th)
                x = math.copysign(rx * abs(math.cos(th)) ** .75, math.cos(th)); y = math.copysign(ry * abs(math.sin(th)) ** .75, math.sin(th)) + .02
                if row == 0 and y < .1: continue
                curl((x, y, z + rng.uniform(-.02, .02)), (x, y, .1), rng.uniform(.15, .185), 1 if x > 0 else -1)
        for (z, rx, ry, N, y0, up) in ((c + .08, a + .12, b + .10, 11, -.30, .7), (c + .25, a * .72, b * .74, 7, -.18, 1.6)):
            for i in range(N):
                th = math.radians(-28 + 236 * (i + .3) / N); x, y = rx * math.cos(th), ry * math.sin(th) + .06
                if y > y0: curl((x, y, z + rng.uniform(-.02, .02)), (x, y, up), rng.uniform(.16, .195), 1 if x > 0 else -1)
        Q.build(f"{n}_locks", m, hp, fuse=.0125, smooth=6)
        gl = pmat("GRANDMA_glass", "#7E7A76", .35, .3, metallic=.3); xs = []
        for px in (39, 82):
            x, z = self.fx(px, 58); xs.append((x, z)); ring(f"{n}_rim{px}", .168, .0165, gl, self.face, (x, -.075, z), sz=.98)
        (xl, z), (xr, _) = xs
        stroke(f"{n}_bridge", [(xl + .165, -.08, z + .03), ((xl + xr) / 2, -.095, z + .055), (xr - .165, -.08, z + .03)], .015, gl, self.face)
        for s, x in ((-1, xl), (1, xr)): stroke(f"{n}_temple{s}", [(x + s * .165, -.075, z + .03), (s * (a + .02), -.04, z + .03), (s * (a + .03), .1, z + .03), (s * (a + .03), .8, z + .02)], .014, gl, self.face)

    def _hair_MOM(self):
        n, hp, m = self.name, self.hp, self.hairm; a, b, c = self.hw / 2, self.hd / 2, self.hh / 2
        blob(f"{n}_hair", [(0, .06, c - .03, a * 1.09, b * 1.05, .28), (-.02, .05, c + .06, a * .86, b * .86, .24), (-.22, -b + .08, c + .02, .40, .17, .20), (-a + .06, -b + .20, c - .16, .13, .20, .22), (-.40, -b + .05, c - .06, .20, .12, .14), (0, b - .12, .10, a * 1.06, .22, .60)] + [(s * (a - .05), .22, .14, .14, .42, .46) for s in (-1, 1)], m, hp, voxel=.02, smooth=10)
        Q = Locks((0, .05, 0)); P = .20
        # side-swept fringe, layered: leaves the part, crosses the forehead, falls to a point by the ear
        Q.add([(P + .02, -b + .03, c + .03), (.06, -b - .085, c + .05), (-.22, -b - .10, c - .06), (-.46, -b - .04, c - .24), (-a - .045, -b + .20, c - .40), (-a - .06, -b + .40, c - .52)], .165, .10, tip=.14, strands=3, sharp=True)
        Q.add([(P + .02, -b + .03, c + .02), (.10, -b - .07, c - .02), (-.05, -b - .075, c - .13), (-.17, -b - .055, c - .25)], .085, .07, tip=.1, strands=2, sharp=True)
        for (y, up) in ((-.44, .06), (-.24, .11), (.0, .12), (.24, .07), (.44, .0)):
            Q.add([(P, y, c + .10), (P - .16, y - .06, c + .20 + up), (-.24, y - .02, c + .20 + up), (-.52, y + .06, c + .04), (-a - .09, y + .20, c - .20), (-a - .08, y * .6 + .42, c - .40), (-a * .7, b + .06, c - .62)], .175, .10, tip=.4, strands=3, groove=.32)
            Q.add([(P, y, c + .10), (P + .14, y - .05, c + .19 + up * .7), (P + .32, y, c + .08 + up * .5), (a + .07, y + .16, c - .18), (a + .08, y * .6 + .40, c - .40), (a * .75, b + .06, c - .62)], .165, .10, tip=.4, strands=3, groove=.32)
        Q.add([(P, -b + .03, c + .02), (P + .16, -b - .07, c + .02), (P + .32, -b - .05, c - .14), (a + .03, -b + .12, c - .36), (a + .05, -b + .30, c - .54)], .125, .085, tip=.12, strands=2, sharp=True)
        for s in (-1, 1):
            Q.add([(s * (a + .03), -.10, .30), (s * (a + .065), -.08, .10), (s * (a + .055), -.12, -.06), (s * (a + .03), -.20, -.20)], .15, .065, tip=.1, strands=2, sharp=True)
            Q.add([(s * (a + .04), .10, .28), (s * (a + .08), .20, .06), (s * (a + .06), .34, -.12), (s * (a - .04), .52, -.24), (.10, b + .14, -.26)], .18, .08, tip=.5, strands=3)
        for i in range(6): x = -.48 + .192 * i; Q.add([(x * .7, .30, c + .12), (x * 1.02, b + .05, c - .08), (x * .95, b + .10, .06), (x * .6 + .06, b + .11, -.18), (.12, b + .12, -.30)], .15, .085, tip=.6, strands=3)
        Q.build(f"{n}_locks", m, hp, fuse=.0115, smooth=2)
        # low bun: coiled lobes
        T = Locks((-.22, b + .36, -.24)); bx, by, bz = -.22, b + .36, -.24
        blob(f"{n}_bunc", [(bx, by, bz, .34, .32, .34), (bx, by - .25, bz + .06, .2, .2, .2)], m, hp, voxel=.02, smooth=4)
        for k in range(7):
            q = k / 7 * 2 * math.pi; e = Vector((math.cos(q), 0, math.sin(q))); s2 = Vector((-math.sin(q), 0, math.cos(q)))
            C = Vector((bx, by, bz)); T.add([C + e * .22 + Vector((0, -.16, 0)), C + e * .32 + s2 * .07, C + e * .26 + s2 * .16 + Vector((0, .18, 0)), C + e * .07 + s2 * .11 + Vector((0, .29, 0))], .135, .085, tip=.5, strands=2)
        T.build(f"{n}_bun", m, hp)

    def _hair_GIRL(self):
        n, hp, m = self.name, self.hp, self.hairm; a, b, c = self.hw / 2, self.hd / 2, self.hh / 2
        blob(f"{n}_hair", [(0, .05, c - .06, a * 1.08, b * 1.05, .27), (0, .06, c + .02, a * .85, b * .85, .22), (-a + .06, -b + .16, c - .12, .13, .18, .22), (a - .06, -b + .16, c - .12, .13, .18, .22), (-.42, -b + .05, c - .03, .18, .12, .14), (.42, -b + .05, c - .03, .18, .12, .14), (0, b - .12, .08, a * 1.05, .22, .58)] + [(s * (a - .05), .20, .10, .14, .44, .44) for s in (-1, 1)], m, hp, voxel=.02, smooth=10)
        Q = Locks((0, .05, 0)); P = .02
        fr = [(P - .02, -.10, -.36, .13), (P - .04, -.30, -.36, .15), (P - .02, -.50, -.40, .13), (P + .03, .12, -.30, .12), (P + .05, .32, -.32, .15), (P + .03, .52, -.38, .13)]
        for (x0, x1, dz, w_) in fr: Q.add([(x0, -b + .06, c + .06), (x0 * .5 + x1 * .4, -b - .06, c + .06), (x1 * .9, -b - .085, c - .12), (x1, -b - .045, c + dz)], w_, .085, tip=.08, strands=2, sharp=True, peak=.5)
        for s in (-1, 1):
            for y in (-.40, -.2, .02, .24, .44): Q.add([(P, y, c + .10), (P + s * .18, y - .03, c + .20), (s * .42, y * .85, c + .12), (s * (a + .05), y * .8 + .04, c - .14), (s * (a + .07), y * .85 + .06, c - .44), (s * (a + .02), y * .85 + .1, c - .74)], .165, .09, tip=.3, strands=3, groove=.32)
            Q.add([(s * (a - .02), -b + .10, c - .12), (s * (a + .045), -b + .12, .12), (s * (a + .045), -b + .13, -.12), (s * (a + .02), -b + .15, -.36)], .11, .06, tip=.12, strands=2, sharp=True)
        for i in range(6): x = -.48 + .192 * i; Q.add([(x * .7, .30, c + .10), (x * 1.02, b + .05, c - .10), (x, b + .09, .06), (x * .98, b + .06, -.24), (x * .9, b + .02, -.46)], .14, .08, tip=.5, strands=2)
        Q.build(f"{n}_locks", m, hp, fuse=.012, smooth=3)
        ty = pmat("GIRL_tie", "#D9A935", .5, .1)
        for s in (-1, 1):
            R = Vector((s * .50, .08, c + .10)); d = Vector((s * .80, 0, .60)).normalized()
            o = E.torus_tie = ring(f"{n}_tie{s}", .105, .05, ty, hp, R + d * .06, "Z"); o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            T = Locks(tuple(R + Vector((s * .2, 0, -.55))))
            e2 = Vector((0, 1, 0)); up = d.cross(e2) * s
            for k, (ang, L_, dr) in enumerate(((0, .66, .30), (70, .60, .34), (140, .54, .42), (180, .50, .50), (220, .54, .42), (290, .60, .34), (0, .50, .55))):
                q = math.radians(ang); off = (Vector((-d.z * s, 0, abs(d.x))) * math.cos(q) + e2 * math.sin(q)) if k < 6 else Vector((0, 0, 0))
                p0 = R + d * .02 + off * .04; p1 = R + d * .20 + off * .13; p2 = R + d * .20 + Vector((s * L_ * .45, 0, .02)) + off * .20; p3 = R + Vector((s * (L_ * .75 + .12), 0, .12 - dr * .55)) + off * .17; p4 = R + Vector((s * (L_ * .82 + .10), 0, .08 - dr)) + off * .13
                T.add([p0, p1, p2, p3, p4], .125, .095, tip=.06, strands=2, sharp=True, root=.45, peak=.45, seg=20)
            T.build(f"{n}_pig{s}", m, hp)
