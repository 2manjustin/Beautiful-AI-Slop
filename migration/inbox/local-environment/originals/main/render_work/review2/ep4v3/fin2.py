from PIL import Image
import os
F='D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/'; O='D:/AI slop for claude/render_work/review2/ep4v3/'
S=Image.new('RGB',(2160,960)); 
for i,(s,f) in enumerate((('h3b',13),('h3b',42),('h3c',15),('h3c',21))):
    p=f'{F}{s}/final_raw/{f:04d}.png'; print(s,f,os.path.exists(p))
    if os.path.exists(p): S.paste(Image.open(p).convert('RGB').resize((540,960)),(i*540,0))
S.save(O+'F_h3.png')
T=Image.new('RGB',(2000,500))
for i,f in enumerate((1,15,28,49)): T.paste(Image.open(f'{F}h2/graded/{f:04d}.png').convert('RGB').crop((600,880,960,1240)).resize((500,500)),(i*500,0))
T.save(O+'h2cuff.png')
