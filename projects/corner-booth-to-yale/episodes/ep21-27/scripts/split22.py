import sys,os,glob; sys.path.insert(0,'/home/user/work/scripts'); import face as F, numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
sharp=ImageFilter.UnsharpMask(1.4,40,2); O='/tmp/w5/'; R=lambda p:Image.open(p).convert('RGB')
crop=lambda im,x,y,z:im.resize((1080,1920),Image.LANCZOS,box=(x,y,x+1080/z,y+1920/z)).filter(sharp)
k=F.loud('/home/user/work/real/ep22/2202_leo.wav',.04-.07,95)
def glow():      # soft light from one side, drawn once
    x=np.linspace(0,1,1080)[None,:]; y=np.linspace(0,1,620)[:,None]; return np.clip(1-np.hypot(x*1.7,(y-.45)*1.1),0,1)**1.3
G=glow()
from PIL import ImageFont
FT=ImageFont.truetype('/home/user/work/fonts/Inter-ExtraBold.otf',64); FB=ImageFont.truetype('/home/user/work/fonts/Inter-ExtraBold.otf',44); X,Y=214,-14; yy,xx=np.mgrid[0:490,0:1080]
def police(g):
    """the grey car becomes black with a white door"""
    a=np.asarray(g).astype(np.float32); y,x=np.mgrid[0:620,0:1080]; mx,mn=a.max(2),a.min(2); m=((mx-mn)<46)&(mx>62)&(a[...,2]>=a[...,0]-14)&(x<545)&(y>140)&(y<402)&~((y>330)&(x>335)&(x<430))&~((y>330)&(x<48))
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1))).astype(np.float32)[...,None]/255; door=((x>104)&(x<262)&(y>272))[...,None]; b=np.where(door,np.clip(a*1.75+22,0,238),a*.30); return Image.fromarray((a*(1-m)+b*m).clip(0,255).astype(np.uint8))
def panel(t):
    """845 lines: game bar (danger, money), below it the car chase. t = picture 0..143 of the whole opening"""
    f=min(58,1+int(t*.4)); u=(f-5)/45; dx,dy=5*math.sin(t*2.1),4*math.sin(t*2.9); g=R(f'/tmp/e22/orig/b2/graded/{f:04d}.png').resize((1080,620),Image.LANCZOS,box=(94-20*u,716,990+24*u,1230+6*u)).filter(sharp)
    g=police(g).crop((0,130,1080,620)); on=(t//4)%2; q=Image.new('RGBA',(2160,980),(0,0,0,0)); d=ImageDraw.Draw(q)
    for n in range(9):
        y=310+n*20; x=((n*397+t*(70+n*9))%1500)-300; d.line((x*2,y*2,(x+190)*2,y*2),fill=(255,255,255,70 if n%2 else 105),width=6)
    d.rounded_rectangle((X*2-8,36,X*2+268,60),8,fill=(18,18,22,255))
    for z,c0,c1,o in ((0,(255,48,40),(110,16,16),on),(1,(70,120,255),(16,28,110),not on)): d.rounded_rectangle((X*2+z*132,4,X*2+z*132+126,46),14,fill=(*(c0 if o else c1),255))
    q=q.resize((1080,490),Image.LANCZOS); g.paste(q,(0,0),q)
    a=np.asarray(g).astype(np.float32); z=np.clip(1-np.hypot((xx-(X+30 if on else X+100))/420,yy/330),0,1)**1.4; c=np.array((255,40,36) if on else (60,110,255),np.float32); g=Image.fromarray((255-(255-a)*(1-z[...,None]*.85*c/255)).clip(0,255).astype(np.uint8))
    im=Image.new('RGB',(1080,845),(18,16,26)); top=np.zeros((355,1080,3),np.float32)+np.array((18,16,26)); w=np.clip(1-np.abs(np.arange(1080)/1080-(.15 if on else .85))*1.6,0,1)[None,:,None]; top=top+w*np.array((120,14,18) if on else (18,34,130))*np.linspace(.35,1,355)[:,None,None]; im.paste(Image.fromarray(top.clip(0,255).astype(np.uint8)),(0,0))
    e=ImageDraw.Draw(g); X2,Y2=(935,50) if f<21 else (690,50) if f<40 else (450,50)
    if t>=49: e.rounded_rectangle((X2-58,Y2-4,X2+58,Y2+46),12,fill=(245,240,232)); e.polygon([(X2-14,Y2+45),(X2+14,Y2+45),(X2,Y2+64)],fill=(245,240,232)); e.text((X2,Y2+21),'YOU',font=FB.font_variant(size=36),fill=(20,16,20),anchor='mm')
    im.paste(g.resize((1080,490),Image.LANCZOS,box=(8+dx,6+dy,1072+dx,484+dy)),(0,355)); d=ImageDraw.Draw(im); p=.22+.74*t/143
    d.rounded_rectangle((60,118,640,196),18,fill=(38,34,46),outline=(240,236,230),width=5); d.rounded_rectangle((70,128,70+int(560*p),186),12,fill=(232,36,36)); d.text((350,157),'BUSTED',font=FB,fill=(255,255,255),anchor='mm',stroke_width=3,stroke_fill=(40,8,8)); d.text((850,157),f'${.9+.1*(t//9):.1f}M',font=FT,fill=(62,207,130),anchor='mm'); return im
def split(t,low): im=Image.new('RGB',(1080,1920)); im.paste(low,(0,859)); im.paste(panel(t),(0,0)); ImageDraw.Draw(im).rectangle((0,845,1080,859),fill=(245,240,232)); return im
low=lambda im,x,y,z:im.resize((1080,1061),Image.LANCZOS,box=(x,y,x+1080/z,y+1061/z)).filter(sharp)
# the greasy trays of the later scene, cut out along their edge, stand on the table
V=[(112,532),(1036,535),(1072,572),(1070,662),(1012,668),(1038,735),(1034,824),(1052,828),(1050,914),(1002,920),(1022,955),(1020,1040),(995,1046),(1007,1092),(1005,1178),(980,1184),(998,1264),(996,1346),(74,1331),(74,1240),(90,1216),(84,1130),(92,1052),(50,905),(50,850),(108,846),(97,780),(97,715),(118,600)]
src=R('/tmp/e22/orig/d2/graded/0045.png').crop((380,960,760,1440)); m=Image.new('L',(1520,1920)); ImageDraw.Draw(m).polygon([(x*4/3,y*4/3) for x,y in V],fill=255); T=src.convert('RGBA'); T.putalpha(m.resize((380,480),Image.LANCZOS)); T=T.crop((10,170,365,455)); T=T.resize((int(T.width*.86),int(T.height*.86)),Image.LANCZOS)
def trays(im,x,y): sh=Image.new('L',im.size); ImageDraw.Draw(sh).ellipse((x-14,y+T.height-26,x+T.width+18,y+T.height+16),fill=95); im.paste((60,28,14),(0,0),sh.resize((270,480)).filter(ImageFilter.GaussianBlur(3)).resize(im.size)); im.paste(T,(int(x),int(y)),T)
c=(566.,1330.); prev=None; W={}
for f in range(4,50):
    l=np.asarray(R(f'/tmp/e22/orig/c1/graded/{f:04d}.png')).astype(np.float32).mean(2)
    if prev is not None: A,B=int(c[0]),int(c[1]); t=prev[B-50:B+50,A-50:A+50]; c=min((((l[B+b-50:B+b+50,A+a_-50:A+a_+50]-t)**2).mean(),A+a_,B+b) for a_ in range(-6,7) for b in range(-6,7))[1:]
    prev=l; W[f]=c
print(W[4],W[25],W[49])
# a1: the chase above; below Mom shouts at Leo, closer on "Now!", both again on "Pause it!"
for i,f in enumerate(list(range(4,50))+[48,47,46]):
    z,x,y=(1.17,62-i*.3,590) if i<19 else (1.62+.004*(i-19),410-i*.5,640) if i<34 else (1.17,58-i*.3,600)
    im=R(f'/tmp/new22/a1/{f:04d}.png'); trays(im,W[f][0]-250,W[f][1]-145); split(i,low(im,x,y,z)).save(f'{O}a1/{i+1:04d}.png',compress_level=1)
# a2: Leo alone
for i in range(29): split(49+i,low(R(f'/tmp/new22/a2/{i+1:04d}.png'),88,478-i*.2,1.15+i*.0015)).save(f'{O}a2/{i+1:04d}.png',compress_level=1)
# a3 and a4: Mom leans in, then takes hold of the controller
P=(335.,879.); prev=None; Q=[f'/tmp/ieo/{1+q//4:04d}.png' for q in range(28)]+[f'/tmp/ie/{q:04d}.jpg' for q in (4,5,6,7)]+[f'/tmp/ieo/{23+int(q*.18):04d}.png' for q in range(34)]
for i in range(66):
    im=R(Q[i]); l=np.asarray(im).astype(np.float32).mean(2)
    if prev is not None:
        A,B=map(int,np.round(P)); t=prev[B-45:B+45,A-60:A+60]; P=min((((l[B+b-45:B+b+45,A+a_-60:A+a_+60]-t)**2).mean(),A+a_,B+b) for a_ in range(-7,8) for b in range(-7,8))[1:]
    prev=l; A,B=map(int,P); a=np.asarray(im); m=np.zeros(l.shape,bool); w=a[B-14:B+16,A-34:A+34].astype(np.int16); sk=np.median(a[B+24:B+40,A-20:A+20].reshape(-1,3),0); m[B-14:B+16,A-34:A+34]=np.abs(w-sk).max(2)>38; m=F.grow(m,2); F.heal(im,m,(A-70,B-30,A+70,B+50),r=6)
    q=k[29+i]; p=F.Pen(im,(P[0],P[1]-52),88,0.); F.mouth(p,0,.52,max(q,.2 if q>.1 else 0),w=.44,arch=.075); p.done()
    n=i-28; z=1.08+.0015*i if n<0 else 1.18+.002*n; split(78+i,low(im,45 if n<0 else 95,625 if n<0 else 650,z)).save(f'{O}{"a3" if n<0 else "a4"}/{(i if n<0 else n)+1:04d}.png',compress_level=1)
