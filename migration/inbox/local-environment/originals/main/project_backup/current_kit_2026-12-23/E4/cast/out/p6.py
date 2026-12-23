s=open("stage2.py",encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('("angry2", 3.15, -2.4, -26','("angry2", 3.55, -2.4, -28'); r('2.6), stretch=.72)','2.6), stretch=.86)'); r('V(.3, -13.9, 5.6), V(.3, .0, 2.9), 30','V(.4, -13.9, 5.6), V(.4, .0, 2.9), 28'); r('c = (V(3.4, -6.6, 5.0), V(8.1, .7, 2.9), 36)','c = (V(5.5, -7.6, 3.9), V(8.0, .7, 2.85), 36)')
open("stage2.py","w",encoding="utf-8").write(s)
