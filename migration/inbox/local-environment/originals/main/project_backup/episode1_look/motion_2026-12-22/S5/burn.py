import sys,json; sys.path.insert(0,'.')
import finish_kit as K, studio_post as PO
if __name__=='__main__':
    tr='episode/c5/track.json'; w='skin, paper or table burnt (above 245)'
    r=K.check('episode/c5/done',track=tr,mood='rush',workers=4); v=[(q.get('frame',q.get('f')),round(q['value'],4)) for q in r['problems'] if q['what']==w]
    print('NO-OVERLAY LIMIT: frames',len(v),'worst',max(v,key=lambda x:x[1]) if v else None,'first',v[:6])
    print('LIMIT over .0165:',[x for x in v if x[1]>.0165],'| f1-30:',[x[1] for x in v[:30]])
    q=K.check(['../approved_stills/5.png'],track=PO.still_track(tr,1),mood='rush',workers=1); print('STILL',[(p['what'],round(p['value'],4),p['limit']) for p in q['problems']])
