import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
S=1080; O="D:/AI slop for claude/samples/profile_pictures/"; P="D:/AI slop for claude/"
c=Image.open("leo_cut2.png").convert("RGBA").crop((75,200,1385,1510))
c=c.resize((S,S),Image.LANCZOS); a=c.split()[3]; rgb=c.convert("RGB")
x=np.asarray(rgb).astype(float)/255; l=x.max(2,keepdims=True); x=x*(.45+.55*np.clip(l/.42,0,1)); x=np.clip((x-.5)*1.08+.525,0,1); rgb=ImageEnhance.Color(Image.fromarray((x*255).astype('uint8'))).enhance(1.16)
a=a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
def rim(bg,col,w=16):   # soft light edge from behind, inside the figure
    inner=a.filter(ImageFilter.GaussianBlur(w)); e=np.clip((np.asarray(a)/255.)*(1-np.asarray(inner)/255.)*.7,0,1)[...,None]
    e*=np.linspace(1,.35,S)[:,None,None]; f=np.asarray(rgb)/255.; f=1-(1-f)*(1-e*np.array(col)/255.)
    im=bg.copy(); sh=Image.new("L",(S,S)); sh.paste(a,(0,14)); im.paste((40,5,0),(0,0),sh.filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*.55)))
    im.paste(Image.fromarray((f*255).astype('uint8')),(0,0),a); return im
yy,xx=np.mgrid[0:S,0:S]; cx,cy=540,500; r=np.hypot(xx-cx,yy-cy); th=np.arctan2(yy-cy,xx-cx)
# A: gold sunburst on red
ray=np.clip(np.sin(th*12+.2)*14*(r/300)+.5,0,1); d=np.clip(1-r/820,0,1)[...,None]
A=np.array([196,24,20])*(1-ray[...,None])+np.array([232,52,28])*ray[...,None]; A=A*(.62+.5*d); g=np.exp(-(r/330)**2)[...,None]; A=A*(1-g*.8)+np.array([255,205,84])*g*.8
bA=Image.fromarray(np.clip(A,0,255).astype('uint8')); rim(bA,(255,214,130)).save(O+"profile_A_red_gold.png")
# B: restaurant lanterns
bg=Image.new("RGB",(S,S)); src=Image.open(P+"render_work/swarm/look4/BEAUTY/stills/1_richer_0110.png").convert("RGB"); w,h=src.size
b=src.crop((0,0,int(.5*w),int(.5*w))).resize((S,S),Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)); B=np.asarray(b).astype(float)*.82
for X,Y,R in ((150,190,125),(935,150,135),(40,560,70),(1040,600,78)):
    lan=Image.new("L",(S,S)); ImageDraw.Draw(lan).ellipse((X-R,Y-R*.88,X+R,Y+R*.88),fill=255); m=np.asarray(lan.filter(ImageFilter.GaussianBlur(7)))[...,None]/255.
    q=np.hypot(xx-X,yy-Y); glow=np.exp(-(q/(R*1.9))**2)[...,None]; core=np.exp(-(q/(R*.62))**2)[...,None]
    B=B+glow*np.array([150,58,14]); B=B*(1-m)+m*(np.array([222,44,22])*(1-core)+np.array([255,196,92])*core)
rim(Image.fromarray(np.clip(B,0,255).astype('uint8')),(255,176,96)).save(O+"profile_B_restaurant.png")
# C: panic grin on the phone
e=Image.open(P+"project_backup/thumbnails/ep1_src.png").convert("RGB").crop((165,330,875,1040)).resize((S,S),Image.LANCZOS)
e=ImageEnhance.Contrast(ImageEnhance.Color(e).enhance(1.16)).enhance(1.08); e.filter(ImageFilter.UnsharpMask(2,60,2)).save(O+"profile_C_phone_panic.png")
sh=Image.new("RGB",(1500,760),(250,250,250)); 
for i,n in enumerate(("A_red_gold","B_restaurant","C_phone_panic")):
    im=Image.open(O+f"profile_{n}.png")
    for z,y in ((460,20),(150,500),(64,670)):
        m=Image.new("L",(z*4,z*4)); ImageDraw.Draw(m).ellipse((0,0,z*4,z*4),fill=255); sh.paste(im.resize((z,z),Image.LANCZOS),(20+i*490+(460-z)//2,y),m.resize((z,z),Image.LANCZOS))
sh.save("sheet.png")
