from PIL import Image, ImageDraw, ImageFont, ImageFilter
O='/tmp/work/out/'; D='/tmp/work/sheets/'; import os; os.makedirs(D,exist_ok=True)
L='/root/.fonts/LilitaOne-Regular.ttf'; I='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
ft=lambda p,s: ImageFont.truetype(p,s); INK='#231a2e'
def op(n): 
    im=Image.open(O+n).convert('RGBA'); return im.crop(im.getchannel('A').point(lambda a:255*(a>8)).getbbox())
def fit(im,w,h): 
    k=min(w/im.width,h/im.height); return im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
def put(c,im,x,y,w,h,va='b'): 
    im=fit(im,w,h); c.alpha_composite(im,(int(x+(w-im.width)/2),int(y+(h-im.height if va=='b' else (h-im.height)/2))))
def panel(d,b,f,r=40): d.rounded_rectangle(b,r,fill=f)
def wrap(d,t,f,w):
    out=[];l=''
    for q in t.split():
        if d.textlength(l+' '+q,font=f)>w and l: out.append(l); l=q
        else: l=(l+' '+q).strip()
    return out+[l]
def para(d,x,y,t,w,s=40,c=INK,lh=1.36):
    f=ft(I,s)
    for l in wrap(d,t,f,w): d.text((x,y),l,font=f,fill=c); y+=int(s*lh)
    return y
