"""card12_render.py SHOT:A-B:STEP .. : Snow Day without the biology cards. From the film's own Blender scene, for each picture: where the cards are (m0001.png, white, their outline seen by the camera) and the same place without them (p0001.png)"""
import sys,os; JOBS=sys.argv[1:]; os.chdir('/tmp/e12'); sys.path[:0]=['.','/tmp/st2/scripts/lib']; sys.argv=['shots.py']
import manifest as M; Ep=M.Episode; M.Episode=lambda n:Ep('ep12cards')      # the table as it was filmed
import bpy,time,shots as SH,plan; from PIL import Image,ImageDraw; from bpy_extras.object_utils import world_to_camera_view as wc; from mathutils import Vector
s,R,ST=JOBS[0].split(':'); PCT=int(os.environ.get('PCT','100')); n,off,b=plan.info(s); S=SH.Shot(SH.KIND.get(s,'room')); S.len=n/plan.FPS; S.off,S.b=off,b; SH.ALL[s](S); sc=bpy.context.scene; S.at(0); D=f'/tmp/vo/card/{s}'; os.makedirs(D,exist_ok=True)
base=lambda o:o.name.split('.')[0].rstrip('0123456789'); roots=[o for o in bpy.data.objects if base(o) in('fcg','cd','ce')]; own={q for o in roots for q in (o,*o.children_recursive)}
r=sc.render; c=sc.cycles; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,PCT; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGB'; r.use_persistent_data=True; c.device='CPU'; r.threads_mode='FIXED'; r.threads=1; c.samples=int(os.environ.get('N','12')); c.use_denoising=True; c.max_bounces=3
def hull(P):
    P=sorted(set(P)); x=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); H=[]
    for Q in (P,P[::-1]):
        L=[]
        for p in Q:
            while len(L)>1 and x(L[-2],L[-1],p)<=0: L.pop()
            L.append(p)
        H+=L[:-1]
    return H
hide=lambda *a:[setattr(o,'hide_render',True) for o in own]; hide(); S.hooks.append(hide); a,z=(int(x) for x in R.split('-')); t0=time.time(); k=0
for f in range(a,z+1,int(ST)):
    if os.path.exists(f'{D}/p{f:04d}.png') and os.environ.get('SKIP'): continue
    S.at((f-1)/30); hide(); bpy.context.view_layer.update(); m=Image.new('L',(1080,1920)); d=ImageDraw.Draw(m)
    for o in roots:
        P=[wc(sc,sc.camera,q.matrix_world@Vector(v)) for q in (o,*o.children_recursive) if q.type=='MESH' for v in q.bound_box]; P=[(round(p.x*1080,1),round((1-p.y)*1920,1)) for p in P if p.z>0]; len(P)>2 and d.polygon(hull(P),fill=255)
    m.save(f'{D}/m{f:04d}.png'); bb=m.getbbox()
    if not bb: continue
    p=int(os.environ.get('PAD','46')); r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x=max(0,bb[0]-p)/1080,min(1080,bb[2]+p)/1080; r.border_min_y,r.border_max_y=1-min(1920,bb[3]+p)/1920,1-max(0,bb[1]-p)/1920; r.filepath=f'{D}/p{f:04d}.png'; bpy.ops.render.render(write_still=True); k+=1
print(s,R,k,'plates',round(time.time()-t0),'DONE',flush=True)
