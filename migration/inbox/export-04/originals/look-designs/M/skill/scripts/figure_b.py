"""figure_b.py - DESIGN B minifigures: new lofted bodies/heads textured from the user's sheets (assets/texb), sculpted hair.
Rig interface = figure_ref.Figure: root, hips, hips_z, legs, torso, arms, elbows, props[handL/R], head, head_z, face,
faces{(expr, talking):[objs]}, mouths, brows, extra_toggle, robot, scale.   Extra: reach() 2-bone IK, orient_hand(),
set_hand(side, 'claw'|'mitt'), show_face(expr, talk).  Local front is -Y, arms hang along -Z, elbow bend = negative X rotation."""
import math, os, random
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector
import brick_engine as E
import sculpt as SC
from brick_engine import empty, hexc, _link
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TX = os.path.join(ROOT, "assets", "texb")
K = 0.0092; rad = math.radians
EXPRS = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry", "half", "blink", "lips", "grin_closed"]
SKIN = "#F8CFA9"

# ------------------------------------------------------------------ materials
def _img(f): return bpy.data.images.load(os.path.join(TX, f), check_existing=True)
def pbr(name, col, rough=.45, coat=.15, sss=0.0, spec=.4, bump=0.0, bscale=30, metal=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(hexc(col) if isinstance(col, str) else col), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .3; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Metallic"].default_value = metal
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.12, .045, .025); b.inputs["Subsurface Scale"].default_value = 1.0
    if bump:
        t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bscale; t.inputs["Detail"].default_value = 3; c = nt.nodes.new("ShaderNodeTexCoord")
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .05
        nt.links.new(c.outputs["Object"], t.inputs["Vector"]); nt.links.new(t.outputs["Fac"], u.inputs["Height"]); nt.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m