W,H=2880,1800
def char(n,no,name,role,bg,dk,lines,pal,faces=True,lab=None):
    c=Image.new('RGBA',(W,H),bg); d=ImageDraw.Draw(c)
    panel(d,(60,60,1000,1740),dk); d.text((110,100),name,font=ft(L,130 if len(name)<12 else 96),fill='white'); para(d,114,245,role,820,42,'white',1.25)
    put(c,op(f'H_{n}.png'),110,370,840,1310)
    panel(d,(1040,60,2820,770),'white'); put(c,op(f'T_{n}.png'),1110,100,1640,580)
    for i,t in enumerate(('FRONT','3/4','SIDE','BACK')): d.text((1110+1640*(i+.5)/4,725),t,font=ft(L,38),fill='#8b86a0',anchor='mm')
    panel(d,(1040,810,2820,1250),'white')
    if faces:
        put(c,op(f'F_{n}.png'),1080,830,1700,340,'m')
        lb=('CALM','HAPPY','MAD','SHOCKED','CRYING','SMUG','TIRED','TALKING')
    else:
        im=Image.open(O+f'F_{n}.png').convert('RGBA'); a=im.width//4
        for i in range(4): q=im.crop((i*a,0,i*a+a,im.height)); q=q.crop(q.getbbox()); put(c,q,1080+425*i,825,425,335)
        lb=lab
    for i,t in enumerate(lb): d.text((1080+1700*(i+.5)/len(lb),1205),t,font=ft(L,34),fill='#8b86a0',anchor='mm')
    panel(d,(1040,1290,2340,1740),'white'); y=1325
    for h,t in lines:
        d.text((1085,y),h,font=ft(L,42),fill=dk); y=para(d,1330,y+2,t,970,36)+12
    panel(d,(2380,1290,2820,1740),'white'); d.text((2600,1335),'COLORS',font=ft(L,40),fill=dk,anchor='mm')
    for i,p in enumerate(pal): x=2430+(i%3)*120; yy=1385+(i//3)*165; d.rounded_rectangle((x,yy,x+100,yy+100),26,fill=p,outline='#dcd8e6',width=4); d.text((x+50,yy+126),p.upper()[1:],font=ft(I,22),fill='#8b86a0',anchor='mm')
    c.convert('RGB').save(f'{D}{no}_{n}.png')
char('benny','02','BENNY','The main guy. He tells every story.','#ffe3c4','#e06a00',[('JOB','Always the new guy. He just wants to go home.'),('GAG','His own fault, every time. The last video gets him sent to the next place.'),('VOICE','Fast, stressed, funny. Cracks when he gets loud.'),('ALWAYS','Orange hoodie, teal shoes, big front swoop, teal band-aid.')],['#ff8a1f','#2f3e6e','#39c6a5','#231a2e','#eeb68c','#7fe3d4'])
char('dot','03','AUNTIE DOT','Runs the restaurant. Nobody leaves hungry. Nobody leaves.','#ffeec2','#c81d4e',[('JOB','Owner, cook and security.'),('GAG','Refills your plate every time you blink.'),('VOICE','Sweet and warm, then terrifying on one word: "Eat."'),('ALWAYS','Giant bun with a pencil in it, gold glasses, ladle.')],['#c81d4e','#f2b632','#5b3a6b','#cfc8d6','#8f5a3c','#ffd23f'])
char('warden','04','WARDEN WHISKERS','Runs the jail. Hosts it like a hotel.','#d6e4ff','#1f4a94',[('JOB','Warden. Leaves the front door wide open.'),('GAG','Gets hurt feelings if you try to leave.'),('VOICE','Deep, slow, way too polite.'),('ALWAYS','Skinny and very tall, huge red mustache, gold keys.')],['#2456a6','#1b2f5e','#a23b1e','#ffd23f','#f6cfb4','#15161f'])
char('tiny','05','TINY','Inmate 0001. Biggest guy, softest heart.','#e4dcff','#5a3fc4',[('JOB','Benny\'s cellmate. Been there the longest.'),('GAG','Looks scary, only talks about his flower.'),('VOICE','Huge low voice, very gentle, almost a whisper.'),('ALWAYS','Twice as wide as anyone, daisy pot, purple shoes.')],['#f4f1ea','#3b3f58','#6b4fd8','#ff7a59','#b97a50','#ffd23f'])
char('brenda','06','BRENDA','Runs the neighborhood. Owns a ruler.','#ffdced','#d42a80',[('JOB','President of the neighborhood. Nobody voted.'),('GAG','Measures everything. Break a rule and your house is gone.'),('VOICE','Fake sweet, sing-song, ends every line like a threat.'),('ALWAYS','Pink tracksuit, teal visor, clipboard, tape measure.')],['#ff4fa0','#19b5b0','#ffe07a','#ffffff','#f8c9a6','#a9713f'])
char('goose','07','GERALD','A goose. Works at every single place. Nobody asks why.','#d3f1ec','#1c8a80',[('JOB','Chef, cop, neighborhood watch. He snitches on Benny.'),('GAG','Hide him in every video so people look for him.'),('VOICE','One word: "HONK." This is our sound people can copy.'),('ALWAYS','Bored eyes. His face never changes, only his hat.')],['#fbfaf5','#ff9a1f','#c81d4e','#2456a6','#19b5b0','#ff4fa0'],False,('RESTAURANT','JAIL','NEIGHBORHOOD','HONK!'))
# lineup
c=Image.new('RGBA',(W,1500),'#7fd6c8'); d=ImageDraw.Draw(c); d.rectangle((0,1080,W,1500),fill='#2c8f86'); d.text((W/2,130),'THE CAST',font=ft(L,170),fill='white',anchor='mm')
im=fit(op('LINE.png'),2720,900); c.alpha_composite(im,((W-im.width)//2,1130-im.height))
for x,t,r in ((190,'GERALD','the goose'),(620,'BENNY','main guy'),(1010,'AUNTIE DOT','restaurant'),(1420,'WARDEN W.','jail'),(1990,'TINY','jail'),(2580,'BRENDA','neighborhood')): d.text((x,1200),t,font=ft(L,64),fill='white',anchor='mm'); d.text((x,1262),r,font=ft(I,40),fill='#c9fff5',anchor='mm')
d.text((W/2,1395),'Every video: Benny gets stuck in a new place with one insane rule.',font=ft(L,62),fill='#ffe07a',anchor='mm'); c.convert('RGB').save(D+'01_cast.png')
# outfits
c=Image.new('RGBA',(W,1300),'#ffe3c4'); d=ImageDraw.Draw(c); d.text((W/2,110),"BENNY'S OUTFITS",font=ft(L,130),fill='#e06a00',anchor='mm'); put(c,op('OUT_benny.png'),160,200,2560,920)
for i,t in enumerate(('EVERYDAY','RESTAURANT','JAIL','NEIGHBORHOOD')): d.text((W*(i+.5)/4*.93+100,1200),t,font=ft(L,60),fill=INK,anchor='mm')
c.convert('RGB').save(D+'08_benny_outfits.png')
