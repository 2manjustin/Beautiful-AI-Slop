"""figure_b.py - DESIGN B minifigures: new lofted bodies/heads textured from the user's sheets (assets/texb), sculpted hair.
Rig interface = figure_ref.Figure: root, hips, hips_z, legs, torso, arms, elbows, props[handL/R], head, head_z, face,
faces{(expr, talking):[objs]}, mouths, brows, extra_toggle, robot, scale.   Extra: reach() 2-bone IK, orient_hand(),
set_hand(side, 'claw'|'mitt'), show_face(expr, talk).  Local front is -Y, arms hang along -Z, elbow bend = negative X rotation."""
import math, os, random
import bpy, bmesh
from mathutils import Matrix, Vector
import brick_engine as E
from brick_engine import empty, hexc, _link
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TX = os.path.join(ROOT, "assets", "texb")
K = 0.0092; rad = math.radians
EXPRS = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry", "half", "blink", "lips", "grin_closed", "squint"]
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
        g = nt.nodes.new("ShaderNodeVectorMath"); g.operation = "SCALE"; g.inputs["Scale"].default_value = gain; L.new(col, g.inputs[0]); col = g.outputs[0]
    L.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Specular IOR Level"].default_value = spec
    if bump:
        u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .03; L.new(i.outputs["Color"], u.inputs["Height"]); L.new(u.outputs["Normal"], b.inputs["Normal"])
    if alpha: L.new(i.outputs["Alpha"], b.inputs["Alpha"])
    if emit: L.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def hair_mat(name, col, crease, rough=.42, coat=.12, strands=5, bump=.35):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .35; b.inputs["Specular IOR Level"].default_value = .35; b.inputs["Specular Tint"].default_value = (.62, .82, 1, 1); b.inputs["Coat Tint"].default_value = (.8, .92, 1, 1)
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .11; ao.samples = 6; r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = .3; e[0].color = (*hexc(crease), 1); e[1].position = .85; e[1].color = (*hexc(col), 1); L.new(ao.outputs["AO"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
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
def skin_arm(o, elb, L1, soft=.20):
    """one continuous arm mesh: blends from the shoulder pivot to the elbow empty through a hook, so it bends softly."""
    g = o.vertex_groups.new(name="fore")
    for v in o.data.vertices:
        t = max(0, min(1, (-L1 + soft - v.co.z) / (2 * soft))); g.add([v.index], t * t * (3 - 2 * t), "REPLACE")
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
    "TEEN": dict(hips=1.62, torso=[(0, 167), (178, 165)], tz=178, Dt=.86, head=(123, 118, 118), aw=(.70, .64), ad=.78, L=(.74, .70), cr=.07,
                 leg="#2F5F92", shoe="#E8E6E2", sleeve="blue", hand="mitt"),
    "GRANDPA": dict(hips=1.62, torso=[(0, 168), (178, 166)], tz=178, Dt=.88, head=(124, 118, 118), aw=(.72, .66), ad=.80, L=(.74, .70), cr=.09,
                    leg="#5A3524", shoe="#1C1412", sleeve="tweed", hand="mitt"),
    "GRANDMA": dict(hips=1.39, torso=[(0, 160), (25, 155), (55, 148), (70, 146), (95, 143), (142, 131)], tz=142, Dt=.84, head=(123, 118, 116), aw=(.60, .54), ad=.64, L=(.64, .60), cr=.2,
                    leg="#1D1A19", shoe="#2A1F1B", sleeve="knit_green", hand="claw"),
    "MOM": dict(hips=1.84, torso=[(0, 155), (36, 140), (66, 144), (96, 152), (153, 151)], tz=153, Dt=.80, head=(121, 118, 116), aw=(.66, .60), ad=.72, L=(.72, .72), cr=.08,
                leg="#1C1D29", shoe="#161616", sleeve="white", hand="claw"),
    "GIRL": dict(hips=1.01, torso=[(0, 138), (86, 122), (109, 116)], tz=109, Dt=.80, head=(130, 116, 118), aw=(.50, .44), ad=.52, L=(.48, .44), cr=.17,
                 leg="#27406E", shoe="#EDEBE6", sleeve="knit_yellow", hand="claw"),
}
def sleeve_mats(n, kind):
    if kind == "blue": m = pbr("b_blue", "#2468C8", .5, .1, bump=.10, bscale=5); return m, m
    if kind == "white": m = pbr("b_white", "#ECE7DE", .7, 0, bump=.10, bscale=5); return m, m
    if kind == "tweed": m = tex("b_tweed", "tweed.png", uv=True, size=(.94, .46), rough=.85, bump=.35); return m, m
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
        self.torso = empty(f"{n}_torso", (0, 0, 0), self.hips); fr = tex(f"b_torso_{n}", f"torso_{n}.png", uv=True, rough=.62, bump=.12)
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
            sk = loft(f"{n}_armm{s}", [(-L1 - L2, wb, ad * .97), (r - (.12 if sh else 0), wt - (.02 if sh else 0), ad)], self.skin if sh else sl, pv, S["cr"], .09 if S["cr"] < .15 else .2, .03, box=True, nz=36); skin_arm(sk, eb, L1)
            if sh: loft(f"{n}_sleeve{s}", [(-.36, (wb + wt) / 2 + .06, ad + .07), (r, wt + .03, ad + .02)], sl, pv, S["cr"], .07, .025)
            if n == "TEEN":
                for z, h, c in ((.03, .06, "#B9812E"), (.09, .065, "#F0EADF"), (.15, .055, "#B9812E")): loft(f"{n}_cf{s}{z}", [(-L2 + z - h / 2, wb + .025, ad * .97 + .025), (-L2 + z + h / 2, wb + .025, ad * .97 + .025)], pbr("b_h" + c, c, .7, 0), eb, S["cr"], .006, .006)
            if n == "GRANDPA": loft(f"{n}_cf{s}", [(-L2 - .05, wb + .015, ad * .97 + .015), (-L2 + .05, wb + .015, ad * .97 + .015)], pbr("b_white", "#ECE7DE", .7, 0), eb, S["cr"], .02, .02)
            if n in ("GRANDMA", "GIRL"): loft(f"{n}_cf{s}", [(-L2 - .02, wb + .03, ad * .97 + .03), (-L2 + .15, wb + .035, ad * .97 + .035)], rib, eb, S["cr"], .03, .03, box=True)
            loft(f"{n}_wrist{s}", [(-L2 - (.12 if n == "GRANDPA" else .09), wb * .93, ad * .88), (-L2 + .1, wb * .93, ad * .88)], self.skin, eb, S["cr"], .02, .07)
            h = empty(f"{n}_hand{s}", (0, 0, -L2), eb); self.arms[s] = pv; self.elbows[s] = eb; self.props["hand" + s] = h
            self.hands[s] = {"claw": self._claw(s, h, wb, ad, round_=n in ("GRANDMA", "GIRL")), "mitt": self._grip(s, h, wb, "mitt", -.25, .22, .80, .27, .085, -.42), "grip": self._grip(s, h, wb)}; self.set_hand(s, S["hand"])
        # head (origin = torso top, chin at z = CH)
        self.CH = .035; hw, hh, hd = [q * K for q in S["head"]]; self.hw, self.hh, self.hd = hw, hh, hd; self.head = empty(f"{n}_head", (0, 0, th), self.torso); self.head_x = 0
        lathe(f"{n}_neck", [(hw * .3, -.03), (hw * .3, .16)], self.skin, self.head, n=32)
        self.er = .16; self.eb_ = .20; loft(f"{n}_headm", [(0, hw * .985, hd * .985), (hh * .35, hw, hd), (hh, hw * .985, hd * .985)], self.skin, self.head, self.er, .12, self.eb_, loc=(0, 0, self.CH), k=8)
        self.head_z = S["hips"] + th + self.CH + hh / 2; self.face = empty(f"{n}_face", (0, -hd / 2, self.CH + hh / 2), self.head); self.hp = empty(f"{n}_hairp", (0, 0, self.CH), self.head)
        self._decals(); getattr(self, "_hair_" + n)(self.hp); self.show_face("smile")

    # ---------------------------------------------------------------- hands
    def _claw(self, s, par, w, ad, round_):
        """thick open C in the X/Z plane, opening away from the wrist, extruded along Y."""
        P2 = []; W = w * 1.02; T = W * (.31 if round_ else .34); H = W * (1.02 if round_ else .92)
        if round_: ro = W * .60; ri = ro - T * .92; cz = -ro * .86; g = rad(36); o_ = [(ro, a) for a in [(-math.pi / 2 + g) + (2 * math.pi - 2 * g) * i / 36 for i in range(37)]]; i_ = [(ri, a) for a in [(1.5 * math.pi - g * 1.25) - (2 * math.pi - 2.5 * g) * i / 28 for i in range(29)]]; P2 = [(r * math.cos(a), cz + r * math.sin(a)) for r, a in o_ + i_]
        else:
            def arc(cx, cz, r, a0, a1, k=7): P2.extend((cx + r * math.cos(rad(a0 + (a1 - a0) * i / k)), cz + r * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(k + 1))
            c = W * .16; e = W * .10; nw = W / 2 - T
            arc(W / 2 - c, -c + .02, c, 0, 90); arc(-W / 2 + c, -c + .02, c, 90, 180); arc(-W / 2 + c, -H + c, c, 180, 270); arc(-nw - e, -H + e, e, 270, 360); arc(0, -T - nw + .03, nw, 180, 0, 10); arc(nw + e, -H * .93 + e, e, 180, 270); arc(W / 2 - c, -H * .93 + c, c, 270, 360)
        return self._extr(f"{self.name}_claw{s}", P2, ad * (.72 if round_ else .62), par, .07 if round_ else .06)
    def _grip(self, s, par, w, kind="grip", T=-.30, B=.36, L=.84, t=.29, nr=.13, nz=-.46):
        """big C grip seen side-on in the originals: finger slab curls over and down, thumb stub under the wrist, open notch between."""
        P2 = []; arc = lambda cy, cz, ry, rz, a0, a1, k=10: P2.extend((cy + ry * math.cos(rad(a0 + (a1 - a0) * i / k)), cz + rz * math.sin(rad(a0 + (a1 - a0) * i / k))) for i in range(k + 1))
        P2 += [(T, .04)]; arc(T + .36, -L + .36, .36, .36, 180, 270, 14); arc(B - .13, -L + .13, .13, .13, 270, 450, 10)
        arc(T + t + nr, nz, nr, nr, 270, 90, 12); arc(B - .11, -.22, .11, .11, -90, 0, 5); P2 += [(B, .04)]
        o = self._extr(f"{self.name}_{kind}{s}", P2, w * .96, par, .09 if kind == "grip" else .04); o.data.transform(Matrix.Rotation(rad(90), 4, "Z")); return o
    def _extr(self, name, P2, d, par, bev):
        m = len(P2); V = [(x, -d / 2, z) for x, z in P2] + [(x, d / 2, z) for x, z in P2]; F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(q, q + m, (q + 1) % m + m, (q + 1) % m) for q in range(m)]
        o = mesh(name, V, F, self.skin, par); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 5; b.limit_method = "ANGLE"; b.angle_limit = rad(50); o.modifiers.new("w", "WEIGHTED_NORMAL"); return o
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
    def place(self, side, kind, wrist, fwd, up=(0, 0, 1), follow=.7):
        """hand at `wrist` pointing along fwd; the elbow goes where the forearm lines up with the hand, so cuff and hand agree."""
        self.set_hand(side, kind); self.upd(); f = Vector(fwd).normalized(); W = Vector(wrist); S = self.arms[side].matrix_world.translation
        err = self.reach(side, W, (W - f * self.L2) - S + Vector((0, 0, -.55))); fa = (self.props["hand" + side].matrix_world.translation - self.elbows[side].matrix_world.translation).normalized()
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
        m = pbr("b_bow", "#8E1C22", .6, .05, bump=.1, bscale=12); y = -self.S["Dt"] / 2 - .05; z = self.th - .155; p = empty("gp_bow", (0, y, z), self.torso)
        blob("gp_bow_m", p, m, [("b", (0, -.02, 0), (.075, .07, .07), .4)] + [("b", (s * x, 0, 0), (.055, .05, h), .5) for s in (-1, 1) for x, h in ((.10, .07), (.16, .095), (.22, .115), (.255, .12))], .01, 2)

    # ---------------------------------------------------------------- hair (chin = z 0, units; measured on the sheets)
    def _hair_TEEN(self, hp):
        m = hair_mat("b_hair_leo", "#1C2027", "#06070A", .44, .12, bump=0); q = random.Random(4); A = []
        A += [("b", (0, .04, 1.08), (.62, .60, .20), .45), ("b", (0, .45, .72), (.60, .17, .50), .4), ("b", (0, -.50, 1.08), (.62, .165, .20), .5)]
        for x, z, w in ((-.50, 1.06, .17), (-.26, 1.03, .20), (.03, 1.015, .21), (.31, 1.035, .19), (.54, 1.06, .14)): A.append(("b", (x, -.52 + .10 * abs(x) ** 2, z + .055), (w, .20, .215), .75))      # fat fringe lobes
        for x, y, z, r in ((0, -.24, 1.27, .28), (-.36, -.20, 1.20, .25), (.36, -.20, 1.20, .25), (-.20, .14, 1.25, .27), (.22, .14, 1.25, .27), (-.48, .12, 1.12, .22), (.48, .12, 1.12, .22), (0, .42, 1.14, .26), (-.36, .42, 1.08, .24), (.36, .42, 1.08, .24)): A.append(("e", (x, y, z), (r * 1.05, r * 1.0, r * .88)))
        for s in (-1, 1):
            for i in range(4): y = -.45 + .175 * i; A.append(("b", (s * .600, y, .86 + .012 * (i % 2)), (.075, .135, .34 - .006 * (i % 2)), .5))         # front side panel -> eye line
            for i in range(3): y = .20 + .165 * i; A.append(("b", (s * .600, y, .68), (.08, .125, .47 - .008 * (i % 2)), .5))                         # longer back panel
            A.append(("e", (s * .58, -.36, 1.10), (.16, .22, .15)))
        for i in range(7): A.append(("b", (-.51 + .17 * i, .60, .66), (.125, .07, .50 + .008 * (i % 2)), .5))
        blob("TEEN_hair", hp, m, A, .0135, 5)
    def _white(self): return hair_mat("b_hair_white", "#D6D8DC", "#85888F", .40, .18, 4, .16)
    def _hair_GRANDPA(self, hp):
        m = self._white(); blob("GP_cap", hp, m, [("b", (0, .10, 1.10), (.60, .52, .17), .5), ("b", (0, .42, .74), (.60, .20, .50), .45)] + [("b", (s * .575, .20, .84), (.07, .36, .28), .5) for s in (-1, 1)], .02, 6)
        H = Locks((0, .08, .5))
        for y, up, w in ((.40, -.05, .19), (.18, .03, .20), (-.05, .06, .20), (-.27, .05, .19)):
            H.add([(.36, y, 1.10), (.20, y - .05, 1.30 + up), (-.10, y - .06, 1.40 + up), (-.44, y, 1.27 + up * .6), (-.66, y + .14, .96)], w, .13, .20, 3, .45)
        H.add([(.36, -.42, 1.06), (.22, -.55, 1.24), (-.06, -.64, 1.31), (-.36, -.62, 1.22), (-.58, -.48, 1.08), (-.70, -.20, 1.0)], .17, .13, .24, 3, .5, root=.2)      # front roll
        H.add([(.20, -.52, 1.10), (-.05, -.62, 1.16), (-.34, -.62, 1.10), (-.60, -.46, .99)], .10, .09, .2, 2, .3)
        for y, w in ((-.42, .15), (-.20, .17), (.04, .17), (.30, .18)): H.add([(.33, y, 1.10), (.42, y - .02, 1.27), (.58, y + .03, 1.20), (.68, y + .13, .92)], w, .10, .2, 3, .5)
        for s in (-1, 1):
            for k in range(3): z = 1.02 - .21 * k; H.add([(s * .60, -.50 + .16 * k, z), (s * .67, -.20 + .05 * k, z + .01), (s * .69, .20, z - .15), (s * .60, .64, z - .42)], .19, .085, .16, 3, .55)
            H.add([(s * .60, -.40, 1.02), (s * .645, -.33, .80), (s * .625, -.24, .60), (s * .60, -.20, .42)], .15, .06, .16, 3, .55)
        for i in range(7): x = -.51 + .17 * i; H.add([(x * .8, .34, 1.26), (x, .60, 1.06), (x * 1.05, .66, .66), (x, .60, .16)], .125, .075, .2, 2, .65)
        H.build("GP_locks", m, hp)
        B = Locks((0, .4, .6)); f = lambda x, z: self.front_y(x, z) - .012      # 3D brows + moustache
        for s in (-1, 1):
            B.add([(s * .07, f(.07, .78) , .775), (s * .16, f(.16, .82) - .01, .825), (s * .27, f(.27, .81), .80), (s * .34, f(.34, .75), .735)], .040, .032, .2, 2, .45)
            for k, (d, z) in enumerate(((.0, .0), (.045, -.03), (.09, -.055))): B.add([(-s * .02, f(0, .4) - .03, .425 + z * .5), (s * .13, f(.13, .40) - .045, .405 + z), (s * .25, f(.25, .33) - .03, .335 + z * .55), (s * (.345 - .05 * k), f(.34, .31), .325 - .012 * k)], .062, .05, .2, 2, .25)
        B.build("GP_tash", hair_mat("b_tash", "#EFEEEC", "#A8A5A2", .5, .1, 6, .3), hp)
    def _hair_GRANDMA(self, hp):
        m = hair_mat("b_hair_grey", "#A3A7AD", "#4A4D53", .36, .28, 5, .28); q = random.Random(7); H = Locks((0, .10, .62))
        blob("NN_cap", hp, m, [("e", (0, .10, 1.12), (.66, .60, .36)), ("b", (0, .36, .72), (.68, .32, .52), .6)] + [("b", (s * .64, .16, .78), (.13, .42, .44), .6) for s in (-1, 1)], .02, 6); px = .13
        for s in (-1, 1):
            H.add([(px, -.50, 1.16), (px + s * .16, -.62, 1.28), (s * .42, -.62, 1.20), (s * .58, -.55, 1.0), (s * .69, -.48, .82)], .16, .12, .22, 3, .6)
            for y, up in ((-.36, .02), (-.17, .07), (.04, .08), (.26, .04), (.46, -.06)): H.add([(px, y, 1.30 + up * .5), (px + s * .19, y - .05, 1.45 + up), (s * .50, y, 1.36 + up * .5), (s * .70, y + .03, 1.15), (s * .76, y + .05, .98)], .16, .12, .24, 3, .5)
            for row, z in enumerate((1.12, .90, .68, .47)):        # overlapping S-waves, tips flicking out
                for k in range(4):
                    y = -.44 + .31 * k + (.15 if row % 2 else 0) + (.12 if row == 3 and k == 0 else 0); x = .72 + .05 * math.sin(math.pi * (row + .6) / 4) - .05 * (k == 3); j = lambda: q.uniform(-.06, .06); y += q.uniform(-.05, .05); z = z + q.uniform(-.05, .05)
                    H.add([(s * (x - .10), y - .20 + j(), z + .12), (s * (x + .03), y - .10, z + .13 + j()), (s * (x + .08), y + .04, z + .02), (s * (x + .05), y + .10 + j(), z - .13), (s * (x + .04), y + .02, z - .25), (s * (x + .09), y - .08, z - .28 + j())], .165, .115, .18, 3, .14, root=.25)
        for row, z in enumerate((1.22, .98, .74, .50, .32)):
            for k in range(5):
                f = 1 if (k + row) % 2 else -1; x = -.56 + .28 * k + (.10 if row % 2 else -.02); y = .66 + .06 * math.sin(math.pi * (row + .5) / 5)
                H.add([(x - f * .14, y - .10, z + .13), (x - f * .05, y + .02, z + .13), (x + f * .06, y + .07, z + .02), (x + f * .08, y + .05, z - .12), (x - f * .02, y + .05, z - .22), (x - f * .10, y + .09, z - .23)], .165, .115, .18, 3, .14, root=.25)
        H.build("NN_locks", m, hp).scale = (.95, .96, .98)
        w = pbr("b_wire", "#8B8580", .35, .3, metal=.35); g = empty("NN_glasses", (0, 0, 0), hp); zc = 61 * K; cx = .232; R = .19; yy = -self.hd / 2 - .075          # real wire rims
        for s in (-1, 1):
            tube(f"NN_rim{s}", [(s * cx + R * math.cos(a), yy, zc + R * math.sin(a)) for a in [i / 24 * 2 * math.pi for i in range(26)]], .0125, w, g, 72, 10)
            tube(f"NN_tmp{s}", [(s * (cx + R), yy, zc + .02), (s * (cx + R + .10), yy + .02, zc + .03), (s * (self.hw / 2 + .025), yy + .16, zc + .03), (s * (self.hw / 2 + .03), .1, zc + .04)], .0125, w, g, 24, 10)
        tube("NN_bridge", [(-cx + R, yy, zc + .01), (0, yy - .015, zc + .045), (cx - R, yy, zc + .01)], .0125, w, g, 12, 10)
    def _black(self): return hair_mat("b_hair_black", "#1C2028", "#060709", .42, .14, 7, .30)
    def _hair_MOM(self, hp):
        m = self._black(); blob("MOM_cap", hp, m, [("e", (0, .08, 1.06), (.64, .62, .36)), ("b", (0, .38, .72), (.62, .25, .52), .55)] + [("b", (s * .60, .16, .84), (.09, .42, .34), .55) for s in (-1, 1)], .02, 6); H = Locks((0, .10, .55)); px = .20
        H.add([(px, -.46, 1.20), (.04, -.60, 1.22), (-.24, -.64, 1.10), (-.48, -.60, .93), (-.66, -.44, .72)], .19, .10, .16, 4, .5); H.add([(px, -.50, 1.16), (.08, -.63, 1.12), (-.06, -.65, .98), (-.16, -.62, .87)], .10, .06, .16, 2, .12)
        H.add([(px, -.46, 1.20), (.36, -.60, 1.14), (.53, -.58, .98), (.64, -.48, .78), (.68, -.36, .55)], .15, .09, .16, 3, .45)
        for y in (-.30, -.08, .16, .40):
            H.add([(px, y, 1.24), (-.04, y - .05, 1.42), (-.38, y - .02, 1.33), (-.63, y + .06, 1.05), (-.70, y + .16, .72)], .18, .10, .16, 4, .6); H.add([(px, y, 1.24), (.38, y - .03, 1.36), (.60, y + .04, 1.12), (.70, y + .14, .74)], .18, .10, .16, 4, .6)
        for s in (-1, 1):
            for k in range(3): H.add([(s * .64, -.46 + .10 * k, .94 - .19 * k), (s * .72, .02, .84 - .18 * k), (s * .64, .46, .66 - .13 * k), (.24, .80, .46)], .185, .08, .14, 3, .6)
            H.add([(s * .63, -.42, .86), (s * .645, -.38, .66), (s * .625, -.33, .46)], .09, .05, .16, 2, .15)
        for i in range(6): x = -.50 + .2 * i; H.add([(x * .8, .34, 1.30), (x * 1.05, .64, 1.04), (x * .7 + .10, .72, .70), (.34, .70, .42)], .15, .08, .16, 3, .6)
        H.build("MOM_locks", m, hp); c = Vector((.06, 1.16, .44)); B = Locks(c)      # low bun of overlapping lobes
        blob("MOM_bun", hp, m, [("e", c, (.25, .24, .28)), ("e", (.05, .84, .50), (.26, .30, .25))], .02, 3)
        for i in range(7): a = i / 7 * 2 * math.pi; e = lambda a, r, y: tuple(c + Vector((r * math.cos(a), y, r * 1.1 * math.sin(a)))); B.add([e(a - .5, .10, .17), e(a - .1, .24, .12), e(a + .4, .30, -.02), e(a + .9, .24, -.14)], .13, .08, .16, 2, .6)
        B.build("MOM_bunl", m, hp)
    def _hair_GIRL(self, hp):
        m = self._black(); w = self.hw / 2; blob("MEI_cap", hp, m, [("e", (0, .07, 1.02), (.67, .63, .31)), ("b", (0, .38, .68), (.65, .24, .50), .55)] + [("b", (s * .635, .14, .76), (.07, .46, .42), .55) for s in (-1, 1)], .02, 6); H = Locks((0, .08, .5)); px = .10
        for a, b_, w_ in ((-.10, 0, .13), (-.30, .02, .15), (-.50, .06, .13), (.20, .03, .12), (.40, .04, .14), (.56, .08, .10)):       # fringe: pointed, swept from the part
            H.add([(px + (a - px) * .15, -.44, 1.24), (px + (a - px) * .5, -.60, 1.18), (px + (a - px) * .85, -.655, 1.02), (a - .05 * (a < 0) + .03 * (a > 0), -.64 + b_, .80 - .04 * abs(a))], w_, .07, .14, 2, .08)
        for y in (-.30, -.06, .20, .44):
            for s in (-1, 1): H.add([(px, y, 1.22), (px + s * .22, y - .04, 1.31), (s * .50, y, 1.20), (s * .69, y + .05, .95), (s * .70, y + .10, .60)], .17, .08, .15, 4, .6)
        for s in (-1, 1): H.add([(s * .60, -.50, 1.02), (s * .69, -.46, .72), (s * .675, -.42, .30)], .10, .055, .15, 2, .3); H.add([(s * .68, -.30, .9), (s * .71, -.24, .6), (s * .67, -.18, .22)], .13, .055, .15, 2, .4)
        for i in range(7): x = -.54 + .18 * i; H.add([(x * .8, .32, 1.22), (x, .62, 1.0), (x * 1.04, .66, .6), (x, .60, .14)], .13, .07, .15, 3, .6)
        H.build("MEI_locks", m, hp); ty = pbr("b_tie", "#E3B23C", .5, .15)
        for s in (-1, 1):
            b = Vector((s * .62, .06, 1.17)); d = Vector((s * .8, 0, .55)).normalized(); lathe(f"MEI_tie{s}", [(.10, -.055), (.165, -.055), (.185, -.02), (.185, .02), (.165, .055), (.10, .055)], ty, hp, tuple(b), d.to_track_quat("Z", "Y").to_euler()); T = Locks(tuple(b + d * .20 + Vector((0, 0, -.35))))
            for k in range(7):
                a = k / 7 * 2 * math.pi; o = Vector((0, math.cos(a), math.sin(a) * .9)); L = .95 + .14 * math.sin(k * 2.4)
                T.add([b + d * .02 + o * .05, b + d * .20 + o * .13 + Vector((s * .02, 0, .04)), b + Vector((s * .36, 0, .24)) * L + o * .16, b + Vector((s * .55, 0, .12)) * L + o * .19, b + Vector((s * .66, 0, -.16)) * L + o * .17], .115, .075, .15, 2, .06)
            T.build(f"MEI_tail{s}", m, hp)
