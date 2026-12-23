import json,numpy as np,sys; sys.path[:0]=['.']
from PIL import Image
import finish_kit as K, studio_post as PO
if __name__=='__main__':
    A=lambda p: np.asarray(Image.open(p).convert('L').resize((135,240))).astype(float)[60:190]
    s=A('../approved_stills/3b.png'); D=[(round(float(np.abs(A(f'episode/c3b/raw/{f:04d}.png')-s).mean()),2),f) for f in range(1,81)]; print('nearest frames',sorted(D)[:4])
    P=json.load(open('stories/booth_four_studio/plan.json',encoding='utf-8')); q=[x for x in P['shots'] if x['id']=='c3b'][0]; print('plan still frame',q['still'],'mood',q['mood'])
    T=json.load(open('episode/c3b/track.json')); print({n:(list(d)[:2],list(d)[-1]) for n,d in T['faces'].items()})
    m=q['mood'] if q['mood'] in K.MOODF else PO.MOOD.get(q['mood'],'any')
    for f in dict.fromkeys([q['still'],*[f for _,f in sorted(D)[:4]],40,80]):
        t=PO.still_track('episode/c3b/track.json',f); print(f,t['faces'],[(x['what'],round(x['value'],4)) for x in K.check(['../approved_stills/3b.png'],track=t,mood=m,workers=1)['problems']])
