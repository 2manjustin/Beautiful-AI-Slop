import json,os,shutil,sys,glob; sys.path[:0]=['.']
import numpy as np; from PIL import Image
if __name__=='__main__':
    import studio_post as PO, finish_kit as K, episode as EP
    P=json.load(open('stories/booth_four_studio/plan.json',encoding='utf-8')); s=[q for q in P['shots'] if q['id']=='c6'][0]; m=s['mood'] if s['mood'] in K.MOODF else PO.MOOD.get(s['mood'],'any'); new=open('work/ix_c6.txt').read().strip()
    old=[os.path.basename(os.path.dirname(os.path.dirname(p))) for p in sorted(glob.glob('work/*/final/0143.png'),key=os.path.getmtime) if len(os.listdir(os.path.dirname(p)))==4][-1]
    for name,c,F in (('key .83',new,(180,210)),('key .91',old,(180,252))):
        for k in (0,3,4,6,8):
            shutil.rmtree('work/gr',ignore_errors=True); os.makedirs('work/gr/raw'); EP.soften({i+1:f'work/{c}/final/{f:04d}.png' for i,f in enumerate(F)},'work/gr/raw',len(F),k); PO.finish('work/gr/raw','work/gr/done',[],s['mood'],[],24)
            for i,f in enumerate(F): q=K.check([f'work/gr/done/{i+1:05d}.png'],track=PO.still_track(f'work/{c}/track.json',f),mood=m,workers=1); print('SOFT',name,c,'k',k,'f',f,[round(x['value'],3) for x in q['problems'] if 'skin' in x['what']] or 'ok','whole',np.asarray(Image.open(f'work/gr/done/{i+1:05d}.png').convert('RGB')).mean().round(1))
