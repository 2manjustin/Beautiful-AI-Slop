"""wrap.py: plastic wrap and a NEW sticker on the front of the two study guides in ep25 a1. Follows the books by their blue cover lines and paper edges."""
import numpy as np, os, glob, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from concurrent.futures import ProcessPoolExecutor
SRC='/tmp/e25/film/a1/graded'; OUT='/tmp/e25b/film/a1/graded'
def measure(im):
    a=np.asarray(im).astype(int); c=a[1150:1500,350:700].mean(1); r=c[:,0]; b=c[:,2]
    blue=np.where((b-r)>40)[0]; g=np.split(blue,np.where(np.diff(blue)>1)[0]+1)
    big=max(g,key=len); y0=1150+big[-1]
    rows=np.arange(y0+15,y0+150); s=b-r; seg=s[big[-1]+60-0:]; k=int(np.argmax(seg)); w=seg[max(0,k-2):k+3]; y1=1150+big[-1]+60+k
    if len(w)==5: w=np.clip(w,0,None); y1+= (np.arange(-2,3)*w).sum()/max(w.sum(),1)
    v=a[rows][:,:,2].mean(0); mid=v[400:650].mean(); L=v[:400]; R=v[650:]
    lo=60; xl=np.where(L<(mid+lo)/2)[0]; xr=np.where(R<(mid+lo)/2)[0]
    # blur width: 20..80% ramp on the left side
    p=np.where(L>mid*.92)[0]; ramp=(p[0] if len(p) else 0)
    return y0,y1,(xl[-1] if len(xl) else 0),650+(xr[0] if len(xr) else 430),
