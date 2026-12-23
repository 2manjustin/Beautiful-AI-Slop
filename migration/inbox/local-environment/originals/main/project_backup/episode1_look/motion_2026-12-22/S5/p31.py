def sub(f, L):
    s = open(f, encoding='utf-8').read()
    for a, b in L: assert a in s, (f, a[:60]); s = s.replace(a, b)
    open(f, 'w', encoding='utf-8').write(s)
sub('clip.py', [('("PC",) if sys.argv[3:] == ["pc"] else ("Mac",), 48)', '("PC",) if sys.argv[3:] == ["pc"] else ("Mac",), 24)')])
sub('studio_build.py', [('    for m, d in getattr(CF, "MOODS", {}).items() if mk is not None else ():', '''    if mk is not None:      # acting faces: the painter raises the brows itself, and between words the mouth is the face's own
        for m in getattr(CF, "MOODS", {}):
            if m in mk.EX: x = list(mk.EX[m]); x[5] = 0.; x[0] = x[0] if isinstance(CF.MOODS[m]["mouth"], tuple) else 0.; mk.EX[m] = tuple(x)
    for m, d in getattr(CF, "MOODS", {}).items() if mk is not None else ():''')])
sub('props_desk.py', [('f"ORDER {first + no}"', 'f"ORDER {first + cols * per - 1 - no}"'), ('first, per, 7)', 'first, per, 8)'), ('order numbers rise downwards"""', 'the newest order (highest number) is at the top, where the paper comes out"""')])
sub('ep1_clips.py', [
 ('edge=.50, first=16)', 'edge=.50, first=1)'), ('r=.10, first=12)', 'r=.10, first=-29)'),
 ('M.look(leo, paper, t2 + 1.2, .5, .42); M.look(leo, paper, 6.4, .5, .5)', 'real = V(p[0] + .45, p[1], p[2] + .1); M.look(leo, real, t2 + .15, .45, .42); M.look(leo, paper, t2 + 1.75, .4, .45); M.look(leo, real, 6.35, .45, .40)'),
 ('M.look(leo, c); M.look(gp, c); M.look(leo, V(-4.6, -8.2, 3.6), 1.15, .35, .55); M.look(leo, c, 1.95, .35)', 'low = V(c.location.x, c.location.y + .75, c.location.z - 1.6); M.look(leo, low, amount=1.); M.look(gp, c); M.look(leo, V(-4.6, -8.2, 3.6), 1.4, .35, .55); M.look(leo, low, 2.2, .35, 1.)'),
 ('M.sway(pot, .8)', 'M.sway(pot, .8); M.glide(pot, .15, (0, 0, -.07), .8); M.glide(pot, 1.1, (0, 0, .07), .7); M.glide(pot, 2.55, (0, 0, .20), .75)'),
 ('M.grip_both(leo, b); home', 'mine = {q: dict(M.actor(leo).hands[q][0][1]) for q in "LR"}; M.grip_both(leo, b); home'),
 ('for q in "LR": w = dict(keep[q])', '''near = min("LR", key=lambda q: (keep[q]["W"] - bpy.context.scene.camera.location).length); lift = float(os.environ.get("NEAR_UP", ".30")); on[near]["W"] = b.matrix_world.inverted() @ (keep[near]["W"] + V(0, 0, lift) + d * .06)      # the hand we see holds the side of the bag, not Leo's fist
    for q in "LR": w = dict(keep[q])'''),
 ('M.glide(b, 1.55, tuple(d * .10), .60)', '''[M.actor(leo).to(q, 1.0, dict(mine[q], W=mine[q]["W"] - d * .62 + V(0, 0, .06)), .42, "smooth", (0, 0, .05)) for q in "LR"]; M.glide(b, 1.28, tuple(d * .34 + V(0, 0, .10)), .62); M.look(leo, cu, 1.35, .35, .6)'''),
])
