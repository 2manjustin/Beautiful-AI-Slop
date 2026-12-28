import sys,os,math; sys.path.insert(0,'/home/user/work/scripts'); import face as F, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R=lambda i,f:Image.open(f'/tmp/e27/orig/{i}/graded/{f:04d}.png').convert('RGB'); sharp=ImageFilter.UnsharpMask(1.6,45,2)
def cut(im,P,k,ox,oy):
    m=Image.new('L',(im.width*2,im.height*2)); ImageDraw.Draw(m).polygon([((x/k+ox)*2,(y/k+oy)*2) for x,y in P],fill=255); m=m.resize(im.size,Image.LANCZOS).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.7)); a=im.convert('RGBA'); a.putalpha(m); return a
MOM=[(560,50),(620,40),(700,52),(790,72),(880,84),(960,104),(1030,140),(1075,200),(1098,265),(1102,330),(1092,430),(1090,500),(1060,600),(1030,655),(992,697),(985,760),(968,818),(1000,828),(1120,850),(1230,872),(1275,895),(1300,940),(1305,1000),(1320,1165),(1310,1173),(1240,1150),(1248,1165),(1248,1410),(1200,1455),(1130,1505),(1080,1522),(1015,1535),(955,1553),(945,1553),(972,1890),(985,1890),(985,1925),(358,1925),(356,1682),(240,1682),(225,1665),(225,1630),(222,1610),(214,960),(214,900),(228,880),(330,878),(345,850),(375,818),(400,812),(395,740),(405,600),(385,590),(350,520),(338,440),(350,400),(348,300),(375,240),(400,180),(440,120),(500,75)]
LEO=[(670,47),(610,52),(545,105),(460,140),(440,195),(400,240),(390,310),(405,375),(437,415),(448,420),(460,530),(480,640),(492,745),(470,785),(430,725),(370,645),(345,638),(325,630),(308,580),(210,508),(190,512),(70,635),(30,680),(50,780),(80,820),(225,940),(230,1000),(235,1380),(255,1415),(280,1420),(490,1415),(515,1400),(512,1430),(530,1475),(540,1556),(530,1930),(505,1950),(505,2180),(1195,2180),(1195,1950),(1182,1930),(1185,1556),(1190,1440),(1195,1400),(1175,1240),(1100,860),(1112,790),(1180,765),(1178,745),(1235,695),(1060,677),(1048,660),(1045,590),(1030,470),(1052,465),(1052,400),(1040,340),(1052,250),(1035,180),(985,110),(900,60),(860,56),(765,65),(720,50)]
e3=R('e3',18); ImageDraw.Draw(e3).polygon([(x/1.25,y/1.25+220) for x,y in ((612,462),(655,426),(668,440),(645,474))],fill=(17,18,18)); mom=cut(e3,MOM,1.25,0,220); leo=cut(R('a1',12),LEO,1.9,380,680)
def put(base,im,p,to,s,deg):      # point p of the cut-out lands on `to`, scaled and turned
    c,q=math.cos(math.radians(deg))/s,math.sin(math.radians(deg))/s; x,y=to; base.paste(L:=im.transform(base.size,Image.AFFINE,(c,q,p[0]-c*x-q*y,-q,c,p[1]+q*x-c*y),Image.BICUBIC),(0,0),L)
def shade(base,im,p,to,s,deg,off=(14,20),k=.45):
    L=Image.new('RGBA',base.size,(0,0,0,0)); a=im.copy(); put_=Image.new('L',base.size); c,q=math.cos(math.radians(deg))/s,math.sin(math.radians(deg))/s; x,y=to[0]+off[0],to[1]+off[1]; put_=im.getchannel('A').transform(base.size,Image.AFFINE,(c,q,p[0]-c*x-q*y,-q,c,p[1]+q*x-c*y),Image.BILINEAR).resize((270,480)).filter(ImageFilter.GaussianBlur(5)).resize(base.size).point(lambda v:int(v*k)); base.paste((24,10,6),(0,0),put_)
ease=lambda t:1-(1-min(1,max(0,t)))**3
Z=1.3; X,Y=249,350
def crush():
    """his crush, laughing: the flat parts of the filmed face are painted out, laughing ones drawn in"""
    im=R('b3',44).resize((1080,1920),Image.LANCZOS,box=(X,Y,X+1080/Z,Y+1920/Z)).filter(sharp)
    m=Image.new('L',im.size); ImageDraw.Draw(m).rectangle([(v-o)*Z for v,o in ((672,X),(1389,Y),(860,X),(1500,Y))],fill=255)      # her other hand would look like a loose one
    im.paste(im.crop((int((672-X)*Z),int((1520-Y)*Z),int((860-X)*Z),int((1520-Y)*Z)+20)).resize((int(188*Z),int(135*Z))),(int((672-X)*Z),int((1389-Y)*Z))); return im
