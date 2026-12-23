from PIL import Image, ImageDraw, ImageChops, ImageStat
import os
F='D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/'; O='D:/AI slop for claude/render_work/review2/ep4v3/'
G=lambda f:Image.open(f'{F}h2/graded/{f:04d}.png').convert('RGB')
W=lambda f:Image.open(f'{F}h2/final_raw/{f:04d}.png').convert('RGB')
print(len(os.listdir(F+'h2/graded')),G(1).size)
fs=list(range(1,54,3)); S=Image.new('RGB',(9*230,2*409)); p=None; J=[]
for f in range(1,54):
    a=G(f).resize((270,480))
    if p: J.append(round(sum(ImageStat.Stat(ImageChops.difference(a,p)).mean)/3,1))
    p=a
    if f in fs:
        i=fs.index(f); t=a.resize((230,409)); ImageDraw.Draw(t).text((3,2),str(f),fill='yellow'); S.paste(t,(i%9*230,i//9*409))
print(J); S.save(O+'h2g.png')
def burnt(i): 
    h=i.resize((540,960)).convert('RGB'); r,g,b=h.split(); m=ImageChops.darker(ImageChops.darker(r,g),b).histogram(); M=ImageChops.lighter(ImageChops.lighter(r,g),b).histogram(); n=540*960; return round(100*sum(m[250:])/n,2),round(100*sum(M[253:])/n,2)
print([(f,'raw',burnt(W(f)),'graded',burnt(G(f))) for f in (1,20,29,30,45,53)])
b=[G(f).resize((520,924)) for f in (1,18,36,53)]
T=Image.new('RGB',(2080,924)); [T.paste(x,(i*520,0)) for i,x in enumerate(b)]; T.save(O+'h2big.png')
