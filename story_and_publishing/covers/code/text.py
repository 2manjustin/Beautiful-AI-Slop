"""text.py RAW OUT "LINE1|LINE2" [y of the lower edge] : words on the graded picture, same lettering as the other covers (project_backup/thumbnails/cover.py)"""
import sys; from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
src,out,t=sys.argv[1:4]; low=int(sys.argv[4]) if len(sys.argv)>4 else 1625; F="C:/Windows/Fonts/impact.ttf"; W,H=1080,1920; COL=[(255,255,255),(255,214,40)]; INK=(16,14,30)
im=Image.open(src).convert("RGB").resize((W,H),Image.LANCZOS); im=ImageEnhance.Color(im).enhance(1.12); im=ImageEnhance.Contrast(im).enhance(1.06); im=ImageEnhance.Brightness(im).enhance(1.10)
def fit(q,w,m):
    while ImageFont.truetype(F,m).getlength(q)>w: m-=2
    return ImageFont.truetype(F,m)
L=t.split("|"); fs=[fit(q,900,250) for q in L]; hs=[f.getbbox("H")[3]-f.getbbox("H")[1] for f in fs]; gap=34; tot=sum(hs)+gap*(len(hs)-1); y=top=low-tot; T=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(T)
for i,(q,f,h) in enumerate(zip(L,fs,hs)): d.text((W/2-f.getlength(q)/2,y-f.getbbox("H")[1]),q,font=f,fill=COL[i%2] if len(L)>1 else COL[1],stroke_width=14,stroke_fill=INK); y+=h+gap
T=T.rotate(2,resample=Image.BICUBIC,center=(W/2,top+tot/2)); sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.paste((0,0,0,190),(0,12),T.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(14)); g=Image.new("L",(1,H)); [g.putpixel((0,q),int(120*max(0,min(1,(q-1150)/450)))) for q in range(H)]
LAY=Image.new("RGBA",(W,H),(0,0,0,0)); sg=Image.new("RGBA",(W,H),(8,6,16,0)); sg.putalpha(g.resize((W,H))); LAY.alpha_composite(sg); LAY.alpha_composite(sh); LAY.alpha_composite(T); len(sys.argv)>5 and (LAY.save(sys.argv[5]),im.save(sys.argv[6])); im.paste((8,6,16),(0,0),g.resize((W,H))); im=im.convert("RGBA"); im.alpha_composite(sh); im.alpha_composite(T); im.convert("RGB").save(out)
