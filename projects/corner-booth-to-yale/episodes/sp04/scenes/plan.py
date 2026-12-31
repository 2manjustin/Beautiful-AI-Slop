import sys,os,json;sys.path.insert(0,"/tmp/st2/scripts/lib");import manifest as M;E=M.Episode("ep54")
I={int(k[:2]):k for k in E.lines}
FPS=E.fps
N=dict(a1=1,a2=1,b1=2,b2=2,c1=3,d1=4,d2=4,e1=5,f1=6,g1=7,g2=7,h1=8,h2=8,i1=9,i2=9,j1=10,j2=10,k1=11,l1=12,l2=12,l3=12,m1=13,m2=14,m3=14)
PUNCH={}
KIN=dict(a2=([(.02,10)],[(.30,.12)]),c1=([(.02,8)],[]),d1=([],[("no",.16)]),e1=([],[]),f1=([],[(.45,.12)]),h2=([],[(.10,.12)]),j1=([(.02,12)],[(.12,.16)]),j2=([("grab",14)],[]),l1=([(.08,10)],[]),l2=([("plate",6)],[]),m3=([("no",6)],[]))
def when(b,x): return x if isinstance(x,(int,float)) else b[x] if isinstance(x,str) else b[x[0]]+x[1]
W=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/words11.json"))
def info(s):
    c=E.shot[s]; n=N[s]; o=E.lines[I[n]]["start"]-c["start"]; b=dict(c["beats"])
    if s in PUNCH:
        w,z,a=PUNCH[s]; t=o+next(x[1] for x in W["54%02d"%n]["words"] if x[0]==w); b.update(punch=(round(t*FPS)-.5)/FPS,zoom=z,aim=a)
    if s in KIN: b.update(hits=[(when(b,x),px) for x,px in KIN[s][0]],snaps=[(when(b,x),k) for x,k in KIN[s][1]])
    return c["frames"],o,b
if __name__=="__main__":
    for s in sys.argv[1:] or [x["id"] for x in E.shots if x["id"]!="end"]: n,o,_=info(s); print(f"{s}:{n}:{o:.3f}")
