import sys; sys.path.insert(0,'.')
import finish_kit as K, json
if __name__=='__main__':
    m='rush' if 'rush' in K.MOODF else 'any'
    for p in ('../approved_stills/4c.png','../S1/final/4c.png','../S1/final/4c_r1.png','episode/c4c/done/00001.png','episode/c4c/done/00060.png','episode/c4c/done/00118.png'):
        r=K.check([p],mood=m,workers=1); print(p,r['floor'],[(q['what'],q.get('value'),q.get('limit')) for q in r['problems']])
