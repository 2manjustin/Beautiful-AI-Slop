import sys,os,json;sys.path.insert(0,"/tmp/st2/scripts/lib");import manifest as M;E=M.Episode("ep12")
I={int(k[:2]):k for k in E.lines}
FPS=E.fps
PUNCH=dict(b1=("due",1.22,(.05,0,.1)),c1=("Genius",1.35,(0,0,.5)),c2=("to",1.4,(0,0,1.3)),g1=("the",1.15,(.3,0,.1)),i2=("under",1.10,(0,0,.1)))   # long shots: at this word the camera jumps closer
KIN=dict(a2=([("hit",12)],[]),b3=([("throw",12)],[]),c2=([("splash",12)],[]),d1=([(("drop",.12),12)],[(("drop",.2),.14)]),e2=([],[(1.1,.13)]),f1=([],[(1.2,.12)]),f3=([("stop",12)],[(("stop",.12),.14)]),i1=([(.02,12),(("pass",.45),12)],[]),i2=([("shove",12)],[("shove",.13)]))      # per shot: impacts (when, px of shake), fast zooms (when, how much). "when" = second of the shot, a beat of the shot, or (beat, + s)
def when(b,x): return x if isinstance(x,(int,float)) else b[x] if isinstance(x,str) else b[x[0]]+x[1]
W=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/words11.json"))
def info(s):
    c=E.shot[s]; n="abcdefghi".index(s[0])+1; o=E.lines[I[n]]["start"]-c["start"]; b=dict(c["beats"])
    if s in PUNCH:
        w,z,a=PUNCH[s]; t=o+next(x[1] for x in W["12%02d"%n]["words"] if x[0]==w); b.update(punch=(round(t*FPS)-.5)/FPS,zoom=z,aim=a)
    if s in KIN: b.update(hits=[(when(b,x),px) for x,px in KIN[s][0]],snaps=[(when(b,x),k) for x,k in KIN[s][1]])
    return c["frames"],o,b
if __name__=="__main__":
    for s in sys.argv[1:] or [x["id"] for x in E.shots if x["id"]!="end"]: n,o,_=info(s); print(f"{s}:{n}:{o:.3f}")
