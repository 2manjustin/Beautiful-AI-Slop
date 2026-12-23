"""hair_locks.py - sculpted plastic hair from thick swept locks (refs/turnaround.png of GRANDPA and GRANDMA).
Each lock is its own tapered, grooved, flattened tube, so creases between locks stay crisp (no voxel remesh).
Head frame (hair pivot): x +-0.51, y -0.48 (face) .. +0.48, z 0.12 .. 1.12 (skull top)."""
import math, random
import bpy
from mathutils import Vector
import brick_engine as E

CEN = Vector((0, 0.05, 0.62))


def _cr(P, t):
    n = len(P) - 1; f = min(t * n, n - 1e-6); i = int(f); u = f - i
    a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]
    return 0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)


def lock(V, F, pts, w, h, groove=0.24, strands=3, tip=0.25, seg=26, ring=28, lift=None):
    """append one lock. w/h = half width / half thickness; tip = relative width at the end."""
    P = [Vector(p) for p in pts]; base = len(V)
    for i in range(seg + 1):
        t = i / seg; c = _cr(P, t)
        tan = (_cr(P, min(1, t + 0.02)) - _cr(P, max(0, t - 0.02))).normalized()
        out = (c - CEN); out = (out - tan * out.dot(tan)).normalized()
        side = tan.cross(out)
        root = min(1.0, math.sqrt(t / 0.14)) if t < 0.14 else 1.0
        end = 1.0 if t < 0.55 else 1 - (1 - tip) * ((t - 0.55) / 0.45) ** 1.6
        cap = math.sqrt(max(0.0, 1 - ((t - 0.93) / 0.07) ** 2)) if t > 0.93 else 1.0
        k = max(0.02, root * end * cap)
        for j in range(ring):
            a = 2 * math.pi * j / ring; u, v = math.cos(a), math.sin(a)
            g = 1 - groove * (0.5 - 0.5 * math.cos(2 * math.pi * strands * (u * 0.5 + 0.5))) if v > 0 else 1.0
            V.append(c + side * (w * k * u) + out * (h * k ** 0.7 * v * g))
    for i in range(seg):
        for j in range(ring):
            a, b = base + i * ring + j, base + i * ring + (j + 1) % ring
            F.append((a, a + ring, b + ring, b))
    F.append(tuple(base + j for j in range(ring))); F.append(tuple(base + seg * ring + j for j in range(ring))[::-1])


def _balls(V, F, balls, nu=28, nv=16):
    for bl in balls:
        x, y, z, r = bl[:4]; sx, sy, sz = bl[4] if len(bl) > 4 else (1, 1, 1); b = len(V)
        for i in range(nv + 1):
            t = math.pi * (i + 0.02) / (nv + 0.04)
            for j in range(nu):
                a = 2 * math.pi * j / nu; V.append(Vector((x + r * sx * math.sin(t) * math.cos(a), y + r * sy * math.sin(t) * math.sin(a), z + r * sz * math.cos(t))))
        F += [(b + i * nu + j, b + (i + 1) * nu + j, b + (i + 1) * nu + (j + 1) % nu, b + i * nu + (j + 1) % nu) for i in range(nv) for j in range(nu)]
        F += [tuple(b + j for j in range(nu)), tuple(b + nv * nu + j for j in range(nu))[::-1]]


