s=open("cast_ep4.py",encoding="utf-8").read(); a='Vector((0, 0, 1.0 * (1 - sm(t / .8))))'; assert s.count(a)==1
s=s.replace(a,'(n * .85 + Vector((0, 0, .60))) * (1 - sm(t / .8))'); open("cast_ep4.py","w",encoding="utf-8").write(s)
t=open("stage2.py",encoding="utf-8").read()
def r(a,b):
    global t
    assert t.count(a)==1,a; t=t.replace(a,b)
r('("angry1", -2.15, -3.1, 24, "shouting"), ("angry2", 3.0, -2.75, -32, "shouting"), ("angry3", 3.2, -.75, -40, "angry")','("angry1", -1.35, -3.7, 14, "shouting"), ("angry2", 2.95, -2.4, -26, "shouting"), ("angry3", -2.55, -2.2, 24, "angry")')
r('A.look_at(f, hd(f0) + V(0, -3.5, 0), body_=0); ','')
r('V(.45, -13.6, 6.0), V(.5, .3, 2.95), 29','V(.3, -13.9, 5.6), V(.3, .0, 2.9), 30')
open("stage2.py","w",encoding="utf-8").write(t)
