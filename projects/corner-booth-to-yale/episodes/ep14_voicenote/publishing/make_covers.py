import sys
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
F=sys.argv[1]; W,H=1080,1920; Y=(255,214,50); WH=(255,255,255); INK=(16,14,20)
def font(s):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([32,900]) if len(f.get_variation_axes())==2 else f.set_variation_by_axes([900])
    except Exception: pass
    return f
J=[("A","a2","0028",(0,0,1),[("SENT TO THE",WH),("WRONG CHAT.",Y)],925),
   ("B","f3","0051",(0,.0,1),[("40 PEOPLE",WH),("HEARD IT.",Y)],1330),
   ("C","c3","0020",(0,0,1),[("UNSEND:",WH),("EXPIRED.",Y)],1330)]
O=sys.argv[2]; ims=[]
for n,s,p,(x,y,k),L,top in J:
    im=Image.open(f"/tmp/evn/film/{s}/graded/{p}.png").convert("RGB")
    im=ImageEnhance.Color(im).enhance(1.08); im=ImageEnhance.Brightness(im).enhance(1.08)
    lay=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(lay); q=top
    for t,c in L:
        z=190
        while font(z).getlength(t)>900: z-=2
        f=font(z); b=f.getbbox("H"); d.text((W/2-f.getlength(t)/2,q-b[1]),t,font=f,fill=c,stroke_width=20,stroke_fill=INK); q+=b[3]-b[1]+44
    print(n,top,q)
    sh=Image.new("RGBA",(W,H)); sh.paste((0,0,0,170),(0,12),lay.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(12))
    im=im.convert("RGBA"); im.alpha_composite(sh); im.alpha_composite(lay); im=im.convert("RGB"); im.save(f"{O}/episode_14_cover_{n}.jpg",quality=95,subsampling=0); ims.append(im)
g=Image.new("RGB",(3*540+40,960+290),(24,24,28)); d=ImageDraw.Draw(g)
for i,im in enumerate(ims):
    g.paste(im.resize((540,960)),(10+i*550,10)); g.paste(im.crop((0,240,W,1680)).resize((195,260)),(180+i*550,980)); d.text((40+i*550,1080),"ABC"[i],font=font(70),fill=WH)
g.save(f"{O}/episode_14_covers_A_B_C.jpg",quality=90)
