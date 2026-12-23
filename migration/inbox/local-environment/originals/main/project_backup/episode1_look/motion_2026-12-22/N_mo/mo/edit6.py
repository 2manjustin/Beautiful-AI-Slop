p='skill/scripts/move_kit.py'; s=open(p,encoding='utf8').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
R('amount=.86, head=None):\n    """head = own tilt of the head in degrees (+ down): the eyes go to the target while the head stays lower or higher"""','amount=.86, head=None, eyes=None):\n    """head = own tilt of the head in degrees (+ down): the eyes go to the target while the head stays lower or higher.  eyes = (right, up) of the pupils in the picture, -3..3, when they must read clearly (down at a page)"""')
R('a.looks.append((t, target, dur, amount, head))','a.looks.append((t, target, dur, amount, head, eyes))')
R('for t0, tg, d, am, hd in s.looks:','eo = np.zeros(2); ew = 0.\n        for t0, tg, d, am, hd, es in s.looks:')
R('w = smooth((t - t0 + .1) / .2); ey +=','w = smooth((t - t0 + .1) / .2); eo += (np.array(es or (0., 0.), float) - eo) * w; ew += ((1. if es else 0.) - ew) * w; ey +=')
R('if look else (0., 0.)\n        f.head','if look else (0., 0.); s.gaze = (s.gaze[0] * (1 - ew) + eo[0], s.gaze[1] * (1 - ew) + eo[1])\n        f.head')
R('"deadpan": (0., .10','"hint": (0., .32, .45, .55, 0., 0., 0.), "deadpan": (0., .10'); R('BROW = {"laugh": "grin"','BROW = {"laugh": "grin", "hint": "smirk"')
compile(s,p,'exec'); open(p,'w',encoding='utf8',newline='\n').write(s)
q='ep1_moves.py'; s=open(q,encoding='utf8').read(); i=s.index('def clip1('); j=s.index('def clip8('); c=s[i:j]
for a,b in (('M.expr(leo, "flat")','M.expr(leo, "hint")'),('M.look(leo, path((v[0] + v[1]) / 2), amount=.50)','M.look(leo, path((v[0] + v[1]) / 2), amount=.50, eyes=(1.3, -2.9))'),('M.look(leo, (-8, -16), g0, .42, .40, head=13)','M.look(leo, "camera", g0, .42, .55, head=12)'),('M.look(leo, textbook, g1, .45, .55)','M.look(leo, textbook, g1, .45, .55, eyes=(1.6, -2.4))'),
 ('b - .10, .42, .50)','b - .10, .42, .50, eyes=(1.3, -2.9)); M.look(leo, path((v[1] + v[2]) / 2), 5.0, .42, .50)      # the last second is the approved still')): assert c.count(a)==1,a; c=c.replace(a,b)
s=s[:i]+c+s[j:]; compile(s,q,'exec'); open(q,'w',encoding='utf8',newline='\n').write(s); print('OK')
