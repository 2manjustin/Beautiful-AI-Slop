exec(open("out/sw.py").read().split("for arms in")[0])
src=open("cast_ep4.py",encoding="utf-8").read()
def run(tag):
    last={}
    for u in np.linspace(0,2,41):
        C4.scoop(f,b,ch,u,check=False); A.upd(); toy=[A.Solid([o_]) for o_ in A.meshes(b)]; out=[]
        for s in "RL":
            c=A.hand_pts(f,s).mean(0); out.append((round(float(np.linalg.norm(c-last[s])),2) if s in last else 0, round(max(t_.depth(A.hand_pts(f,s))[0] for t_ in toy),3))); last[s]=c
        print("SW",tag,round(u,2),"step/toy R,L",out,"wrist z",round(float(last["R"][2]),2),"elbow",round(math.degrees(-f.elbows["R"].rotation_euler.x)),flush=True)
run("now")
