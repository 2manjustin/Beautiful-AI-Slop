import os
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
T=os.path.dirname(os.path.abspath(__file__)); O="C:/Users/<user>/OneDrive/Desktop/AI slop for claude/samples/thumbnails"; os.makedirs(O,exist_ok=True)
F="C:/Windows/Fonts/impact.ttf"; W,H=1080,1920; YEL=(255,214,40); WH=(255,255,255); INK=(16,14,30)
J=[("ep1","ep1_src.png",(.05,.07,.9),"EPISODE 1",[("AP CALC",WH),("VS. DINNER RUSH",YEL)],"bottom",-2),
   ("ep2","ep2.png",None,"EPISODE 2",[("“SO… YOU'RE NOT",WH),("DOING THE DISHES?”",YEL)],"bottom",-2),
   ("ep3","ep3.png",None,"EPISODE 3",[("I AM THE",WH),("CRAB RANGOON",YEL)],"top",-2),
   ("ep4","ep4.png",None,"EPISODE 4",[("WHO BROUGHT",WH),("THE BABY?!",YEL)],"bottom",-2)]
def fit(t,w,m):
    s=m
    while ImageFont.truetype(F,s).getlength(t)>w: s-=2
    return ImageFont.truetype(F,s)
grid=[]
for n,src,crop,tag,lines,where,rot in J:
    im=Image.open(f"{T}/{src}").convert("RGB")
    if crop: x,y,w=crop; im=im.crop((int(x*W),int(y*H),int((x+w)*W),int((y+w)*H)))
    im=im.resize((W,H),Image.LANCZOS); im=ImageEnhance.Color(im).enhance(1.14); im=ImageEnhance.Contrast(im).enhance(1.07); im=ImageEnhance.Brightness(im).enhance(1.06)
    if n=="ep3":      # lift the shaded face, soft oval
        m=Image.new("L",(W,H)); ImageDraw.Draw(m).ellipse((300,930,770,1230),fill=255); m=m.filter(ImageFilter.GaussianBlur(70)); im=Image.composite(ImageEnhance.Brightness(im).enhance(1.42),im,m)
    fs=[fit(t,940,230 if where!="top" else 176) for t,_ in lines]; hs=[f.getbbox("H")[3]-f.getbbox("H")[1] for f in fs]; gap=34; tot=sum(hs)+gap*(len(hs)-1)
    L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); top=275 if where=="top" else 1625-tot; y=top
    for (t,c),f,h in zip(lines,fs,hs):
        b=f.getbbox("H")[1]; d.text((W/2-f.getlength(t)/2,y-b),t,font=f,fill=c,stroke_width=13,stroke_fill=INK); y+=h+gap
    L=L.rotate(rot*-1,resample=Image.BICUBIC,center=(W/2,top+tot/2))
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.paste((0,0,0,190),(0,12),L.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(14))
    g=Image.new("L",(1,H)); [g.putpixel((0,q),int(120*max(0,min(1,(q-1050)/500))) if where!="top" else 0) for q in range(H)]
    im.paste((8,6,16),(0,0),g.resize((W,H))); im=im.convert("RGBA"); im.alpha_composite(sh); im.alpha_composite(L)
    im=im.convert("RGB"); im.save(f"{O}/{n}_cover.png"); grid.append(im)
a=Image.new("RGB",(4*540+50,960+40+300),(24,24,28))
for i,im in enumerate(grid): a.paste(im.resize((540,960),Image.LANCZOS),(10+i*550,10)); a.paste(im.crop((0,240,W,1680)).resize((195,260),Image.LANCZOS),(10+i*205,1000))
a.save(f"{T}/covers.jpg",quality=90)
