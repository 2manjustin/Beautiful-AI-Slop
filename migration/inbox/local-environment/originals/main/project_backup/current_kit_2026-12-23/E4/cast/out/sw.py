import sys; sys.argv=["x","none"]; exec(open("test2.py",encoding="utf-8").read().split('if kind == "chairtop"')[0].replace("__file__","'C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E4/cast/test2.py'"))
cam,tgt=start((100,100)); ch=C4.highchair(); b=C4.baby(); f=fam("TEEN"); o=C4.scream
for arms in (152,168):
    C4.scream=lambda b_,u=0,l=None,a=arms: o(b_,a,l)
    for g in (.28,.34,.40):
        for go in (.72,.9,1.05):
            C4.GRAB,C4.GOUT=g,go; R=[C4.scoop(f,b,ch,u) for u in (.8,1.,1.2,1.5,1.8,2.)]; print("SW",arms,g,go,"toy",max(r["in_toy"] for r in R),"clear",min(r["clear"] for r in R),"chair",max(r["arms_chair"] for r in R),"gap",max(r["toy_gap"] for r in R[1:]))
