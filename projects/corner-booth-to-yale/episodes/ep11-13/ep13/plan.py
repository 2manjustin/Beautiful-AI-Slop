import sys,os,json;sys.path.insert(0,"/tmp/st2/scripts/lib");import manifest as M;E=M.Episode("ep13")
I={int(k[:2]):k for k in E.lines}
FPS=E.fps
PUNCH=dict(c2=("in",1.14,(0,0,0)),e2=("dumpling",1.28,(0,0,.1)),f2=("cash",1.3,(0,0,0)))   # long shots: at this word the camera jumps closer
KIN=dict(a2=([(.30,12)],[(.30,.14)]),c2=([("bury",8)],[]),e1=([(.02,8)],[(.35,.13)]),f1=([(.55,12)],[]),f2=([("miss",10)],[]),g1=([("tuck",12)],[("point",.13)]),h2=([],[(.6,.10)]),i1=([("rip",10)],[("rip",.14)]),i3=([],[("give",.10)]),i4=([],[(.35,.14)]))      # per shot: impacts (when, px of shake), fast zooms (when, how much). "when" = second of the shot, a beat of the shot, or (beat, + s)
def when(b,x): return x if isinstance(x,(int,float)) else b[x] if isinstance(x,str) else b[x[0]]+x[1]
W=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/words11.json"))
def info(s):
    c=E.shot[s]; n=10 if s=="i4" else "abcdefghi".index(s[0])+1; o=E.lines[I[n]]["start"]-c["start"]; b=dict(c["beats"])
    if s in PUNCH:
        w,z,a=PUNCH[s]; t=o+next(x[1] for x in W["13%02d"%n]["words"] if x[0]==w); b.update(punch=(round(t*FPS)-.5)/FPS,zoom=z,aim=a)
    if s in KIN: b.update(hits=[(when(b,x),px) for x,px in KIN[s][0]],snaps=[(when(b,x),k) for x,k in KIN[s][1]])
    return c["frames"],o,b
if __name__=="__main__":
    for s in sys.argv[1:] or [x["id"] for x in E.shots if x["id"]!="end"]: n,o,_=info(s); print(f"{s}:{n}:{o:.3f}")
