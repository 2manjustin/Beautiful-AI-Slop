p="c8m.py"; s=open(p,encoding="utf-8").read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('("b", .55)','("b", en("OPEN", .95))')
r('        for q, u in (("a", .78), ("b", 1.0)):','        A.zero(f); m = A.M(f); [A.arm(f, s, (m.px + .02 * m.L, -(m.fr + .22 * m.L), m.sz - .20 * m.L), (.1, -.25, 1), (0, 1, 0), (.9, .3, -.9)) for s in "RL"]; C4.hands_out(f); look(n, f); z["m"] = A.snap(f)      # fist at the shoulder: the arm goes up close to the body, not across Leo\n        for q, u in (("a", .78), ("b", 1.0)):')
r('w = seg(u, 0, .17)','w = seg(u, 0, .21 if n == "angry3" else .17)')
r('A.load(f, b if w >= 1 else A.blend(z["still"], b, inv3(w)))','A.load(f, b if w >= 1 else (A.blend(z["still"], z["m"], w / .55) if w < .55 else A.blend(z["m"], b, (w - .55) / .45)) if n == "angry3" else A.blend(z["still"], b, inv3(w)))')
r('angry3=.10)','angry3=.06)')
compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
