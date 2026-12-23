import sys, itertools; sys.argv=["x","clip9"]; H="C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E4/cast/stage2.py"
exec(open("stage2.py",encoding="utf-8").read().split('if w == "clip2":\n')[0].replace("__file__","H"))
print("SW marks",{k:v for k,v in MK.items() if "booth4" in k})
F_=lambda keys:[o for o in bpy.data.objects if o.type=="MESH" and not o.hide_render and o.name.startswith(keys)]
fur={k:A.Solid(F_((k,))) for k in ("hero_","table_hero","chair_4","table_table4","laid_table4") if F_((k,))}
ALL=lambda g:np.concatenate([A._co(o)[0] for o in A.meshes(g)])
dep=lambda P:{k:round(v.depth(P)[0],3) for k,v in fur.items() if v.depth(P)[0]>.004}
for n,x,y,r in (("angry1",-2.1,-2.35,30),("angry1",-1.9,-2.5,40),("angry2",3.0,-1.95,-35),("angry2",2.75,-2.1,-45),("angry3",2.75,.35,-35),("angry3",2.75,.2,-50),("angry3",2.7,-.1,-35)):
    f=C4.make(n,) if n not in heads else heads[n]; heads[n]=f; A.place(f,dict(pos=(x,y),rot=r)); [A.hang(f,A.M(f),s) for s in "RL"]; print("SW",n,x,y,r,dep(ALL(f)),flush=True)
f=fam("TEEN"); bk=C4.physics_book("PHYS",s=.8); g=fam("GRANDPA"); cup=K.get("cup",id="CUP9",s=.8); z=A.table_z(T)
for dx,lr in ((0,8),(-.25,4)):
    p=dict(MK["booth4_leo"]); p["pos"]=(p["pos"][0]+dx,*p["pos"][1:]); p["rot"]=lr; A.place(f,p,table=T); C4.study(f,bk,T); LS=A.Solid(A.meshes(f))
    for x,y,r,re in itertools.product((2.75,2.95,3.1),(.2,.55,.9),(-50,-62),(1.85,2.0)):
        A.place(g,dict(pos=(x,y),rot=r),table=T); q=g.root.matrix_world@V(0,-re,0)
        if not(q.x<1.38 and q.y>-1.2): continue
        cup.location=(q.x,q.y,z+.002); h=C4.tea_slide(g,cup,T,tuple(cup.location),1.,None,lean=8,rest=False); C4.nod(g,.4); G=ALL(g); print("SW",dx,lr,x,y,r,re,"cup",round(q.x,2),round(q.y,2),h,"gap",round(LS.gap(G),3),"d",round(LS.depth(G)[0],3),dep(G),"cupbook",round(A.Solid(A.meshes(bk)).gap(np.concatenate([A._co(o)[0] for o in A.meshes(cup)])),2),flush=True)
