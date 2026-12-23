import re
p="c8m.py"; s=open(p,encoding="utf-8").read()
i=s.index('        A.zero(f); m = A.M(f); [A.arm(f, s, (m.px + .02'); j=s.index('        for q, u in (("a", .78)'); 
s=s[:i]+'''        A.zero(f); m = A.M(f); print("chest", [A.arm(f, s, (en("SX", .42) * m.w, -(m.fr + en("SY", .30) * m.L), m.sz - en("SZ", .42) * m.L), (-.25, -.15, 1), (0, -1, .1), (.9, .3, -.9)) for s in "RL"]); C4.hands_out(f); look(n, f); z["still"] = A.snap(f)      # frozen in shock, both hands at the chest; from there they fly up without crossing Leo
'''+s[j:]
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('(A.blend(z["still"], z["m"], w / .55) if w < .55 else A.blend(z["m"], b, (w - .55) / .45)) if n == "angry3" else A.blend(z["still"], b, inv3(w))','A.blend(z["still"], b, inv3(w))')
compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
