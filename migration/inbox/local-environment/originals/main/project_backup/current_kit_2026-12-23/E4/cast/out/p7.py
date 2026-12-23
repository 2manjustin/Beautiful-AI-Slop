def ed(fn,L):
    s=open(fn,encoding="utf-8").read()
    for a,b in L: assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
    open(fn,"w",encoding="utf-8").write(s)
ed("cast_ep4.py",[('(m.px + .40 * m.L, -(m.fr + .58 * m.L), m.sz * 1.02), (.40, -1, .30)','(m.px + .42 * m.L, -(m.fr + .42 * m.L), m.sz + .52 * m.L), (.40, -1, .75)'),('tilt=32, hide=.10','tilt=38, hide=-.14'),('#D4A68C','#D1A389')])
ed("stage2.py",[('c = (V(5.5, -7.6, 3.9), V(8.0, .7, 2.85), 36)','c = (V(4.0, -7.0, 3.9), V(8.0, .7, 2.85), 36)'),('("angry1", -1.55, -3.7','("angry1", -1.75, -3.7'),('V(.4, -13.9, 5.6), V(.4, .0, 2.9), 28','V(.3, -13.9, 5.6), V(.3, .0, 2.9), 28')])
