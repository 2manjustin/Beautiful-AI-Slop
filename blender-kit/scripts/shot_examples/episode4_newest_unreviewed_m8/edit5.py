p="c8m.py"; s=open(p,encoding="utf-8").read()
a=s[s.index('print("chest", ['):s.index('; C4.hands_out(f); look(n, f); z["still"]')]
b='''print("chest", round(m.w, 2), round(m.px, 2), [A.arm(f, s, (en("SX", .46), -(m.fr + en("SY", .34) * m.L), m.sz - en("SZ", .46) * m.L), (0, -.12, 1), (0, -1, .1), (.9, .3, -.9), "flat") for s in "RL"], "hands into each other", len(tree([A.hand_obj(f, "L")]).overlap(tree([A.hand_obj(f, "R")]))))'''
s=s.replace(a,b); compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