def art(w,h,ss=2):
    W,H=w*ss,h*ss; rnd=random.Random(4)
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov); d.rectangle((0,0,W,H),fill=(120,150,185,62))
    lay=Image.new('RGBA',(W,H),(190,205,225,0)); q=ImageDraw.Draw(lay)
    for x,t,al in ((.05,.07,215),(.15,.025,170),(.40,.05,120),(.72,.10,205),(.85,.03,160)):
        q.polygon([(W*x+H*.42,0),(W*(x+t)+H*.42,0),(W*(x+t)-H*.10,H),(W*x-H*.10,H)],fill=(255,255,255,al))
    lay=lay.filter(ImageFilter.GaussianBlur(5*ss)); ov=Image.alpha_composite(ov,lay)
    cr=Image.new('RGBA',(W,H),(70,90,125,0)); q=ImageDraw.Draw(cr); hi=Image.new('RGBA',(W,H),(255,255,255,0)); q2=ImageDraw.Draw(hi)
    for cx,cy in ((0,0),(W,0),(0,H),(W,H),(0,H*.5),(W,H*.5)):          # creases that fan out of the corners
        for _ in range(9):
            an=math.atan2(H/2-cy,W/2-cx)+rnd.uniform(-.75,.75); l=rnd.uniform(.10,.30)*W; x,y=cx+math.cos(an)*l,cy+math.sin(an)*l; wd=rnd.choice((2,3,4))*ss//2+1
            q.line((cx,cy,x,y),fill=(70,90,125,135),width=wd); q2.line((cx+2*ss,cy+3*ss,x+2*ss,y+3*ss),fill=(255,255,255,220),width=wd)
    ov=Image.alpha_composite(ov,cr.filter(ImageFilter.GaussianBlur(1.3*ss))); ov=Image.alpha_composite(ov,hi.filter(ImageFilter.GaussianBlur(1.0*ss)))
    q=ImageDraw.Draw(ov); e_=Image.new('RGBA',(W,H),(235,243,255,0)); ImageDraw.Draw(e_).rounded_rectangle((2*ss,2*ss,W-1-2*ss,H-1-2*ss),radius=7*ss,outline=(240,246,255,190),width=3*ss); ov=Image.alpha_composite(ov,e_.filter(ImageFilter.GaussianBlur(1.4*ss))); mk=Image.new('L',(W,H),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,W-1,H-1),radius=8*ss,fill=255); ov.putalpha(Image.fromarray((np.asarray(ov.getchannel('A')).astype(int)*np.asarray(mk)//255).astype('uint8')))
    # sticker
    R=int(.265*H); cx,cy=int(W*.80),int(H*.72); st=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(st); pts=[]
    for i in range(32): r=R*(1 if i%2 else .87); an=i*math.pi/16; pts.append((cx+math.cos(an)*r,cy+math.sin(an)*r))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).polygon([(x+3*ss,y+5*ss) for x,y in pts],fill=(20,10,10,120)); ov=Image.alpha_composite(ov,sh.filter(ImageFilter.GaussianBlur(4*ss)))
    q.polygon(pts,fill=(226,36,40,255)); f=ImageFont.truetype(sorted(glob.glob('/tmp/fs/fonts/*'))[0],int(R*.72))
    try: f.set_variation_by_axes([14,900]) if len(f.get_variation_axes())==2 else f.set_variation_by_axes([900])
    except Exception: pass
    t=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(t).text((cx,cy),'NEW',font=f,fill=(255,250,235,255),anchor='mm'); st=Image.alpha_composite(st,t).rotate(10,center=(cx,cy),resample=Image.BICUBIC)
    ov=Image.alpha_composite(ov,st); g=Image.new('RGBA',(W,H),(255,255,255,0)); ImageDraw.Draw(g).polygon([(cx-R*.2,cy-R),(cx+R*.2,cy-R),(cx-R*.35,cy+R),(cx-R*.75,cy+R)],fill=(255,255,255,70)); m=st.getchannel('A'); g.putalpha(Image.fromarray((np.asarray(g.getchannel('A')).astype(int)*np.asarray(m)//255).astype('uint8')))
    return Image.alpha_composite(ov,g.filter(ImageFilter.GaussianBlur(2*ss)))
def one(a):
    k,(x0,y0,x1,y1),bl=a; im=Image.open(f'{SRC}/{k:04d}.png').convert('RGB'); w,h=x1-x0,y1-y0
    A=ART.transform((1080,1920),Image.AFFINE,(ART.width/w,0,-x0*ART.width/w,0,ART.height/h,-y0*ART.height/h),Image.BICUBIC)
    if bl>3:
        z=np.asarray(A).astype(np.float32); z[...,:3]*=z[...,3:]/255; n=int(bl)|1; c=np.cumsum(np.pad(z,((0,0),(n//2+1,n//2),(0,0)),mode='edge'),axis=1); z=(c[:,n:]-c[:,:-n])/n; al=z[...,3:]/255; B=np.asarray(im).astype(np.float32); o=B*(1-al)+z[...,:3]; im=Image.fromarray(np.clip(o,0,255).astype('uint8'))
    else: im.paste(A.convert('RGB'),(0,0),A.getchannel('A'))
    im.save(f'{OUT}/{k:04d}.png',compress_level=1)
ART=art(760,365)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); n=len(glob.glob(SRC+'/*.png')); M=[measure(Image.open(f'{SRC}/{k:04d}.png').convert('RGB')) for k in range(1,n+1)]
    for k in range(0,n,6): print(k+1,M[k])
    print(M[-6:]); np.save('/tmp/w/meas.npy',np.array(M,float))
    M=np.array(M,float); s=lambda v,g:np.array([(v*np.exp(-((np.arange(n)-i)/g)**2/2)).sum()/np.exp(-((np.arange(n)-i)/g)**2/2).sum() for i in range(n)])
    ok=np.r_[0:12,30:66]; pf=np.polyfit(M[ok,1],M[ok,0],1); print('fit',pf,np.round(M[:,0]-np.polyval(pf,M[:,1]),1)); M[:,0]=np.polyval(pf,M[:,1])
    Y0,Y1=[np.concatenate([[v[0]],s(v,.8)[1:]]) for v in (M[:,0],M[:,1])]; H=Y1-Y0; Wd=3.865*s(H,1.2); C=s(np.where(np.arange(n)<n-6,(M[:,2]+M[:,3])/2,np.nan_to_num(np.median((M[-14:-6,2]+M[-14:-6,3])/2))),4)
    J=[]
    for k in range(1,n+1):
        i=k-1; bl=0
        if k>n-8:
            a=np.asarray(Image.open(f'{SRC}/{k:04d}.png').convert('RGB')).astype(int)[int(Y0[i])+20:int(Y0[i])+90,:300,2].mean(0); top=a[250:].mean(); bot=a[:max(20,int(C[i]-Wd[i]/2)-20)].min() if C[i]-Wd[i]/2>30 else a.min(); hi=np.where(a>bot+.9*(top-bot))[0][0]; lo=np.where(a[:hi]<bot+.1*(top-bot))[0]; bl=(hi-(lo[-1] if len(lo) else 0))/.8; bl=0 if bl<22 else bl
        x0,x1=C[i]-Wd[i]*.522,C[i]+Wd[i]*.512; J.append((k,(x0,Y0[i]-2,x1,Y1[i]+.93*H[i]+4),bl))
    print(J[0],J[-8:])
    with ProcessPoolExecutor(4) as e: list(e.map(one,J))
    S=Image.new('RGB',(2160,1300))
    for i,k in enumerate((1,17,19,20,22,40,70,73)): S.paste(Image.open(f'{OUT}/{k:04d}.png').crop((0,1050,1080,1700)).resize((540,325)),((i%4)*540,(i//4)*325))
    S.paste(Image.open(f'{OUT}/0001.png').crop((0,1050,1080,1700)),(0,650)); S.paste(Image.open(f'{OUT}/0055.png').crop((0,1050,1080,1700)),(1080,650)); S.save('/tmp/w/g3.jpg')