BASE=crush()
def laugh(im,k):
    # face measured in the plate: eyes ex1,ex2, mouth
    (x1,ye),(x2,_),(xm,ym)=EY; m=Image.new('L',im.size); d=ImageDraw.Draw(m)
    for x in (x1,x2): d.ellipse((x-54,ye-88,x+54,ye+50),fill=255)
    d.ellipse((xm-75,ym-32,xm+75,ym+36),fill=255); F.heal(im,np.asarray(m)>0,(int(x1-120),int(ye-200),int(x2+120),int(ym+130)),r=9,bad=F.grow(F.lum(np.asarray(im))<120,5))
    p=F.Pen(im,((x1+x2)/2,ye),(x2-x1),0,half=1.8)
    for s in (-.5,.5):
        p.line([p.p(s+.24*q,.10-.24*(1-q*q)) for q in np.linspace(-1,1,17)],.062)
        p.line([p.p(s+.25*q,-.44-.10*(1-q*q)-.04*k) for q in np.linspace(-1,1,17)],.05)
    y=(ym-ye)/(x2-x1)-.12; W=.86; h=.34+.22*k; xx=(xm-(x1+x2)/2)/(x2-x1)
    T=[(-.5+a,.05*math.sin(a*math.pi)) for a in np.linspace(0,1,13)]; P=[p.p(xx+a*W,y+b) for a,b in T]+[p.p(xx+.5*W*math.cos(a),y+h*math.sin(a)) for a in np.linspace(0,math.pi,25)][1:-1]
    p.fill(P,F.DEEP); p.fill([p.p(xx+W*.27*math.cos(a),y+h*.95-h*.36*math.sin(a)) for a in np.linspace(0,math.pi,21)],F.TONGUE); p.fill([p.p(xx+a*W*.95,y+b) for a,b in T]+[p.p(xx+W*.42,y+.15),p.p(xx-W*.42,y+.15)],F.WHITE); p.line(P,.045,F.INK,True); p.done(); return im
EY=((325,832),(430,832),(378,893))
def bounce(im,dx,dy):
    """moves the head and shoulders softly, the picture around them stays"""
    w=lambda x,y:math.exp(-(((x-300)/330)**4+((y-720)/420)**4)); c=40; M=[]
    q=lambda x,y:(x-w(x,y)*dx,y-w(x,y)*dy)
    for y in range(160,1400,c):
        for x in range(0,720,c): M.append(((x,y,x+c,y+c),(*q(x,y),*q(x,y+c),*q(x+c,y+c),*q(x+c,y))))
    o=im.copy(); t=im.transform(im.size,Image.MESH,M,Image.BICUBIC); bx=(0,160,720,1400); o.paste(t.crop(bx),bx[:2]); return o
LA=[laugh(BASE.copy(),k) for k in (0.,.5,1.)] if 1 else None
def frame(i,n):
    t=i/30; second=i>=CUT; u=(i-CUT)/30
    q=.5+.5*math.sin(t*2*math.pi*4.2); plate=LA[int(round(q*2))]; base=bounce(plate,4*math.sin(t*5),-12*q)
    bob=math.sin(t*9)*6; w1=ease((t-.70)/.22)      # after his first grab she swings the photo out of reach
    a=(mom,(441,922),(665+30*w1,840+bob-26*w1),.78,-3+3*math.sin(t*7)+6*w1); shade(base,*a); put(base,*a)
    T=Image.new('L',(1080,1920)); ImageDraw.Draw(T).polygon([((x-X)*Z,(y-Y)*Z) for x,y in ((150,1390),(172,1386),(915,1386),(935,1390),(1032,1790),(1010,1850),(17,1850),(10,1790))],fill=255); base.paste(plate,(0,0),T)
    go=ease((t+.10)/.36); w2=ease((t-.86)/.24); hop=26*abs(math.sin(max(0,t-1.1)*10))
    l=(leo,(485,950),(645+130*(1-go)-20*w2+math.sin(i*2.3)*4*(t>.3),1262+70*(1-go)-34*w2+hop+bob*.5),.85,12-14*go-6*w2); shade(base,*l); put(base,*l)
    g,cx,cy=(1.2+.06*u,565,900) if second else (1+.035*t,540,1000)
    x0=min(max(cx-540/g,0),1080-1080/g); y0=min(max(cy-960/g,0),1920-1920/g); return base.resize((1080,1920),Image.LANCZOS,box=(x0,y0,x0+1080/g,y0+1920/g))
CUT=39
if __name__=='__main__':
    os.makedirs('/tmp/new27',exist_ok=True); n=int(sys.argv[1])
    for i in ([int(x) for x in sys.argv[2:]] or range(n)): frame(i,n).save(f'/tmp/new27/{i+1:04d}.png',compress_level=1)
