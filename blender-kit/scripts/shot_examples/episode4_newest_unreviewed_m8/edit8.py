p="c8m.py"; s=open(p,encoding="utf-8").read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('en("SY", .24)','en("SY", .40)'); r('en("SZ", .24)','en("SZ", .34)')
r('look(n, f); z["still"] = A.snap(f); print("chest"','look(n, f); z["m"] = A.snap(f); print("chest"')
r('frozen in shock, both hands upright before the chest, as close as they fit side by side; from there they fly up without crossing Leo','on the way up the fists pass close before the chest, so that no arm crosses Leo')
r('A.load(f, b if w >= 1 else A.blend(z["still"], b, inv3(w)))','A.load(f, b if w >= 1 else (A.blend(z["still"], z["m"], w / .45) if w < .45 else A.blend(z["m"], b, (w - .45) / .55)) if n == "angry3" else A.blend(z["still"], b, inv3(w)))')
compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
