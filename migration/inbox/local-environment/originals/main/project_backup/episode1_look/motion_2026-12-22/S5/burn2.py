import sys,os,shutil,glob,json; sys.path.insert(0,'.')
import finish_kit as K, studio_post as PO
if __name__=='__main__':
    a,b='work/nb/raw','work/nb/done'; shutil.rmtree('work/nb',ignore_errors=True); os.makedirs(a)
    F=[1,3,12,24,28,29,30,31,32,33,45,90,130,170]
    for i,f in enumerate(F): shutil.copyfile(f'episode/c5/raw/{f:04d}.png',f'{a}/{i+1:04d}.png')
    s=next(q for q in json.load(open('stories/booth_four_studio/plan.json',encoding='utf-8'))['shots'] if q['id']=='c5')
    PO.finish(a,b,[],s.get('look',s['mood']),[],24)
    r=K.check(b,mood='rush',workers=4); v=[(F[(q.get('frame',q.get('f')) or 1)-1],round(q['value'],4)) for q in r['problems'] if q['what'].startswith('skin, paper')]; print('BARE',v)
