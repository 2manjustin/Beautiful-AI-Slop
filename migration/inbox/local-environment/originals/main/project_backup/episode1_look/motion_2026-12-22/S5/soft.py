import sys,os,shutil,json; sys.path.insert(0,'.')
import numpy as np, finish_kit as K, studio_post as PO
from PIL import Image
if __name__=='__main__':
    s=next(q for q in json.load(open('stories/booth_four_studio/plan.json',encoding='utf-8'))['shots'] if q['id']=='c4b'); T=json.load(open('episode/c4b/track.json')); F=[1,12,24,36,48]
    for k in (0,4,7,10):
        a,b=f'work/nb/s{k}',f'work/nb/d{k}'; shutil.rmtree(a,ignore_errors=True); shutil.rmtree(b,ignore_errors=True); os.makedirs(a)
        for i,f in enumerate(F):
            v=np.asarray(Image.open(f'episode/c4b/raw/{f:04d}.png').convert('RGB')).astype(np.float32); m=v.max(2,keepdims=True); u=np.clip((m-190)/65,0,1); Image.fromarray(np.uint8(np.clip(v*(m-k*u*u*(3-2*u))/np.maximum(m,1)+.5,0,255))).save(f'{a}/{i+1:04d}.png')
        PO.finish(a,b,[],s['mood'],[],24); t={**T,'faces':{n:{str(i+1):d[str(f)] for i,f in enumerate(F)} for n,d in T['faces'].items()}}
        r=K.check(b,track=t,mood='rush',workers=3); print('SOFT',k,[(q.get('frame',q.get('f')),q['what'][:26],round(q['value'],4)) for q in r['problems'] if 'CUSTOMER4' in q['what']])