def tex(name, f, uv=False, size=(1, 1), rough=.7, coat=0.0, bump=.15, gain=1.0, alpha=False, rot=0.0, spec=.3, emit=0.0):
    """image material: UV mapped, or box-projected in object space with `size` = world units per tile."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links
    c = nt.nodes.new("ShaderNodeTexCoord"); i = nt.nodes.new("ShaderNodeTexImage"); i.image = _img(f); src = c.outputs["UV" if uv else "Object"]
    if uv and size != (1, 1):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size[0], 1 / size[1], 1); L.new(src, mp.inputs["Vector"]); src = mp.outputs["Vector"]
    if not uv:
        i.projection = "BOX"; i.projection_blend = .12; mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size[0], 1 / size[0], 1 / size[1])
        L.new(src, mp.inputs["Vector"]); src = mp.outputs["Vector"]
    L.new(src, i.inputs["Vector"]); col = i.outputs["Color"]
    if gain != 1.0:
        g = nt.nodes.new("ShaderNodeVectorMath"); g.operation = "MULTIPLY"; g.inputs[1].default_value = gain if isinstance(gain, tuple) else (gain,) * 3; L.new(col, g.inputs[0]); col = g.outputs[0]
    L.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = spec
    if bump:
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .03; L.new(i.outputs["Color"], u.inputs["Height"]); L.new(u.outputs["Normal"], b.inputs["Normal"])
    if alpha: L.new(i.outputs["Alpha"], b.inputs["Alpha"])
    if emit: L.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def hair_mat(name, col, crease, rough=.42, coat=.12, strands=5, bump=0, cool=False):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .35; b.inputs["Specular IOR Level"].default_value = .35
    if cool: b.inputs["Specular Tint"].default_value = (.66, .86, 1, 1); b.inputs["Coat Tint"].default_value = (.8, .93, 1, 1)
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .09; ao.samples = 6; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = .25; e[0].color = (*hexc(crease), 1); e[1].position = .75; e[1].color = (*hexc(col), 1); L.new(ao.outputs["AO"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    if bump:
        c = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (strands, .8, 1); w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 3.2; w.inputs["Detail"].default_value = 1
        u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .03
        L.new(c.outputs["UV"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], w.inputs["Vector"]); L.new(w.outputs["Fac"], u.inputs["Height"]); L.new(u.outputs["Normal"], b.inputs["Normal"])
    return m

# ------------------------------------------------------------------ geometry
def mesh(name, V, F, mats, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, uvs=None, fm=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
    if uvs:
        l = me.uv_layers.new(name="UV")
        for lp in me.loops: l.data[lp.index].uv = uvs[lp.vertex_index]
    for p in me.polygons:
        p.use_smooth = smooth
        if fm: p.material_index = fm(p)
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; _link(o, parent); return o
def _ring(w, d, r, n=6, m=4):
    r = max(1e-4, min(r, w / 2 - 1e-4, d / 2 - 1e-4)); P = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1): a = rad(a0 + 90 * k / n); P.append((cx * (w / 2 - r) + r * math.cos(a), cy * (d / 2 - r) + r * math.sin(a)))
    Q = []
    for i, p in enumerate(P):
        Q.append(p)
        if i % (n + 1) == n:
            q = P[(i + 1) % len(P)]
            for k in range(1, m): Q.append((p[0] + (q[0] - p[0]) * k / m, p[1] + (q[1] - p[1]) * k / m))
    return Q
def loft(name, prof, mats, parent=None, r=.1, top=.08, bot=.08, loc=(0, 0, 0), rot=(0, 0, 0), k=5, front=None, offs=None, box=False, nz=8):
    """rounded box lofted through prof=[(z, w, d)] low->high; front = index of the material used on front (-Y) faces, UV 0..1 there."""
    def at(z):
        for a, b in zip(prof, prof[1:]):
            if z <= b[0] or b is prof[-1]:
                t = 0 if b[0] == a[0] else max(0, min(1, (z - a[0]) / (b[0] - a[0]))); s = t
                return a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s
    z0, z1 = prof[0][0], prof[-1][0]; lv = []
    for i in range(k + 1): a = i / k * math.pi / 2; lv.append((z0 + bot * (1 - math.sin(a)), bot * (1 - math.cos(a))))
    lv = [(z0 + bot * (1 - math.cos(i / k * math.pi / 2)), bot * (1 - math.sin(i / k * math.pi / 2))) for i in range(k + 1)]
    mid = [p[0] for p in prof[1:-1]] + [z0 + (z1 - z0) * i / nz for i in range(1, nz)]
    lv += [(z, 0) for z in sorted(mid) if z0 + bot + .01 < z < z1 - top - .01]
    lv += [(z1 - top * (1 - math.sin(i / k * math.pi / 2 + 0)) if 0 else z1 - top + top * math.sin(i / k * math.pi / 2), top * (1 - math.cos(i / k * math.pi / 2))) for i in range(k + 1)]
    V, U, F = [], [], []; M = None
    for z, ins in lv:
        w, d = at(z); R = _ring(w - 2 * ins, d - 2 * ins, max(.012, r - ins * .6)); M = len(R); ox = offs(z) if offs else (0, 0)
        for x, y in R: V.append((x + ox[0], y + ox[1], z)); U.append((x / w + .5, (z - z0) / (z1 - z0)))
    for i in range(len(lv) - 1):
        for j in range(M): a, b = i * M + j, i * M + (j + 1) % M; F.append((a, b, b + M, a + M))
    F.append(tuple(range(M))[::-1]); F.append(tuple((len(lv) - 1) * M + j for j in range(M)))
    o = mesh(name, V, F, mats, parent, loc, rot, uvs=U, fm=(lambda p: 0 if p.normal.y < -.6 else 1) if front is not None else None)
    if box: boxuv(o, skip=0 if front is not None else None)
    return o
def boxuv(o, skip=None):
    """per-face box UVs in rest-pose units: tiles stick to the surface when the arm bends."""
    me = o.data; l = me.uv_layers[0].data
    for p in me.polygons:
        if skip is not None and p.material_index == skip: continue
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]) * (1 if i < 2 else .8))
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; l[li].uv = (v.y, v.z) if a == 0 else (v.x, v.z) if a == 1 else (v.x, v.y)
def skin_arm(o, elb, L1, soft=.16):
    """one continuous arm mesh: blends from the shoulder pivot to the elbow empty through a hook, so it bends softly."""
    g = o.vertex_groups.new(name="fore")
    ym = max(abs(v.co.y) for v in o.data.vertices)
    for v in o.data.vertices:
        sf = soft + .30 * (.5 - .5 * v.co.y / ym)      # wide blend inside the bend (no folds), tight outside (blocky elbow)
        t = max(0, min(1, (-L1 + sf - v.co.z) / (2 * sf))); g.add([v.index], t * t * (3 - 2 * t), "REPLACE")
    bpy.context.view_layer.update(); h = o.modifiers.new("elbow", "HOOK"); h.object = elb; h.vertex_group = "fore"; h.falloff_type = "NONE"; h.strength = 1; h.matrix_inverse = elb.matrix_world.inverted() @ o.matrix_world
def lathe(name, prof, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=48, scale=(1, 1, 1)):
    V, F, U = [], [], []
    for i, (r, z) in enumerate(prof):
        for j in range(n): a = 2 * math.pi * j / n; V.append((r * math.cos(a) * scale[0], r * math.sin(a) * scale[1], z * scale[2])); U.append((j / n, i / (len(prof) - 1)))
    for i in range(len(prof) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F.append((a, b, b + n, a + n))
    return mesh(name, V, F, mat, parent, loc, rot, uvs=U)
def _cr(P, t):
    n = len(P) - 1; f = min(max(t, 0) * n, n - 1e-6); i = int(f); u = f - i; a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
    return .5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
def tube(name, pts, r, mat, parent=None, seg=24, n=14, taper=None, loc=(0, 0, 0)):
    P = [Vector(p) for p in pts]; V, F = [], []; up = Vector((0, 1, 0))
    for i in range(seg + 1):
        t = i / seg; c = _cr(P, t); tan = (_cr(P, min(1, t + .02)) - _cr(P, max(0, t - .02))).normalized()
        if abs(tan.dot(up)) > .95: up = Vector((1, 0, 0))
        s = tan.cross(up).normalized(); q = s.cross(tan); rr = r * (taper(t) if taper else 1)
        for j in range(n): a = 2 * math.pi * j / n; V.append(c + s * rr * math.cos(a) + q * rr * math.sin(a))
    for i in range(seg):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; F.append((a, b, b + n, a + n))
    F.append(tuple(range(n))[::-1]); F.append(tuple(seg * n + j for j in range(n))); o = mesh(name, V, F, mat, parent, loc)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def blob(name, parent, mat, parts, res=.016, smooth=3):
    """voxel union of ('e', centre, radii) ellipsoids and ('b', centre, half sizes, round) boxes."""
    bm = bmesh.new()
    for p in parts:
        k, c, s = p[:3]; q = 1.0 if k == "e" else (p[3] if len(p) > 3 else .35)
        rt = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1)
        for v in rt["verts"]:
            u = v.co
            if q < 1: u = Vector([math.copysign(abs(x) ** q, x) for x in u])
            v.co = Vector((c[0] + u[0] * s[0], c[1] + u[1] * s[1], c[2] + u[2] * s[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat); _link(o, parent)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = res; m.use_smooth_shade = True
    if smooth: m = o.modifiers.new("s", "SMOOTH"); m.iterations = smooth; m.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); n = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = n   # bake: cheap in animation
    for p in n.polygons: p.use_smooth = True
    return o
class Locks:
    """many swept, grooved plastic locks in one mesh (adapted from final_B/retry hair_locks.lock)."""
    def __init__(s, cen=(0, .05, .55)): s.V, s.F, s.U, s.cen = [], [], [], Vector(cen); s.n = 0
    def add(s, pts, w, h, groove=.22, strands=3, tip=.3, seg=26, ring=30, root=.14):
        P = [Vector(p) for p in pts]; base = len(s.V); s.n += 1
        for i in range(seg + 1):
            t = i / seg; c = _cr(P, t); tan = (_cr(P, min(1, t + .02)) - _cr(P, max(0, t - .02))).normalized(); out = c - s.cen; out = (out - tan * out.dot(tan)).normalized(); side = tan.cross(out)
            rt = min(1., math.sqrt(t / root)) if t < root else 1.; en = 1. if t < .5 else 1 - (1 - tip) * ((t - .5) / .5) ** 1.7; cap = math.sqrt(max(0., 1 - ((t - .93) / .07) ** 2)) if t > .93 else 1.; k = max(.02, rt * en * cap)
            for j in range(ring):
                a = 2 * math.pi * j / ring; u, v = math.cos(a), math.sin(a); g = 1 - groove * (.5 - .5 * math.cos(2 * math.pi * strands * (u * .5 + .5))) if v > 0 else 1.
                s.V.append(c + side * (w * k * u) + out * (h * k ** .7 * v * g)); s.U.append((u * .5 + s.n * 1.37, t))
        for i in range(seg):
            for j in range(ring): a, b = base + i * ring + j, base + i * ring + (j + 1) % ring; s.F.append((a, b, b + ring, a + ring))
        s.F.append(tuple(base + j for j in range(ring))[::-1]); s.F.append(tuple(base + seg * ring + j for j in range(ring)))
    def curl(s, c, r, spin=0., flip=1, h=.095, turn=135):
        c = Vector(c); out = (c - s.cen).normalized(); e1 = Vector((0, 0, 1)); e1 = (e1 - out * e1.dot(out)).normalized(); e2 = out.cross(e1) * flip; P = []
        for i in range(6): a = spin - .5 + i / 5 * rad(turn); q = r * (1.15 - .35 * i / 5); P.append(c + e1 * (q * math.cos(a) - r * .15) + e2 * (q * math.sin(a) - r * .5) + out * (-.03 + .09 * i / 5))
        s.add(P, r * .92, h * 1.15, .16, 3, .16, 22, 24, root=.3)
    def build(s, name, mat, parent):
        o = mesh(name, s.V, s.F, mat, parent, uvs=s.U); return o

# ------------------------------------------------------------------ specs (sheet px measured on assets/sheet_A/B)
def P(*a): return tuple(a)
SPEC = {
    "TEEN": dict(hips=1.62, torso=[(0, 167), (178, 165)], tz=178, Dt=.86, head=(123, 118, 102), aw=(.65, .66), ad=.70, L=(.74, .70), cr=.07,
                 leg="#2F5F92", shoe="#E8E6E2", sleeve="blue", hand="mitt"),
    "GRANDPA": dict(hips=1.62, torso=[(0, 168), (178, 166)], tz=178, Dt=.88, head=(124, 118, 102), aw=(.66, .68), ad=.72, L=(.74, .70), cr=.09,
                    leg="#5A3524", shoe="#1C1412", sleeve="tweed", hand="mitt"),
    "GRANDMA": dict(hips=1.39, torso=[(0, 160), (25, 155), (55, 148), (70, 146), (95, 143), (142, 131)], tz=142, Dt=.84, head=(123, 118, 102), aw=(.54, .55), ad=.60, L=(.64, .60), cr=.2,
                    leg="#1D1A19", shoe="#2A1F1B", sleeve="knit_green", hand="claw"),
    "MOM": dict(hips=1.84, torso=[(0, 155), (36, 140), (66, 144), (96, 152), (153, 151)], tz=153, Dt=.80, head=(121, 118, 102), aw=(.58, .62), ad=.64, L=(.72, .62), cr=.08,
                leg="#1C1D29", shoe="#161616", sleeve="white", hand="claw"),
    "GIRL": dict(hips=1.01, torso=[(0, 138), (86, 122), (109, 116)], tz=109, Dt=.80, head=(130, 116, 104), aw=(.50, .44), ad=.52, L=(.48, .44), cr=.17,
                 leg="#27406E", shoe="#EDEBE6", sleeve="knit_yellow", hand="claw"),
}
def sleeve_mats(n, kind):
    if kind == "blue": m = pbr("b_blue", "#2468C8", .5, .1, bump=.10, bscale=5); return m, m
    if kind == "white": m = pbr("b_white", "#ECE7DE", .7, 0, bump=.10, bscale=5); return m, m
    if kind == "tweed": m = tex("b_tweed", "tweed.png", uv=True, size=(.80, .39), rough=.9, bump=.3, gain=.74); return m, m
    c = kind.split("_")[1]; return tex(f"b_{kind}", kind + ".png", uv=True, size=(.36, .37), rough=.72, bump=.45), tex(f"b_rib_{c}", f"rib_{c}.png", uv=True, size=(.62, 9), rough=.75, bump=.4)

class Figure:
    def __init__(self, name, spec=None):
        self.name = n = name; S = self.S = SPEC[name]; self.scale = 1.0; self.robot = False
        self.mouths, self.brows, self.props, self.extra_toggle, self.faces, self.legs, self.arms, self.elbows, self.hands = {}, {}, {}, {}, {}, {}, {}, {}, {}
        self.skin = pbr("b_skin", SKIN, .48, .10, sss=.12, spec=.35); self.root = empty(f"{n}_root"); self.hips_z = S["hips"]
        self.hips = empty(f"{n}_hips", (0, 0, S["hips"]), self.root); sl, rib = sleeve_mats(n, S["sleeve"]); self.sl = sl
        lm = pbr(f"b_leg_{n}", S["leg"], .55, .05); sm = pbr(f"b_shoe_{n}", S["shoe"], .4, .2); prof = [(z * K, w * K, S["Dt"]) for z, w in S["torso"]]; th = self.th = S["tz"] * K; w0 = prof[0][1]
        # legs
        loft(f"{n}_pelvis", [(-.24, w0 * .97, S["Dt"] * .95), (.0, w0 * .97, S["Dt"] * .95)], lm, self.hips, .06, .02, .04)
        for s, sx in (("L", -1), ("R", 1)):
            pv = empty(f"{n}_leg{s}", (sx * w0 * .245, 0, -.12), self.hips); ll = S["hips"] - .12
            if n == "GIRL": loft(f"{n}_legm{s}", [(-.55, w0 * .47, .74), (.0, w0 * .47, .74)], lm, pv, .08, .1, .04); loft(f"{n}_shin{s}", [(-ll + .2, w0 * .44, .68), (-.5, w0 * .44, .68)], self.skin, pv, .08, .02, .02)
            elif n == "MOM": loft(f"{n}_legm{s}", [(-ll + .42, w0 * .47, .74), (.0, w0 * .47, .74)], lm, pv, .08, .1, .04); loft(f"{n}_shin{s}", [(-ll + .2, w0 * .45, .70), (-ll + .45, w0 * .45, .70)], self.skin, pv, .08, .02, .02)
            else: loft(f"{n}_legm{s}", [(-ll + .2, w0 * .48, .78), (.0, w0 * .47, .74)], lm, pv, .08, .1, .04)
            loft(f"{n}_shoe{s}", [(-ll, w0 * .5, 1.0), (-ll + .30, w0 * .47, .92)], sm, pv, .12, .14, .03, loc=(0, -.08, 0)); self.legs[s] = pv
        # torso: sheet front projected on the front faces, matching material on sides/back
        self.torso = empty(f"{n}_torso", (0, 0, 0), self.hips); fr = tex(f"b_torso_{n}", f"torso_{n}.png", uv=True, rough=.7, bump=.12, gain=.80 if n == "GRANDPA" else 1.0)
        loft(f"{n}_torso_m", prof, [fr, sl], self.torso, .07, .07, .03, front=0, box=True)
        if n == "TEEN":   # striped hem wraps the sides and back
            for z, h, c in ((.10, .05, "#B9812E"), (.15, .05, "#EFE9DD"), (.20, .05, "#B9812E")): loft(f"{n}_hem{z}", [(z - h / 2, w0 + .006, S["Dt"] - .01), (z + h / 2, w0 + .006, S["Dt"] - .01)], pbr("b_h" + c, c, .7, 0), self.torso, .07, .004, .004, loc=(0, .012, 0))
        if n == "MOM":    # apron skirt flap + waist ties
            ap = pbr("b_apron", "#B8323C", .7, 0, bump=.1, bscale=4); self.apron = empty(f"{n}_apron", (0, -S["Dt"] / 2 - .012, .04), self.torso)
            loft(f"{n}_flap", [(-.80, 1.28, .05), (0, 1.12, .05)], ap, self.apron, .02, .02, .02); loft(f"{n}_tie", [(.40, 1.315, S["Dt"] + .02), (.52, 1.315, S["Dt"] + .02)], ap, self.torso, .07, .02, .02, loc=(0, .025, 0))
        if n == "GRANDPA": self._bow()
        if n in ("GRANDMA", "GIRL"): loft(f"{n}_hemrib", [(0, w0 + .008, S["Dt"]), (.15, w0 * .992 + .008, S["Dt"])], rib, self.torso, .07, .01, .03, loc=(0, .016, 0), box=True)
        # arms
        L1, L2 = S["L"]; self.L1, self.L2 = L1, L2; wb, wt = S["aw"]; ad = S["ad"]; tw = prof[-1][1]
        for s, sx in (("L", -1), ("R", 1)):
            r = ad * .42; pv = empty(f"{n}_arm{s}", (sx * (tw / 2 + wt / 2 + .005), 0, th - r - (.05 if n in ("GRANDMA", "GIRL") else .01)), self.torso)
            sh = n == "MOM"; eb = empty(f"{n}_elbow{s}", (0, 0, -L1), pv)
            sk = loft(f"{n}_armm{s}", [(-L1 - L2, wb * .90, ad * .80), (-L1, wb * .97, ad * .95), (r - (.12 if sh else 0), wt - (.02 if sh else 0), ad)], self.skin if sh else sl, pv, S["cr"], .09 if S["cr"] < .15 else .2, .03, box=True, nz=36); skin_arm(sk, eb, L1)
            if sh: loft(f"{n}_sleeve{s}", [(-.36, (wb + wt) / 2 + .06, ad + .07), (r, wt + .03, ad + .02)], sl, pv, S["cr"], .07, .025)
            if n == "TEEN":
                for z, h, c in ((.03, .06, "#B9812E"), (.09, .065, "#F0EADF"), (.15, .055, "#B9812E")): loft(f"{n}_cf{s}{z}", [(-L2 + z - h / 2, wb * .90 + .025, ad * .81 + .025), (-L2 + z + h / 2, wb * .90 + .025, ad * .81 + .025)], pbr("b_h" + c, c, .7, 0), eb, S["cr"], .006, .006)
            if n == "GRANDPA": loft(f"{n}_cf{s}", [(-L2 - .05, wb * .90 + .02, ad * .80 + .02), (-L2 + .05, wb * .90 + .02, ad * .80 + .02)], pbr("b_white", "#ECE7DE", .7, 0), eb, S["cr"], .02, .02)
            if n in ("GRANDMA", "GIRL"): loft(f"{n}_cf{s}", [(-L2 - .02, wb * .90 + .03, ad * .81 + .03), (-L2 + .15, wb * .91 + .035, ad * .82 + .035)], rib, eb, S["cr"], .03, .03, box=True)
            h = empty(f"{n}_hand{s}", (0, 0, -L2), eb); self.arms[s] = pv; self.elbows[s] = eb; self.props["hand" + s] = h
            self.hands[s] = {"mitt": self._hand(s, h, wb, ad, "flat"), "grip": self._hand(s, h, wb, ad, "grip"), "claw": self._hand(s, h, wb, ad, "pinch")}; self.set_hand(s, S["hand"])
        # head (origin = torso top, chin at z = CH)
        self.CH = .035; hw, hh, hd = [q * K for q in S["head"]]; self.hw, self.hh, self.hd = hw, hh, hd; self.head = empty(f"{n}_head", (0, 0, th), self.torso); self.head_x = 0
        lathe(f"{n}_neck", [(hw * .3, -.03), (hw * .3, .16)], self.skin, self.head, n=32)
        self.er = .16; self.eb_ = .20; loft(f"{n}_headm", [(0, hw * .985, hd * .985), (hh * .35, hw, hd), (hh, hw * .985, hd * .985)], self.skin, self.head, self.er, .12, self.eb_, loc=(0, 0, self.CH), k=8)
        self.head_z = S["hips"] + th + self.CH + hh / 2; self.face = empty(f"{n}_face", (0, -hd / 2, self.CH + hh / 2), self.head); self.hp = empty(f"{n}_hairp", (0, 0, self.CH), self.head)
        self._decals(); getattr(self, "_hair_" + n)(self.hp); self.show_face("smile")

    # ---------------------------------------------------------------- hands
    def _hand(self, s, par, w, ad, kind):
        w, dp = round(w * (.80 if self.name != 'GIRL' else .66), 3), round(ad * .56, 3); V, F_ = SC.cached(f"hand_{self.name}_{kind}", SC.hand, kind, w, dp); V = V * np.array([-1, -1, 1]) * np.array([1, .88, {'GRANDPA': .98, 'TEEN': .95}.get(self.name, .78)]) - np.array([0, (ad * .8 - dp) / 2 * .8, 0])
        return mesh(f"{self.name}_{kind}{s}", V, F_.tolist(), self.skin, par)
    def set_hand(self, side, kind):
        for k, o in self.hands[side].items(): o.hide_render = o.hide_viewport = (k != kind)

    # ---------------------------------------------------------------- posing
    def upd(self): bpy.context.view_layer.update()
    def reach(self, side, target, pole=(0, 0, -1)):
        """put the wrist at world `target`; the elbow leans towards world direction `pole`."""
        self.upd(); inv = self.torso.matrix_world.inverted(); a = self.arms[side]; T = inv @ Vector(target) - a.location; po = inv.to_3x3() @ Vector(pole); L1, L2 = self.L1, self.L2
        d = max(.25, min(L1 + L2 - .004, T.length)); c = max(-1, min(1, (d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2))); th = math.acos(c); W = Vector((0, -L2 * math.sin(th), -L1 - L2 * math.cos(th)))
        def fr(u, v): u = u.normalized(); v = (v - u * v.dot(u)); v = v.normalized() if v.length > 1e-5 else u.orthogonal().normalized(); return Matrix((u, v, u.cross(v))).transposed()
        Rm = fr(T, po) @ fr(W, Vector((0, 0, -1)) if th > .01 else Vector((0, 1, 0))).transposed(); a.rotation_euler = Rm.to_euler(); self.elbows[side].rotation_euler = (-th, 0, 0); self.upd()
        return (Vector(target) - self.props["hand" + side].matrix_world.translation).length
    def orient_hand(self, side, fwd, up):
        """fingers point along world `fwd`, back of the hand faces world `up`."""
        self.upd(); h = self.props["hand" + side]; f = Vector(fwd).normalized(); u = Vector(up); u = (u - f * u.dot(f)).normalized(); Z = -f; Y = -u; X = Y.cross(Z); W = Matrix((X, Y, Z)).transposed()
        h.rotation_euler = (h.parent.matrix_world.to_3x3().normalized().inverted() @ W).to_euler(); self.upd()
    def place(self, side, kind, wrist, fwd, up=(0, 0, 1), follow=.3):
        """hand at `wrist` pointing along fwd; the elbow goes where the forearm lines up with the hand, so cuff and hand agree."""
        self.set_hand(side, kind); self.upd(); f = Vector(fwd).normalized(); W = Vector(wrist); S = self.arms[side].matrix_world.translation
        err = self.reach(side, W, (W - f * self.L2) - S + Vector((0, 0, -.9))); fa = (self.props["hand" + side].matrix_world.translation - self.elbows[side].matrix_world.translation).normalized()
        self.orient_hand(side, f.lerp(fa, follow), up); return err
    def show_face(self, expr, talk=False):
        if (expr, talk) not in self.faces: expr = "smile"
        for k, os_ in self.faces.items():
            for o in os_: o.hide_render = o.hide_viewport = (k != (expr, talk))

    # ---------------------------------------------------------------- face
    def front_y(self, x, z):
        hw, hh, hd = self.hw / 2, self.hh, self.hd / 2; r = self.er; y = -hd * (.985 + .015 * min(1, z / (hh * .35)))
        dx = max(0, abs(x) - (hw - r)); y += r - math.sqrt(max(0, r * r - min(dx, r) ** 2)) if dx else 0
        b = self.eb_; dz = max(0, b - z); y += b - math.sqrt(max(0, b * b - min(dz, b) ** 2)) if dz else 0
        t = .12; dz = max(0, z - (hh - t)); y += t - math.sqrt(max(0, t * t - min(dz, t) ** 2)) if dz else 0
        return y - .005
    def _decals(self):
        n = self.name; fw, fh = 132 * K, 118 * K; hw = self.hw / 2 - .02; N = 30; V, U, F = [], [], []
        for j in range(N + 1):
            for i in range(N + 1):
                x = -hw + 2 * hw * i / N; z = .03 + (self.hh - .08) * j / N; V.append((x, self.front_y(x, z), z)); U.append((x / fw + .5, z / fh))
        for j in range(N):
            for i in range(N): a = j * (N + 1) + i; F.append((a, a + 1, a + N + 2, a + N + 1))
        base = mesh(f"{n}_fd", V, F, self.skin, self.head, (0, 0, self.CH), uvs=U); me0 = base.data
        for e in EXPRS:
            for t in (False, True):
                m = tex(f"b_face_{n}_{e}{t:d}", f"face_{n}_{e}{'_talk' if t else ''}.png", uv=True, rough=.4, coat=.2, bump=0, alpha=True); me = me0.copy(); me.materials.clear(); me.materials.append(m)
                o = bpy.data.objects.new(f"{n}_f_{e}{t:d}", me); o.location = (0, 0, self.CH); o.visible_shadow = False; _link(o, self.head); self.faces[(e, t)] = [o]
        bpy.data.objects.remove(base)
    def _bow(self):
        m = pbr("b_bow", "#7E181D", .6, .05, bump=.1, bscale=12); y = -self.S["Dt"] / 2 - .05; z = self.th - .155; p = empty("gp_bow", (0, y, z), self.torso)
        blob("gp_bow_m", p, m, [("b", (0, -.02, 0), (.075, .07, .07), .4)] + [("b", (s * x, 0, 0), (.055, .05, h), .5) for s in (-1, 1) for x, h in ((.10, .07), (.16, .095), (.22, .115), (.255, .12))], .01, 2)

    # ---------------------------------------------------------------- hair (chin = z 0, units; measured on the sheets)
    def _shell(self, name, m, hp, key=None, *args):
        V, F_ = SC.cached(key or "hair_" + self.name, getattr(SC, (key or "hair_" + self.name).split("@")[0]), *args)
        if not key: V = V * np.array([1, self.hd / 1.086, 1])      # shells are authored on a 1.086 deep skull
        return mesh(name, V, F_.tolist(), m, hp)
    def _hair_TEEN(self, hp): self._shell("TEEN_hair", hair_mat("b_hair_leo", "#22282B", "#0B0E0F", .50, .10, cool=True), hp)
    def _hair_GRANDPA(self, hp):
        self._shell("GP_hair", hair_mat("b_hair_white", "#E4E3E0", "#A9A7A6", .50, .10), hp); f = lambda x, z: self.front_y(x, z); bm = hair_mat("b_tash", "#DFE1E1", "#A9ABAD", .55, .08)
        t = self._shell("GP_tash", bm, hp, "tash"); t.location = (0, f(0, .37) + .005, .365)
        for sx in (-1, 1): b = self._shell(f"GP_brow{sx}", bm, hp, "brow"); b.location = (sx * .20, f(.2, .80) + .008, .80); b.scale = (sx, 1, 1); b.rotation_euler = (rad(-4), 0, 0)
    def _hair_GRANDMA(self, hp):
        self._shell("NN_hair", hair_mat("b_hair_grey", "#A2A5A9", "#6A6C71", .40, .22), hp)
        w = pbr("b_wire", "#8B8580", .35, .3, metal=.35); g = empty("NN_glasses", (0, 0, 0), hp); zc = 61 * K; cx = .222; R = .178; yy = -self.hd / 2 - .055          # real wire rims
        for s in (-1, 1):
            tube(f"NN_rim{s}", [(s * cx + R * math.cos(a), yy, zc + R * math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(26)]], .0135, w, g, 72, 10)
            tube(f"NN_tmp{s}", [(s * (cx + R), yy, zc + .02), (s * (cx + R + .10), yy + .02, zc + .03), (s * (self.hw / 2 + .02), yy + .16, zc + .03), (s * (self.hw / 2 + .02), .1, zc + .04)], .0125, w, g, 24, 10)
        tube("NN_bridge", [(-cx + R, yy, zc + .01), (0, yy - .015, zc + .035), (cx - R, yy, zc + .01)], .0125, w, g, 12, 10)
    def _black(self): return hair_mat("b_hair_black", "#22282B", "#0B0E0F", .46, .16, cool=True)
    def _hair_MOM(self, hp): self._shell("MOM_hair", self._black(), hp)
    def _hair_GIRL(self, hp):
        m = self._black(); self._shell("MEI_hair", m, hp); ty = pbr("b_tie", "#E3B23C", .5, .15)
        for s in (-1, 1):
            b = Vector((s * .60, .08, 1.02)); d = Vector((s * .86, 0, .50)).normalized(); lathe(f"MEI_tie{s}", [(.08, -.04), (.135, -.04), (.155, -.015), (.155, .015), (.135, .04), (.08, .04)], ty, hp, tuple(b + d * .05), d.to_track_quat("Z", "Y").to_euler())
            t = self._shell(f"MEI_tail{s}", m, hp, "hair_TAIL"); t.location = b + d * .06; t.rotation_euler = (0, rad(-24 if s > 0 else 204), 0) if s > 0 else (0, rad(24), rad(180))
