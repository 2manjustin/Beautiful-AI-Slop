s=open("cast_ep4.py",encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('GRAB, GOUT = .28, .72','GRAB, GOUT = .40, .90')
r('scream(b, 152, 80','scream(b, 168, 80')
r('go(hi + .34 * (1 - close), s)','go(hi + .52 * (1 - close), s)')
r('mouth=(.75, .25, -.3)))','mouth=(.70, -.35, -.7))); CF.MOODS.setdefault("satisfied", dict(base="flat", browup=1.5, mouth=(0, 0, .95))); CF.MOODS.setdefault("uhoh", dict(base="worried", eye="wide", browup=2., mouth=(0, -.35, -.45)))')
r('"disbelief": ("disbelief", 0)}','"disbelief": ("disbelief", 0), "satisfied": ("satisfied", 0), "uhoh": ("uhoh", 0)}')
r('lid = max(lid, .22) if ex == "serene" else lid;','lid = max(lid, .22) if ex == "serene" else max(lid, .30) if ex == "satisfied" else lid; gaze = (2.6, 0) if ex == "uhoh" and tuple(gaze) == (0, 0) else gaze;')
open("cast_ep4.py","w",encoding="utf-8").write(s)
t=open("test2.py",encoding="utf-8").read(); a='("flat", "disbelief", "for_yale", "serene", "twitch")'; assert a in t
t=t.replace(a,'("disbelief", "for_yale", "satisfied", "uhoh", "flat")'); open("test2.py","w",encoding="utf-8").write(t)
