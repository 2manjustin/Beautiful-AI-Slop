exec(open("out/sw2.py",encoding="utf-8").read().split("for n,x,y,r in ((")[0])
def cl(f): # which part, how deep in fur
    return {(o.name.split("_",1)[1],k):round(v.depth(A._co(o)[0])[0],3) for o in A.meshes(f) for k,v in fur.items() if v.depth(A._co(o)[0])[0]>.004}
for n,xs,ys,rs in (("angry1",(-2.1,-2.3,-2.5),(-2.4,-2.7),(35,)),("angry3",(2.85,3.0),(-.6,-.3,0.),(-35,-55)),("angry2",(3.1,3.3),(-2.3,-2.7),(-35,))):
    f=C4.make(n)
    for x,y,r in itertools.product(xs,ys,rs): A.place(f,dict(pos=(x,y),rot=r)); [A.hang(f,A.M(f),s) for s in "RL"]; print("SW",n,x,y,r,cl(f),flush=True)
ch=C4.highchair((8,0,0),-58,"HX"); b=C4.baby("BX"); f=fam("TEEN")
for u in (.8,1.,1.5): C4.scoop(f,b,ch,u,check=False); A.upd(); print("SW toy",u,{(o.name,s,k):round(A.Solid([o]).depth(q)[0],3) for o in A.meshes(b) for s in "RL" for k,q in (("hand",A.hand_pts(f,s)),("arm",A._co(A.arm_mesh(f,s))[0])) if A.Solid([o]).depth(q)[0]>.004})
