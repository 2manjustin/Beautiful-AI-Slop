import sys
from PIL import Image, ImageDraw, ImageChops, ImageStat
F='D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/'; O='D:/AI slop for claude/render_work/review2/ep4v3/'
s=sys.argv[1]; n=int(sys.argv[2]); big=[int(x) for x in sys.argv[3].split(',')]
G=lambda f:Image.open(f'{F}{s}/graded/{f:04d}.png').convert('RGB')
W=lambda f:Image.open(f'{F}{s}/final_raw/{f:04d}.png').convert('RGB')
fs=list(range(1,n+1))
while len(fs)>40: fs=fs[::2]
S=Image.new('RGB',(10*205,-(-len(fs)//10)*365)); p=None; J=[]; B=[]
def white(i):
    r,g,b=i.split(); m=ImageChops.darker(ImageChops.darker(r,g),b).histogram(); return round(100*sum(m[245:])/(i.width*i.height),2)
for f in range(1,n+1):
    g=G(f); a=g.resize((205,365)); B.append((white(W(f).resize((270,480))),white(g.resize((270,480)))))
    if p: J.append(round(sum(ImageStat.Stat(ImageChops.difference(a,p)).mean)/3,1))
    p=a
    if f in fs:
        i=fs.index(f); a=a.copy(); ImageDraw.Draw(a).text((3,2),str(f),fill='yellow'); S.paste(a,(i%10*205,i//10*365))
S.save(O+f'G_{s}.png'); print(J); print('burnt raw max',max(b[0] for b in B),'graded max',max(b[1] for b in B))
T=Image.new('RGB',(len(big)*520,924))
for i,f in enumerate(big): T.paste(G(f).resize((520,924)),(i*520,0))
T.save(O+f'G_{s}_big.png')
