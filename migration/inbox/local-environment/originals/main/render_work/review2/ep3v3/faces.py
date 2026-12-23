from PIL import Image, ImageDraw
import os
R='D:/AI slop for claude/render_work/swarm/look4/E3_v3/'; O='D:/AI slop for claude/render_work/review2/ep3v3/'
def sheet(name, frames, box, w, cols):
    ims=[]
    for s,f in frames:
        p=f'{R}{s}/motion/{f:04d}.png'
        if os.path.exists(p):
            im=Image.open(p).convert('RGB').crop(box); im=im.resize((w,int(w*im.height/im.width)))
            ImageDraw.Draw(im).text((3,2),str(f),fill='yellow'); ims.append(im)
    h=ims[0].height; S=Image.new('RGB',(cols*w,-(-len(ims)//cols)*h))
    for i,im in enumerate(ims): S.paste(im,(i%cols*w,i//cols*h))
    S.save(O+name); print(name,len(ims),S.size)
r=lambda s,a,b:[(s,f) for f in range(a,b+1)]
sheet('fa_s4.png',r('s4/d',1,105),(140,420,330,590),140,15)
sheet('fa_s5a.png',r('s5a/a',1,101),(70,350,410,490),260,8)
sheet('fa_s5b.png',r('s5b/c',1,59)+r('s5b/d',60,82),(170,240,370,440),160,13)
sheet('fa_s6.png',r('s6/b',1,17)+r('s6/c',18,37),(0,310,220,500),230,9)
sheet('fa_s7.png',r('s7/d',1,40)+r('s7/e',41,82)+r('s7/d',83,108),(130,290,310,510),130,16)
sheet('fa_s1.png',r('s1/e',1,5)+r('s1/d',6,48),(120,250,330,490),170,12)
