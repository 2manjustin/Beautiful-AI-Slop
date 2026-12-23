exec(open('D:/AI slop for claude/render_work/review2/ep4v3/sh.py').read())
import os
sheet('h3c_all.png',[('h3c_r2',f) for f in range(1,41,2)],None,200,10)
sheet('h1_all.png',[('h1_r3',f) for f in range(2,44,2)],(0,300,432,640),200,10)
d=R+'finals/h2/final_raw/'; n=sorted(os.listdir(d)); print(len(n),n[:40])
