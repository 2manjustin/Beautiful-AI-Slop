import sys; sys.argv=["stage.py","room9"]; exec(open("stage.py",encoding="utf8").read().split("def run(w):")[0].replace("os.path.abspath(__file__)","os.path.abspath('stage.py')"))
import time
start((1080,1920)); PL.night_windows(); S=SK.restaurant(mood="evening",focus="booth4_leo"); MK=S["marks"]; TB=S["tables"]
G=PL.full_room(S,C4,A); leo=C4.CK.make("leo"); A.place(leo,dict(MK["booth4_leo"],rot=-8),table=TB["hero"]["obj"]); A.pose(leo,"arms_on_table",table=TB["hero"]["obj"],wide=.55); PL.room_clear(S); A.look_at(leo,V(*PL.FULL["room"]["eye"]),.8,body_=0)
W={}
for t in (-1,.41,1.6,2.3,2.45,2.6,2.75,2.9,3.05,3.2,3.35,3.5):
    PL.guests_at(G,t); A.upd(); B,n=PL.bodies(G,[("LEO",leo),("highchair",G["chair"])])
    for d,a,pa,b,pb in B:
        if "kleg" in pa or "shoe" in pa: continue
        if d>W.get((a,b),(0,))[0]: W[a,b]=(d,pa,pb,t)
    print("T",t,n,flush=True)
for k,v in sorted(W.items(),key=lambda q:-q[1][0]): print("W",k,v,flush=True)
