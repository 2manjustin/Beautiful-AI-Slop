import json, re
p='skill/scripts/move_kit.py'; s=open(p,encoding='utf8').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
R('def look(f, target, t=-1e6, dur=.40, amount=.86): a = actor(f); a.looks.append((t, target, dur, amount))','def look(f, target, t=-1e6, dur=.40, amount=.86, head=None):\n    """head = own tilt of the head in degrees (+ down): the eyes go to the target while the head stays lower or higher"""\n    a = actor(f); a.looks.append((t, target, dur, amount, head))')
R('for t0, tg, d, am in s.looks:','for t0, tg, d, am, hd in s.looks:'); R('hp += (p * .8 - hp) * w;','hp += ((p * .8 if hd is None else hd) - hp) * w;')
i=s.index('def write_on('); j=s.index('def tap(')
s=s[:i]+'''def on_surface(path, root, gap=.004):
    """path(v) laid onto the real top of a page or board (root and everything under it), so a pen tip touches it"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); T = [(BVHTree.FromObject(o, dg), wm(o)) for o in [root, *root.children_recursive] if o.type == "MESH" and not o.hide_render]
    def f(v):
        p = Vector(path(v)); Z = [p.z - .06]
        for b, m in T:
            i = m.inverted(); q = b.ray_cast(i @ Vector((p.x, p.y, p.z + .5)), (i.to_3x3() @ Vector((0, 0, -1))).normalized())
            if q[0] is not None: Z.append((m @ q[0]).z)
        return Vector((p.x, p.y, max(Z) + gap))
    return f
def write_on(f, pen, path, t0, t1, v0, v1, side="L", wiggle=1., back=.50, lift=.09):
    """the held pen writes along path(v) -> world point, v from v0 to v1; where the path jumps to the next line it lifts and glides over in `back` seconds.  Pose the hand first (study + pose_to + take).
    -> name of an ease for animate(): with it the ink appears exactly under the tip"""
    a = actor(f); M0 = _at(pen, t0); tip0 = M0.translation.copy(); H = _hand_of(a, side); W0, Q0 = H.translation.copy(), H.to_quaternion(); n = max(8, int((t1 - t0) * 120)); X = np.array([path(v0 + (v1 - v0) * i / n)[:] for i in range(n + 1)]); st = np.linalg.norm(np.diff(X, axis=0), axis=1); jump = st > max(.04, 6 * np.median(st)); nj = int(jump.sum()); back = min(back, .5 * (t1 - t0) / max(1, nj)); dt = np.where(jump, back, (t1 - t0 - nj * back) / max(1, n - nj)); C = np.r_[0, np.cumsum(dt)]
    hz = 240; N = int((t1 - t0) * hz) + 1; I = np.clip(np.searchsorted(C, np.arange(N) / hz, "right") - 1, 0, n - 1); k = np.clip((np.arange(N) / hz - C[I]) / dt[I], 0, 1); J = jump[I]; ke = np.where(J, k ** 3 * (k * (6 * k - 15) + 10), k)[:, None]; Y = X[I] * (1 - ke) + X[I + 1] * ke; up = np.where(J, np.sin(np.pi * k) ** 2, 0.); V_ = (I + np.where(J, (k > .5) * 1., k)) / n
    g = np.exp(-.5 * (np.arange(-24, 25) / 7.) ** 2); g /= g.sum(); sm = lambda y: np.convolve(np.pad(y, 24, "edge"), g, "valid"); Y = np.stack([sm(Y[:, i]) for i in range(3)], 1); up = sm(up); r = random.Random(a.seed); ph = [r.uniform(0, 6.28) for _ in range(3)]; R_ = rot(wm(f.torso))
    def fn(t):
        u = max(0., min(1., (t - t0) / (t1 - t0))) * (N - 1); i = min(N - 2, int(u)); k = u - i; p = Y[i] * (1 - k) + Y[i + 1] * k; j = up[i] * (1 - k) + up[i + 1] * k; e = wiggle * (1 - j) * smooth((t - t0) / .15) * smooth((t1 - t) / .15); x = t - t0
        w = R_ @ Vector((-.012 * math.sin(6.283 * 3.1 * x + ph[0]), .028 * math.sin(6.283 * 3.7 * x + ph[1]) + .012 * math.sin(6.283 * 2.3 * x + ph[2]), 0)) * e; W, Q = W0 + Vector(p) - tip0 + w + Vector((0, 0, lift * j)), Q0 @ Quaternion((1, 0, 0), rad(2.2 * e * math.sin(6.283 * 3.7 * x)))
        return W + Vector((0, 0, ((Q @ Q0.inverted()) @ (W0 - tip0) - (W0 - tip0)).z)), Q      # the small rolling of the hand never lifts the tip
    c = a.last(side, t0); a.to(side, t0 - .25, dict(fn=fn, pole=c["pole"], kind=c["kind"]), .25, "smooth", (0, 0, .05)); nm = f"write{len(EASE)}"; EASE[nm] = lambda u: float(np.interp(max(0., min(1., u)) * (N - 1), np.arange(N), V_)); return nm
'''+s[j:]
compile(s,p,'exec'); open(p,'w',encoding='utf8',newline='\n').write(s)
q='ep1_moves.py'; s=open(q,encoding='utf8').read(); i=s.index('def clip1('); j=s.index('def clip8(')
s=s[:i]+'''def clip1(leo, pencil, notebook, textbook, table_z, v=(.34, .40, .46), side="R", yale=2.25):
    """Leo hunched over his work, mouth shut (voice-over): writes, glances up when "Yale" is spoken (second `yale`) with a first hint of a smile, checks the textbook, writes on with a small confident smile.
    v = how much of the homework is written at the start, at the pause, at the end"""
    g0 = yale - .22; g1 = yale + .78; M.idle(leo, 1.1, blinks=False); M.blink(leo, .85, g0 + .02, g1 + .10, 4.95); M.move(leo, "lean", -9, 10, .1); M.expr(leo, "flat"); path = M.on_surface(lambda x: K.ink_pos(notebook, x), notebook); w = g0 + .12; b = g1 + .80
    P = M.study(leo, lambda: A.pose(leo, "write", prop=pencil, table=table_z, side=side, page=notebook, keep=True, target=path(v[2]), hunch=10), [pencil]); P[side]["pole"] = ELBOW if side == "L" else P[side]["pole"]; M.pose_to(leo, P, -1); M.take(leo, pencil, -1, P)
    M.look(leo, path((v[0] + v[1]) / 2), amount=.50); e = M.write_on(leo, pencil, path, -.30, w, v[0], v[1], side); M.animate(**ink(notebook), t=-.30, v=v[1], dur=w + .30, start=v[0], ease=e)
    M.look(leo, (-8, -16), g0, .42, .40, head=13); M.expr(leo, "smirk", g0 + .28, .40); M.look(leo, textbook, g1, .45, .55); M.look(leo, path((v[1] + v[2]) / 2), b - .10, .42, .50)
    e = M.write_on(leo, pencil, path, b, 6.4, v[1], v[2], side); M.animate(**ink(notebook), t=b, v=v[2], dur=6.4 - b, ease=e); return dict(pencil_write=[0., b], glance=[g0, g1])


'''+s[j:]; compile(s,q,'exec'); open(q,'w',encoding='utf8',newline='\n').write(s)
c=open('clip1_final.py').read(); src=open('../S1/final/scenes/ep.py').read(); assert c.count('N = 132;')==1; c=c.replace('N = 132;','N = 142;')
i=c.index('def dim('); j=c.index('def still():'); c=c[:i]+src[src.index('def dim(root'):src.index('def cast():')]+'dim(tb, .74); dim(nb, .84); [dim(leo.arms[q], .93, only="skin") for q in "RL"]\n'+c[j:]; open('clip1_final.py','w').write(c)
d=json.load(open('ep1_moves.json')); [d[k].update(frames=v) for k,v in {'1':142,'2':218,'3a':76,'3b':80,'4a':72,'4b':52,'4c':128,'5':178,'6':262,'7':199,'9':120}.items()]; json.dump(d,open('ep1_moves.json','w'),indent=1); print('EDITED')
W=json.load(open('../S5/work/words.json')); print(json.dumps(W.get('1_leo',W))[:900])
