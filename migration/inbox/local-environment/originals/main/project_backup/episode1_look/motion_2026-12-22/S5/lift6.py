import json,os,shutil,sys; sys.path[:0]=['.']
import numpy as np; from PIL import Image
def stat(p):
    x=np.asarray(Image.open(p).convert('RGB')).astype(float); r,g,b=x[...,0],x[...,1],x[...,2]; H=np.zeros(r.shape,bool); H[420:1400]=1; q={}
    m=np.zeros(H.shape,bool); m[1150:1450,230:700]=1; m&=(r>140)&(r-b>45)&(r-b<130)&(g>90); q['table']=x[m].mean(); m=H&(b>r+35)&(b>g+25)&(b>90); q['jacket']=x[m].mean()
    m=H&(g>r+12)&(g>b+25)&(g>50); m[:,:600]=0; q['knit']=x[m].mean(); m=H&(abs(r-g)<18)&(abs(g-b)<22)&(r>110); m[:,:640]=0; m[1050:]=0; q['hair']=x[m].mean()
    m=np.zeros(H.shape,bool); m[420:800,420:560]=1; m&=(r>45)&(r-b>15)&(r<120); q['wood']=x[m].mean(); return q
if __name__=='__main__':
    import studio_post as PO, finish_kit as K, episode as EP
    d='work/'+open('work/ix_c6.txt').read().strip(); m='any'; P=json.load(open('stories/booth_four_studio/plan.json',encoding='utf-8')); s=[q for q in P['shots'] if q['id']=='c6'][0]; m=s['mood'] if s['mood'] in K.MOODF else PO.MOOD.get(s['mood'],'any'); S=stat('../approved_stills/6.png'); F=(60,130,180,200,240)
    for k,l in ((6,17),(8,15),(8,17),(10,17),(10,19)):
        shutil.rmtree('work/gr',ignore_errors=True); os.makedirs('work/gr/raw'); EP.soften({i+1:f'{d}/final/{f:04d}.png' for i,f in enumerate(F)},'work/gr/raw',len(F),k,l); PO.finish('work/gr/raw','work/gr/done',[],s['mood'],[],24); C=[stat(f'work/gr/done/{i+1:05d}.png') for i in range(len(F))]; hot=[]
        for i,f in enumerate(F): q=K.check([f'work/gr/done/{i+1:05d}.png'],track=PO.still_track(f'{d}/track.json',f),mood=m,workers=1); hot.append([round(x['value'],3) for x in q['problems'] if 'skin' in x['what'] or 'burnt' in x['what'] or 'bright' in x['what']])
        print('LIFT soft',k,'lift',l,{n:(round((min(c[n] for c in C)-S[n])/255,3),round((max(c[n] for c in C)-S[n])/255,3)) for n in S},'hot',hot)
