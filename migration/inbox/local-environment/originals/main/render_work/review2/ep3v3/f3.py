from PIL import Image, ImageDraw
O='D:/AI slop for claude/render_work/review2/ep3v3/film/'
def sh(n,fs,cols,w=205):
    h=int(w*480/270); S=Image.new('RGB',(cols*w,-(-len(fs)//cols)*h))
    for i,f in enumerate(fs):
        a=Image.open(f'{O}{f:04d}.png').convert('RGB').resize((w,h)); ImageDraw.Draw(a).text((3,2),str(f),fill='yellow'); S.paste(a,(i%cols*w,i//cols*h))
    S.save(O+'../'+n)
a=list(range(1,984,12))
sh('F3a.png',a[:40],10); sh('F3b.png',a[40:],11)
c=[49,102,140,190,239,344,445,527,601,709,754,790,833,953]
sh('F3cut.png',[x for k in c for x in (k-1,k)]+[983,1],10)
