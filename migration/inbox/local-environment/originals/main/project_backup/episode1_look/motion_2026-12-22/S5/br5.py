import sys, json, glob; sys.path.insert(0,'.')
import finish_kit as K
if __name__=='__main__':
    c,m=sys.argv[1:3]; m=m if m in K.MOODF else 'any'
    r=K.check(f'work/part_{c}/done',track=f'work/part_{c}/track.json',mood=m,workers=4); print('CLIP',r['floor'],{w:v['count'] for w,v in r['summary'].items()},[(q['what'],q['value'],q['limit']) for q in r['problems']][:6])
    import studio_post as PO
    t=PO.still_track(f'work/part_{c}/track.json',1); r=K.check([f'../approved_stills/{c[1:]}.png'],track=t,mood=m,workers=1); print('STILL',r['floor'],[(q['what'],q['value'],q['limit']) for q in r['problems']])
