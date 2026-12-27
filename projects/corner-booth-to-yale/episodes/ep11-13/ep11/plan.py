import sys,os,json;sys.path.insert(0,"/tmp/st/scripts/lib");import manifest as M;E=M.Episode("ep11")
I={int(k[:2]):k for k in E.lines}
FPS=E.fps
PUNCH=dict(b1=("midnight",1.35,(0,0,0)),g1=("into",1.4,(0,0,.3)),h3=("Eleven",1.35,(0,0,0)),i1=("Wait",1.3,(0,0,.7)),i2=("STILL",1.35,(0,0,0)))   # long shots: at this word the camera jumps closer
KIN=dict(a2=([(.02,12)],[(.45,.08)]),b3=([(.02,12)],[]),c1=([("slap",8)],[]),d1=([("clack",8)],[("clack",.13)]),e1=([],[("yank",.14)]),e2=([(.02,8)],[]),e3=([],[(.45,.13)]),f3=([("grab",10)],[(.75,.12)]),g3=([("rip",10)],[]),h1=([("plug",10)],[]),h3=([("submit",12)],[("submit",.13)]),i1=([],[("green",.13)]),i3=([(.12,12)],[]),i4=([],[(.9,.13)]))      # per shot: impacts (when, px of shake), fast zooms (when, how much). "when" = second of the shot, a beat of the shot, or (beat, + s)
def when(b,x): return x if isinstance(x,(int,float)) else b[x] if isinstance(x,str) else b[x[0]]+x[1]
W=json.load(open(os.path.dirname(os.path.abspath(__file__))+"/words11.json"))
def info(s):
    c=E.shot[s]; n=10 if s=="i2" else "abcdefghi".index(s[0])+1; o=E.lines[I[n]]["start"]-c["start"]; b=dict(c["beats"])
    if s in PUNCH:
        w,z,a=PUNCH[s]; t=o+next(x[1] for x in W["11%02d"%n]["words"] if x[0]==w); b.update(punch=(round(t*FPS)-.5)/FPS,zoom=z,aim=a)
    if s in KIN: b.update(hits=[(when(b,x),px) for x,px in KIN[s][0]],snaps=[(when(b,x),k) for x,k in KIN[s][1]])
    return c["frames"],o,b
if __name__=="__main__":
    for s in sys.argv[1:] or [x["id"] for x in E.shots if x["id"]!="end"]: n,o,_=info(s); print(f"{s}:{n}:{o:.3f}")
