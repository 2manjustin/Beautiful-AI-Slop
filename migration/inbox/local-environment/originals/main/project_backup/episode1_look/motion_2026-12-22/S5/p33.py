def sub(f, L):
    s = open(f, encoding='utf-8').read()
    for a, b in L: assert a in s, (f, a[:60]); s = s.replace(a, b)
    open(f, 'w', encoding='utf-8').write(s)
sub('ep1_clips.py', [
 ('def steam(s, name, at, N, fps, w=.5, h=.8, a=.16):\n        import teafx as X; r = X.steam(name, at, 1, N, fps, w=w, h=h, a=a); return r', '''def steam(s, name, at, N, fps, w=.5, h=.8, a=.16, glow=None):
        import teafx as X; r = X.steam(name, at, 1, N, fps, w=w, h=h, a=a)
        if glow:      # white and warm: brighter than what stands behind it, else it reads as smoke
            o = r if getattr(r, "matrix_world", None) is not None else bpy.data.objects[name]; e = next(q for q in o.data.materials[0].node_tree.nodes if q.type == "EMISSION"); e.inputs[0].default_value = (1., .90, .80, 1.); e.inputs[1].default_value = glow
        return r'''),
 ('tuple(pl.location + V(-.08, .13, .22)), N, sh["fps"], w=.95, h=1.25, a=.45)', 'tuple(pl.location + V(-.10, .10, .20)), N, sh["fps"], w=.46, h=.62, a=.13, glow=2.6)'),
 ('M.look(gm, leo, 4.3, .5, .7)', 'M.look(gm, leo, 4.3, .5, .38)'),
 ('low = M.level(P, test, (.58, -1.08, .05), me)', '''low = M.level(P, test, (.40, -.80, 0), me); side, rel = P["rel"][test.name]; R = Quaternion((1, 0, 0), math.radians(-62)); q = R @ low[side]["Q"]; TW = V(.40, -.86, float(os.environ.get("LAP", "-.42"))) - q @ rel.translation; low[side] = dict(low[side], Q=q, TW=TW, pole=M.best_pole(me, side, TW, q))      # the test lies in her lap until she shows it
    M.pose_to(me, {"L": P["L"]}, -1, sides="L") if side == "R" else None      # her free arm moves with her body: the sleeve can't fold'''),
])
s=open('ep1_clips.py',encoding='utf-8').read(); print([l for l in s.splitlines() if l.startswith(('import','from'))])
