"""pair3.py OUT "clip:frame:mood" ... : approved | new, side by side per clip"""
import sys, os; import post3; from PIL import Image
F="C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/E3/final_motion"; sys.path.append(F[:-15]+"E2"); import grade_a
L=[]; os.makedirs("tmp3",exist_ok=True)
for q in sys.argv[2:]:
    c,f,m=q.split(":"); f=int(f); a=f"e3ap/{c}/still/{f:04d}.png"; o=f"tmp3/ap_{c}.png"
    if os.path.exists(a): grade_a.grade(a,o)
    else: o=f"{F}/{c}/{f:04d}.png"
    n=f"tmp3/n_{c}.png"; post3.grade(f"e3/{c}/still/{f:04d}.png",n,m); L+=[o,n]
W=Image.new("RGB",(len(L)*486,853)); [W.paste(Image.open(p).convert("RGB").resize((480,853),1),(i*486,0)) for i,p in enumerate(L)]; W.save(sys.argv[1],quality=93)
