# fin.py SHOT f1 f2 f3 : sheet of all graded frames, 3 full frames, numbers
import sys,os
from PIL import Image,ImageDraw,ImageChops,ImageStat
import numpy as np
s=sys.argv[1];O='D:/AI slop for claude/render_work/review3/e3/';G=f'finals/{s}/graded/';R=f'finals/{s}/final_raw/'
F=sorted(int(x[:4]) for x in os.listdir(G) if x[:4].isdigit());c=14
im=Image.new('RGB',(c*136,((len(F)+c-1)//c)*242));g=ImageDraw.Draw(im);S=[];W=[]
for i,f in enumerate(F):
    a=Image.open(f'{G}{f:04d}.png').convert('RGB');S.append(a.resize((134,240),3));W.append(100*(np.asarray(a).min(2)>=250).mean())
    im.paste(S[-1],((i%c)*136,(i//c)*242));g.text(((i%c)*136+3,(i//c)*242+2),str(f),fill='yellow')
im.save(O+s+'_g.jpg',quality=92)
m=[sum(ImageStat.Stat(x).mean)/3 for x in S];d=[sum(ImageStat.Stat(ImageChops.difference(S[i],S[i+1])).mean)/3 for i in range(len(S)-1)]
print(s,len(F),'white max %.2f'%max(W),'brightness steps',sorted([(round(abs(m[i+1]-m[i]),2),F[i+1]) for i in range(len(S)-1)])[-4:],'changes',sorted([(round(v,2),F[i+1]) for i,v in enumerate(d)])[-6:])
im=Image.new('RGB',(1890,1120));g=ImageDraw.Draw(im)
for i,f in enumerate(map(int,sys.argv[2:5])): im.paste(Image.open(f'{G}{f:04d}.png').convert('RGB').resize((628,1116),3),(i*630,0));g.text((i*630+4,3),str(f),fill='yellow')
im.save(O+s+'_f.jpg',quality=93)
