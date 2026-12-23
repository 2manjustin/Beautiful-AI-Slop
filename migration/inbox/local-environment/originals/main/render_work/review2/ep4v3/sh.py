from PIL import Image, ImageDraw
R='D:/AI slop for claude/render_work/swarm/look4/E4_v3/'; O='D:/AI slop for claude/render_work/review2/ep4v3/'
op=lambda s,f: Image.open(f'{R}{s}/motion/{f:04d}.png').convert('RGB')
def sheet(name, frames, box, w, cols):
    ims=[]
    for s,f in frames:
        im=op(s,f)
        if box: im=im.crop(box)
        im=im.resize((w,int(w*im.height/im.width)),Image.LANCZOS)
        ImageDraw.Draw(im).text((3,2),str(f),fill='yellow'); ims.append(im)
    h=ims[0].height; S=Image.new('RGB',(cols*w,-(-len(ims)//cols)*h))
    for i,im in enumerate(ims): S.paste(im,(i%cols*w,i//cols*h))
    S.save(O+name)
def jumps(s,n):
    from PIL import ImageChops, ImageStat
    p=None;o=[]
    for f in range(1,n+1):
        i=op(s,f)
        if p: o.append(round(sum(ImageStat.Stat(ImageChops.difference(i,p)).mean)/3,1))
        p=i
    print(s,o)
