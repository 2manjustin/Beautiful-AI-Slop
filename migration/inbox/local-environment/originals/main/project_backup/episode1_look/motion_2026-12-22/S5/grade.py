import sys,json,os,shutil; sys.path[:0]=['.']
from PIL import Image
if __name__=='__main__':
    import studio_post as PO, finish_kit as K
    c=sys.argv[1]; F=[int(x) for x in sys.argv[2].split(',')]; x0,x1,y0,y1=map(float,sys.argv[3].split(',')); d='work/'+open(f'work/ix_{c}.txt').read().strip(); P=json.load(open('stories/booth_four_studio/plan.json',encoding='utf-8')); s=[q for q in P['shots'] if q['id']==c][0]
    t='work/gr'; shutil.rmtree(t,ignore_errors=True); os.makedirs(t+'/raw'); [shutil.copyfile(f'{d}/final/{f:04d}.png',f'{t}/raw/{f:04d}.png') for f in F]; PO.finish(t+'/raw',t+'/done',[],s['mood'],[],24)
    m=s['mood'] if s['mood'] in K.MOODF else PO.MOOD.get(s['mood'],'any')
    I=[]
    for f in F:
        tr=PO.still_track(f'{d}/track.json',f); q=K.check([f'{t}/done/{f:05d}.png'],track=tr,mood=m,workers=1); print('FR',f,[(x['what'],round(x['value'],4)) for x in q['problems']]); I.append(Image.open(f'{t}/done/{f:05d}.png').convert('RGB'))
    q=K.check([f'../approved_stills/{c[1:]}.png'],track=PO.still_track(f'{d}/track.json',s['still']),mood=m,workers=1); print('STILL',s['still'],[(x['what'],round(x['value'],4)) for x in q['problems']])
    W,H=I[0].size; bx=(int(x0*W),int(y0*H),int(x1*W),int(y1*H)); I+= [Image.open(f'../approved_stills/{c[1:]}.png').convert('RGB').resize((W,H))]; w,h=bx[2]-bx[0],bx[3]-bx[1]; S=Image.new('RGB',(w*len(I),h)); [S.paste(i.crop(bx),(k*w,0)) for k,i in enumerate(I)]; S.thumbnail((2200,2200)); S.save('work/ov.jpg',quality=93)
