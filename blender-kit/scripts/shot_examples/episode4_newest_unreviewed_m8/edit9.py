p="c8m.py"; s=open(p,encoding="utf-8").read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('os.environ.get("CLAP", 2.35))      # seconds: after line 9','os.environ.get("CLAP", 1.43))      # seconds: on "Five-star" in line 9 (line starts at c8a+0.7 = -0.3 here; the word comes 1.5 to 2.2 s later in the eight takes). ONE number: set it again when the take is chosen')
r('en("OPEN", .95)','en("OPEN", 1.9)'); r('PER = dict(clapper=.17, angry1=.21, angry3=.42)','PER = dict(clapper=.25, angry1=.292, angry3=.42)'); r('angry1=.05','angry1=.09')
r('en("C1X", -1.22)','en("C1X", -.95)'); r('en("C1R", 20)','en("C1R", 27)')
r('if i == 1 or i >= 57:','if i == 1 or i >= 34:')
compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
