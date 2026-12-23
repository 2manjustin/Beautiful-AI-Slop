from PIL import Image, ImageDraw, ImageChops, ImageStat
R='D:/AI slop for claude/render_work/swarm/look4/E3_v3/'; O='D:/AI slop for claude/render_work/review2/ep3v3/'
op=lambda s,f: Image.open(f'{R}{s}/motion/{f:04d}.png').convert('RGB')
def sheet(name, frames, box, w, cols):
    ims=[]
    for s,f in frames:
        im=op(s,f).crop(box); im=im.resize((w,int(w*im.height/im.width)),Image.LANCZOS)
        ImageDraw.Draw(im).text((3,2),f'{s} {f}',fill='yellow'); ims.append(im)
    h=ims[0].height; S=Image.new('RGB',(cols*w,-(-len(ims)//cols)*h))
    for i,im in enumerate(ims): S.paste(im,(i%cols*w,i//cols*h))
    S.save(O+name)
print(open(R+'s2/f/built.json').read()[:200])
for f in range(1,16):
    s=ImageStat.Stat(ImageChops.difference(op('s2/d',f),op('s2/f',f))); print(f,round(sum(s.mean)/3,3),max(e[1] for e in s.extrema),end=' | ')
sheet('c_s2f.png',[('s2/f',f) for f in range(11,39)],(0,390,150,540),290,7)
sheet('c_s2f_all.png',[('s2/f',f) for f in range(10,38,2)],(0,0,432,768),290,7)
sheet('c_s7.png',[('s7/d',f) for f in (1,5,9,13,17,21,25,30,35,40)]+[('s7/e',f) for f in (41,46,52,58,64,70,76,82)]+[('s7/d',f) for f in (83,95,108)],(270,460,432,640),290,7)
sheet('c_s6r.png',[('s6/c',f) for f in range(22,38)],(130,320,290,470),290,7)
