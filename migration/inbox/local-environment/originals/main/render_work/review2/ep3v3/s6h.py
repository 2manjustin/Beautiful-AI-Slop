exec(open('D:/AI slop for claude/render_work/review2/ep3v3/cuffs.py').read().split("print(open")[0])
import os
print(open(R+'s6/h/built.json').read()[:120]); B=sorted(os.listdir(R+'s6/h/big')); print(B)
def dd(a,b,f):
    s=ImageStat.Stat(ImageChops.difference(op(a,f),op(b,f))); return f,round(sum(s.mean)/3,2),max(e[1] for e in s.extrema)
print('b',[dd('s6/b','s6/h',f) for f in (1,8,17)]);print('c',[dd('s6/c','s6/h',f) for f in range(16,21)]); print('e',[dd('s6/e','s6/h',f) for f in list(range(38,47))+[55,65,74]])
print([(f,round(sum(ImageStat.Stat(ImageChops.difference(op('s6/h',f),op('s6/h',f+1))).mean)/3,1)) for f in range(12,48)])
sheet('h_full.png',[('s6/h',f) for f in range(17,42)],(0,280,300,600),230,9)
ims=[Image.open(R+'s6/h/big/'+b).convert('RGB') for b in B if b.endswith(('png','jpg'))]
print(ims[0].size)
c=[i.crop((300,780,760,1240)).resize((400,400)) for i in ims if i.size==(1080,1920)]
if c:
    S=Image.new('RGB',(5*400,-(-len(c)//5)*400))
    for i,x in enumerate(c): S.paste(x,(i%5*400,i//5*400))
    S.save(O+'h_big.png')
