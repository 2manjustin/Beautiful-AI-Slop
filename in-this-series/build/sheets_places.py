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
    panel(d,(60,60,1000,1740),dk); d.text((110,100),name,font=ft(L,130 if len(name)<12 else 104),fill='white'); d.text((114,245),role,font=ft(I,42),fill='white')
    put(c,op(f'H_{n}.png'),110,330,840,1350)
    panel(d,(1040,60,2820,770),'white'); put(c,op(f'T_{n}.png'),1110,100,1640,580)
    for i,t in enumerate(('FRONT','3/4','SIDE','BACK')): d.text((1110+1640*(i+.5)/4,725),t,font=ft(L,38),fill='#8b86a0',anchor='mm')
    panel(d,(1040,810,2820,1250),'white')
    if faces:
        put(c,op(f'F_{n}.png'),1080,830,1700,330)
        lb=('CALM','HAPPY','MAD','SHOCKED','CRYING','SMUG','TIRED','TALKING')
    else: put(c,op(f'F_{n}.png'),1140,830,1580,330); lb=lab
    for i,t in enumerate(lb): d.text((1080+1700*(i+.5)/len(lb),1205),t,font=ft(L,34),fill='#8b86a0',anchor='mm')
    panel(d,(1040,1290,2340,1740),'white'); y=1325
    for h,t in lines:
        d.text((1085,y),h,font=ft(L,42),fill=dk); y=para(d,1330,y+2,t,970,36)+12
    panel(d,(2380,1290,2820,1740),'white'); d.text((2600,1335),'COLORS',font=ft(L,40),fill=dk,anchor='mm')
    for i,p in enumerate(pal): x=2430+(i%3)*120; yy=1385+(i//3)*165; d.rounded_rectangle((x,yy,x+100,yy+100),26,fill=p,outline='#dcd8e6',width=4); d.text((x+50,yy+126),p.upper()[1:],font=ft(I,22),fill='#8b86a0',anchor='mm')
    c.convert('RGB').save(f'{D}{no}_{n}.png')
def place(n,no,name,rule,bg,dk,lines):
    c=Image.new('RGBA',(W,H),bg); d=ImageDraw.Draw(c)
    def pic(f,b):
        im=Image.open(O+f).convert('RGB'); w,h=b[2]-b[0],b[3]-b[1]; k=max(w/im.width,h/im.height); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); l,t=(im.width-w)//2,(im.height-h)//2; im=im.crop((l,t,l+w,t+h)); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w,h),40,fill=255); c.paste(im,b[:2],m)
    pic(f'v_{n}0.png',(60,60,1005,1740)); pic(f'v_{n}1.png',(1045,520,1912,1008)); pic(f'v_{n}2.png',(1953,520,2820,1008))
    d.text((1045,60),name,font=ft(L,140),fill=dk); y=232
    for l in wrap(d,rule,ft(L,72),1770): d.text((1045,y),l,font=ft(L,72),fill=INK); y+=86
    panel(d,(1045,1050,2820,1740),'white'); y=1095
    for h,t in lines: d.text((1095,y),h,font=ft(L,56),fill=dk); y=para(d,1440,y+2,t,1340,52)+30
    c.convert('RGB').save(f'{D}{no}_{n}.png')
place('rest','09',"DOT'S",'"In this restaurant, you can\'t leave until you finish your plate."','#c9f2e6','#c81d4e',[('PROBLEM','Auntie Dot refills it every time Benny blinks.'),('GROWS','One plate, then a tower, then the tower goes through the roof.'),('ENDS','Benny hides one meatball in his hoodie. HONK. Gerald saw. Next stop: jail.'),('LOOK FOR','Plate towers, the NOT YET door, NO BAGS and WE SEE YOU signs, neon.')])
place('jail','10','CELL BLOCK COZY','"In this jail, you can leave whenever you want. Nobody ever has."','#e4dcff','#5a3fc4',[('PROBLEM','Benny tries to walk out, but everyone is way too nice.'),('GROWS','Snacks, movie night, his own mug, then a surprise party.'),('ENDS','He finally gets out and gets a free house. In the wrong neighborhood.'),('LOOK FOR','A wide open exit, string lights, beanbags, comfy cells.')])
place('hood','11','PERFECT PINES','"In this neighborhood, if your grass is over 2 inches, they take your house."','#d3ecff','#d42a80',[('PROBLEM','Benny moves in on Monday. It rains all night.'),('GROWS','Houses vanish one by one while he cuts grass with scissors.'),('ENDS','He loses his house. He\'s hungry. "At least there\'s a restaurant..."'),('LOOK FOR','Tiny lawns, the giant ruler, HOUSE REMOVED lot, pink gate.')])
# first frames
c=Image.new('RGBA',(W,1880),'#231a2e'); d=ImageDraw.Draw(c)
for i,(n,t,q) in enumerate((('rest','RESTAURANT','#ffd23f'),('jail','WHENEVER','#7dffb0'),('hood','GRASS','#ff8fc6'))):
    im=Image.open(O+f'f_{n}.png').convert('RGB').resize((900,1600),Image.LANCZOS); x=45+i*945; m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,900,1600),44,fill=255); c.paste(im,(x,140),m)
    d.text((x+450,1240),t,font=ft(L,130),fill=q,anchor='mm',stroke_width=16,stroke_fill='#120c18')
    d.text((x+450,72),('VIDEO 1: RESTAURANT','VIDEO 2: JAIL','VIDEO 3: NEIGHBORHOOD')[i],font=ft(L,62),fill='white',anchor='mm')
d.text((W/2,1810),'How the videos would look, with one-word captions',font=ft(I,46),fill='#b9b2c9',anchor='mm'); c.convert('RGB').save(D+'12_first_frames.png')
