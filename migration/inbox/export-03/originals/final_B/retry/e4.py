from ed import sub
import re
p="skill/scripts/hair_locks.py"; s=open(p,encoding="utf-8").read()
# base volumes go into the same mesh as the locks, so nothing can gap
s=re.sub(r'HA\.meta\(f"\{n\}_hair", hp, m, (\[.*?\]), resolution=0\.02, smooth=\d+\)', r'BASE = \1', s, flags=re.S)
s=s.replace('_obj(f"{n}_hairLocks", V, F, m, hp','_balls(V, F, BASE)\n    _obj(f"{n}_hairLocks", V, F, m, hp')
s=s.replace('def material(name','''def _balls(V, F, balls, nu=28, nv=16):
    for bl in balls:
        x, y, z, r = bl[:4]; sx, sy, sz = bl[4] if len(bl) > 4 else (1, 1, 1); b = len(V)
        for i in range(nv + 1):
            t = math.pi * (i + 0.02) / (nv + 0.04)
            for j in range(nu):
                a = 2 * math.pi * j / nu; V.append(Vector((x + r * sx * math.sin(t) * math.cos(a), y + r * sy * math.sin(t) * math.sin(a), z + r * sz * math.cos(t))))
        F += [(b + i * nu + j, b + (i + 1) * nu + j, b + (i + 1) * nu + (j + 1) % nu, b + i * nu + (j + 1) % nu) for i in range(nv) for j in range(nu)]
        F += [tuple(b + j for j in range(nu)), tuple(b + nv * nu + j for j in range(nu))[::-1]]


def material(name''',1)
i=s.index("def mom("); j=s.index("def teen("); k=s.index("def girl(")
gp,mo,te,gi=s[:i],s[i:j],s[j:k],s[k:]
front='BASE += [(0, -0.27, 1.14, 0.3, (1.62, 0.70, 0.42))]\n    V, F = [], []'
mo=mo.replace('V, F = [], []',front); gi=gi.replace('V, F = [], []',front)
gp=gp.replace('V, F = [], []\n    # big quiff','BASE += [(-0.05, -0.24, 1.20, 0.3, (1.5, 0.80, 0.42))]\n    V, F = [], []\n    # big quiff')
gp=gp.replace('V, F = [], []; rng = random.Random(5)','BASE += [(0.0, -0.22, 1.24, 0.32, (1.7, 0.86, 0.6)), (-0.56, 0.1, 0.72, 0.4, (0.34, 1.15, 1.15)), (0.56, 0.1, 0.72, 0.4, (0.34, 1.15, 1.15))]\n    V, F = [], []; rng = random.Random(5)')
mo=re.sub(r'    bx, by, bz = .*?\n    HA\.meta.*?\n','''    U, G = [], []; c = Vector((-0.02, 0.74, 0.50))   # big low bun: wrapped locks
    _balls(U, G, [(c.x, c.y, c.z, 0.25, (1.1, 0.9, 1.05))])
    for q in range(6):
        a = q * 1.047; pts = [c + Vector((0.27 * math.cos(a + t), 0.08 + 0.12 * t / 2.4, 0.27 * math.sin(a + t))) * (1 - 0.16 * t) for t in (0, 0.6, 1.2, 1.8, 2.4)]
        lock(U, G, pts, 0.12, 0.08, strands=2, tip=0.4)
    _obj(f"{n}_bun", U, G, m, hp, 3)
''',mo,flags=re.S)
te=te.replace('zb = 0.55 if k == 0 else (0.80 if k == 1 else 0.52)','zb = (0.99, 0.97, 0.76, 0.75, 0.48, 0.46)[k]').replace('0.09, 0.045, groove=0.12','0.105, 0.075, groove=0.12')
te=te.replace('    HA.meta(f"{n}_hairTop"','''    for s in (-1, 1):   # the fringe block wraps round onto the temples
        for k in range(4): B.append((s * 0.50, -0.40 + 0.17 * k, 1.09, 0.16, (0.72, 0.8, 0.95)))
    HA.meta(f"{n}_hairTop"''')
a=gi.index("        for k in range(7):"); b=gi.index("        HA.torus_arc")
gi=gi[:a]+'''        for a, L, w in ((0.75, 0.50, 0.15), (0.35, 0.56, 0.17), (-0.05, 0.52, 0.16)):   # one chunky curved tail, three broad locks
            for yy in (-0.07, 0.08):
                d = Vector((s * math.cos(a), 0, math.sin(a)))
                lock(V, F, [c - d * 0.06, c + d * L * 0.45 + Vector((0, yy, 0.05)), c + d * L * 0.85 + Vector((s * 0.02, yy * 1.3, -0.06)), c + d * L + Vector((s * 0.03, yy * 1.2, -0.30))], w, 0.12, groove=0.16, strands=3, tip=0.22)
'''+gi[b:]
open(p,"w",encoding="utf-8").write(gp+mo+te+gi)
sub("skill/scripts/figure_ref.py",[('c = w * 0.10; n0 = w * 0.17','c = w * 0.19; n0 = w * 0.16'),('b.width = w * 0.07; b.segments = 4','b.width = w * 0.13; b.segments = 5')])
sub("frames.py",[('.props["hand"+side]','.props["hand"+side]') if 0 else ('print("build','print(sorted(figs["GRANDPA"].faces), flush=True); print("build'),
 ('head=(0, 0, 20), expr="smile", L=(-1.75','head=(0, 0, 32), expr=BL, L=(-1.75'),
 ('-30, z=-.28, sit=False','-30, z=-.02, sit=False'),('L=(1.35, -.85, 3.22), Rr=(1.85, -.95, 3.22)','L=(1.30, -.95, 3.08), Rr=(1.95, -.95, 3.02)'),
 ('c = Vector((1.55, -1.25, 2.62)); k = .74','c = Vector((1.55, -1.25, 2.50)); k = .74'),
 ('expr="smile", L=(-.7, .45','expr="grin", L=(-.7, .45'),
 ('def F1():','BL = next((k for k, t in figs["GRANDPA"].faces if k in ("blink", "closed", "sleepy") and not t), "smile")\n\n\ndef F1():')])