def material(name, col, crease, rough=0.4, coat=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.3
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.1; ao.samples = 8
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0.25; e[0].color = tuple(E.hexc(crease)) + (1,); e[1].position = 0.85; e[1].color = tuple(E.hexc(col)) + (1,)
    L.new(ao.outputs["AO"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    return m


def _obj(name, V, F, mat, parent, fuse=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); me.materials.append(mat); E._link(o, parent)
    if fuse:   # melt overlapping locks into one sculpted mass with soft creases
        r = o.modifiers.new("fuse", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.016; r.use_smooth_shade = True
        s = o.modifiers.new("soft", "SMOOTH"); s.factor = 0.6; s.iterations = fuse
    return o


def grandpa(n, hp):
    import figure_hq as HA
    m = material(f"{n}_locks", "#D3D5D9", "#6A6C72", rough=0.5, coat=0.05)
    BASE = [(0, 0.07, 1.06, 0.54, (1.0, 0.94, 0.46)), (-0.04, -0.14, 1.17, 0.36, (1.3, 0.85, 0.46)), (0, 0.30, 0.78, 0.5, (1.07, 0.5, 0.92)),
                                 (-0.5, 0.12, 0.86, 0.3, (0.3, 1.2, 0.95)), (0.5, 0.12, 0.86, 0.3, (0.3, 1.2, 0.95))]
    BASE += [(-0.05, -0.24, 1.20, 0.3, (1.5, 0.80, 0.42))]
    V, F = [], []
    # big quiff: from the side part (x=+0.2) up and over to the far side
    for y, up, w in ((-0.43, 0.00, 0.13), (-0.27, 0.09, 0.14), (-0.08, 0.10, 0.15), (0.13, 0.06, 0.15), (0.33, -0.02, 0.15)):
        lock(V, F, [(0.24, y + 0.03, 1.13), (0.12, y - 0.05, 1.27 + up), (-0.16, y - 0.07, 1.31 + up),
                    (-0.42, y - 0.01, 1.20 + up * 0.7), (-0.565, y + 0.12, 0.98)], w, 0.105, tip=0.45)
    # short side of the part
    for y, w in ((-0.40, 0.12), (-0.2, 0.13), (0.02, 0.14), (0.26, 0.15)):
        lock(V, F, [(0.2, y, 1.15), (0.33, y - 0.02, 1.25), (0.49, y + 0.04, 1.15), (0.57, y + 0.13, 0.92)], w, 0.085, tip=0.45)
    for s in (-1, 1):   # sides combed back over the ears + short sideburn
        for k in range(4):
            z = 1.0 - 0.13 * k
            lock(V, F, [(s * 0.52, -0.38 + 0.05 * k, z), (s * 0.585, -0.12, z + 0.03), (s * 0.59, 0.2, z - 0.03), (s * 0.48, 0.5, z - 0.13)], 0.095, 0.06, tip=0.6)
        lock(V, F, [(s * 0.52, -0.33, 0.95), (s * 0.535, -0.32, 0.8), (s * 0.52, -0.28, 0.62)], 0.07, 0.035, strands=2, tip=0.6)
    for i in range(6):   # back
        x = -0.42 + 0.168 * i
        lock(V, F, [(x * 0.8, 0.3, 1.24), (x, 0.52, 1.05), (x * 1.05, 0.58, 0.7), (x, 0.52, 0.36)], 0.11, 0.07, tip=0.6)
    _balls(V, F, BASE)
    _obj(f"{n}_hairLocks", V, F, m, hp, {"GRANDMA": 3, "GRANDPA": 3}.get(n, 2))


def grandma(n, hp):
    import figure_hq as HA
    m = material(f"{n}_locks", "#A4A8AF", "#4A4D53", rough=0.42, coat=0.2)
    BASE = [(0, 0.09, 1.08, 0.58, (1.06, 0.92, 0.62)), (0, -0.16, 1.24, 0.36, (1.35, 0.85, 0.52)), (0, 0.32, 0.72, 0.56, (1.12, 0.52, 0.95)),
                                 (-0.54, 0.14, 0.78, 0.36, (0.36, 1.1, 1.1)), (0.54, 0.14, 0.78, 0.36, (0.36, 1.1, 1.1))]
    BASE += [(0.0, -0.20, 1.26, 0.32, (1.85, 1.0, 0.72)), (-0.56, 0.1, 0.72, 0.4, (0.34, 1.15, 1.15)), (0.56, 0.1, 0.72, 0.4, (0.34, 1.15, 1.15))]
    V, F = [], []; rng = random.Random(5); px = 0.07
    for s in (-1, 1):
        # face-framing wave: leaves an open arched forehead
        lock(V, F, [(px, -0.45, 1.12), (px + s * 0.17, -0.52, 1.22), (s * 0.4, -0.53, 1.10), (s * 0.525, -0.49, 0.90), (s * 0.60, -0.40, 0.76)], 0.12, 0.1, tip=0.55)
        for y, up in ((-0.44, -0.07), (-0.33, 0.04), (-0.17, 0.08), (0.0, 0.09), (0.18, 0.05), (0.36, -0.03)):   # waves off the part
            lock(V, F, [(px, y, 1.24 + up * 0.5), (px + s * 0.18, y - 0.04, 1.37 + up), (s * 0.44, y, 1.31 + up * 0.6), (s * 0.62, y + 0.03, 1.12),
                        (s * 0.66, y + 0.06, 0.95)], 0.135, 0.1, tip=0.5)
    def comma(c, r, spin, flip):   # one sculpted curl lying on the hair surface
        c = Vector(c); out = (c - CEN).normalized(); e1 = Vector((0, 0, 1)); e1 = (e1 - out * e1.dot(out)).normalized(); e2 = out.cross(e1) * flip
        pts = []
        for i in range(7):
            a = spin + i / 6 * math.radians(230); rr = r * (1 - 0.45 * i / 6)
            pts.append(c + e1 * (rr * math.cos(a)) + e2 * (rr * math.sin(a)) + out * (0.03 * i / 6))
        lock(V, F, pts, r * 0.85, 0.095, groove=0.16, strands=2, tip=0.45, seg=22, ring=20)
    for s in (-1, 1):
        for row, z in enumerate((0.98, 0.78, 0.58, 0.40)):
            for k in range(4):
                y = -0.36 + 0.25 * k + (0.1 if row % 2 else 0)
                if row == 3 and k == 0: y += 0.08
                comma((s * (0.655 - 0.03 * abs(row - 1) - 0.05 * (k == 3)), y, z + rng.uniform(-0.02, 0.02)), rng.uniform(0.125, 0.15), rng.uniform(-0.5, 0.3), s)
    for row, z in enumerate((1.12, 0.9, 0.68, 0.46)):   # back
        for k in range(5):
            comma((-0.46 + 0.23 * k + (0.06 if row % 2 else 0), 0.6, z), rng.uniform(0.13, 0.155), rng.uniform(-0.4, 0.4), 1 if k % 2 else -1)
    _balls(V, F, BASE)
    _obj(f"{n}_hairLocks", V, F, m, hp, {"GRANDMA": 3, "GRANDPA": 3}.get(n, 2))


def mom(n, hp):
    """side part (viewer's right), bangs swept across, sides gathered back into a low bun on her left."""
    import figure_hq as HA
    m = material(f"{n}_locks", "#161619", "#060607", rough=0.5, coat=0.05)
    BASE = [(0, 0.08, 1.06, 0.55, (1.02, 0.95, 0.46)), (0, -0.14, 1.17, 0.36, (1.35, 0.85, 0.42)), (0, 0.31, 0.74, 0.52, (1.08, 0.5, 0.98)),
                                 (-0.52, 0.14, 0.82, 0.32, (0.3, 1.15, 1.05)), (0.52, 0.14, 0.82, 0.32, (0.3, 1.15, 1.05))]
    BASE += [(0, -0.24, 1.15, 0.3, (1.75, 0.82, 0.50))]
    V, F = [], []
    lock(V, F, [(0.2, -0.43, 1.13), (0.02, -0.52, 1.17), (-0.25, -0.54, 1.06), (-0.46, -0.50, 0.88), (-0.565, -0.38, 0.62)], 0.15, 0.075, tip=0.5)
    lock(V, F, [(0.18, -0.43, 1.13), (0.31, -0.52, 1.12), (0.45, -0.52, 0.99), (0.55, -0.44, 0.80), (0.575, -0.34, 0.58)], 0.11, 0.07, tip=0.5)
    for y in (-0.41, -0.29, -0.1, 0.1, 0.3):
        lock(V, F, [(0.22, y, 1.18), (0.0, y - 0.04, 1.31), (-0.32, y - 0.02, 1.25), (-0.54, y + 0.05, 1.03), (-0.59, y + 0.14, 0.74)], 0.135, 0.075, tip=0.6)
        lock(V, F, [(0.18, y, 1.18), (0.35, y - 0.02, 1.27), (0.53, y + 0.04, 1.08), (0.59, y + 0.13, 0.74)], 0.135, 0.075, tip=0.6)
    for s in (-1, 1):
        for k in range(3):
            lock(V, F, [(s * 0.55, -0.32 + 0.06 * k, 0.86 - 0.14 * k), (s * 0.60, 0.02, 0.76 - 0.13 * k), (s * 0.53, 0.44, 0.60 - 0.09 * k), (0.38, 0.60, 0.42)], 0.105, 0.06, tip=0.6)
    for i in range(5):
        x = -0.4 + 0.2 * i
        lock(V, F, [(x * 0.8, 0.3, 1.22), (x * 1.05, 0.54, 0.98), (x * 0.7 + 0.12, 0.60, 0.66), (0.42, 0.60, 0.42)], 0.13, 0.07, tip=0.6)
    _balls(V, F, BASE)
    _obj(f"{n}_hairLocks", V, F, m, hp, {"GRANDMA": 3, "GRANDPA": 3}.get(n, 2))
    U, G = [], []; c = Vector((-0.02, 0.74, 0.50))   # big low bun: wrapped locks
    _balls(U, G, [(c.x, c.y, c.z, 0.25, (1.1, 0.9, 1.05))])
    for q in range(6):
        a = q * 1.047; pts = [c + Vector((0.27 * math.cos(a + t), 0.08 + 0.12 * t / 2.4, 0.27 * math.sin(a + t))) * (1 - 0.16 * t) for t in (0, 0.6, 1.2, 1.8, 2.4)]
        lock(U, G, pts, 0.12, 0.08, strands=2, tip=0.4)
    _obj(f"{n}_bun", U, G, m, hp, 3)


def teen(n, hp):
    """satin black crop: chunky distinct lobes on top and in the fringe, straight sides, squared sideburns."""
    import figure_hq as HA
    m = material(f"{n}_locks", "#18191C", "#060607", rough=0.55, coat=0.0)
    BASE = [(0, 0.06, 1.08, 0.55, (1.03, 0.95, 0.5)), (0, 0.30, 0.78, 0.52, (1.06, 0.5, 0.95)),
                                 (-0.52, 0.10, 0.88, 0.3, (0.28, 1.25, 1.0)), (0.52, 0.10, 0.88, 0.3, (0.28, 1.25, 1.0))]
    rng = random.Random(3); B = []
    for r, y in enumerate((-0.36, -0.14, 0.08, 0.30)):
        for k in range(4):
            x = -0.39 + 0.26 * k + (0.10 if r % 2 else 0)
            if abs(x) > 0.5: continue
            B.append((x, y, 1.27 + 0.1 * (1 - (x / 0.5) ** 2) - (0.05 if r in (0, 3) else 0) + rng.uniform(-0.02, 0.02), rng.uniform(0.205, 0.235), (1.0, 1.15, 0.8)))
    for k in range(5):   # fringe lobes, clear of the brows
        B.append((-0.42 + 0.21 * k, -0.455, 1.075 + (0.03 if k % 2 else 0), 0.155, (1.0, 0.62, 1.0)))
    for s in (-1, 1):   # the fringe block wraps round onto the temples
        for k in range(4): B.append((s * 0.50, -0.40 + 0.17 * k, 1.09, 0.16, (0.72, 0.8, 0.95)))
    HA.meta(f"{n}_hairTop", hp, m, B, resolution=0.014, smooth=7)
    V, F = [], []
    for s in (-1, 1):
        for k in range(6):
            y = -0.40 + 0.165 * k; zb = (0.99, 0.97, 0.76, 0.75, 0.48, 0.46)[k]
            lock(V, F, [(s * 0.48, y, 1.24), (s * 0.545, y, 1.08), (s * 0.55, y, (1.0 + zb) / 2), (s * 0.54, y, zb)], 0.105, 0.075, groove=0.12, strands=2, tip=0.95)
    for i in range(6):
        x = -0.44 + 0.176 * i
        lock(V, F, [(x, 0.42, 1.22), (x, 0.56, 1.02), (x, 0.58, 0.7), (x, 0.54, 0.38)], 0.095, 0.05, groove=0.12, strands=2, tip=0.95)
    _balls(V, F, BASE)
    _obj(f"{n}_hairLocks", V, F, m, hp, {"GRANDMA": 3, "GRANDPA": 3}.get(n, 2))


def girl(n, hp):
    """Mei: side-swept fringe, face-framing sides, two bouncy pigtails with yellow ties."""
    import figure_hq as HA
    m = material(f"{n}_locks", "#1F1F22", "#08080A", rough=0.45, coat=0.1)
    BASE = [(0, 0.08, 1.06, 0.55, (1.02, 0.95, 0.46)), (0, -0.14, 1.17, 0.36, (1.35, 0.85, 0.42)), (0, 0.31, 0.74, 0.52, (1.06, 0.5, 0.98)),
                                 (-0.52, 0.14, 0.8, 0.32, (0.3, 1.15, 1.1)), (0.52, 0.14, 0.8, 0.32, (0.3, 1.15, 1.1))]
    BASE += [(0, -0.24, 1.15, 0.3, (1.75, 0.82, 0.50))]
    V, F = [], []
    lock(V, F, [(0.12, -0.43, 1.14), (-0.04, -0.52, 1.13), (-0.27, -0.54, 1.02), (-0.45, -0.51, 0.84)], 0.15, 0.07, tip=0.35)
    lock(V, F, [(0.10, -0.43, 1.14), (0.22, -0.52, 1.12), (0.38, -0.53, 1.0), (0.50, -0.49, 0.83)], 0.14, 0.07, tip=0.35)
    for s in (-1, 1):
        lock(V, F, [(s * 0.45, -0.44, 1.06), (s * 0.545, -0.43, 0.9), (s * 0.555, -0.38, 0.6), (s * 0.53, -0.34, 0.34)], 0.10, 0.06, tip=0.45)
        for y in (-0.39, -0.25, 0.0, 0.25):
            lock(V, F, [(0.1, y, 1.2), (s * 0.28, y, 1.29), (s * 0.5, y + 0.02, 1.12), (s * 0.58, y + 0.04, 0.85)], 0.14, 0.07, tip=0.6)
        c = Vector((s * 0.72, 0.05, 1.10))
        for a, L, w in ((0.75, 0.50, 0.15), (0.35, 0.56, 0.17), (-0.05, 0.52, 0.16)):   # one chunky curved tail, three broad locks
            for yy in (-0.07, 0.08):
                d = Vector((s * math.cos(a), 0, math.sin(a)))
                lock(V, F, [c - d * 0.06, c + d * L * 0.45 + Vector((0, yy, 0.05)), c + d * L * 0.85 + Vector((s * 0.02, yy * 1.3, -0.06)), c + d * L + Vector((s * 0.03, yy * 1.2, -0.30))], w, 0.12, groove=0.16, strands=3, tip=0.22)
        HA.torus_arc(f"{n}_tie{s}", 0.105, 0.05, 360, HA.tmat(f"{n}_tieC", "#F0C648", "plastic"), hp, (s * 0.63, 0.05, 1.09), rot=(0, math.radians(90), 0), nu=28)
    for i in range(6):
        x = -0.42 + 0.168 * i
        lock(V, F, [(x * 0.8, 0.3, 1.22), (x, 0.52, 1.0), (x * 1.05, 0.58, 0.65), (x, 0.52, 0.3)], 0.11, 0.06, tip=0.6)
    _balls(V, F, BASE)
    _obj(f"{n}_hairLocks", V, F, m, hp, {"GRANDMA": 3, "GRANDPA": 3}.get(n, 2))
