import sys; sys.path.insert(0,'.')
import finish_kit as K
if __name__=='__main__':
    r=K.check('episode/c4a/done',track='episode/c4a/track.json',mood='rush',workers=4)
    v=[(q.get('frame',q.get('f')),round(q['value'],3)) for q in r['problems'] if q['what'].startswith('face cut off')]
    print(v[::6]); print(max(v,key=lambda x:x[1]), min(v,key=lambda x:x[1]), sum(x[1]>.1168+1e-3 for x in v),'frames above the still')
