import plan,sys,os,time,json,math,random
_H=os.path.dirname(os.path.abspath(__file__)); _R=_H if os.path.exists(_H+"/characters_and_sets") else next((q for q in (os.path.abspath(_H+"/"+"../"*k) for k in range(1,9)) if os.path.exists(q+"/characters_and_sets")),"/home/user/Beautiful-AI-Slop"); os.environ.setdefault("BRICK_WORK","/tmp/bw" if os.name!="nt" else _H+"/bw"); sys.path.insert(0,_R+"/characters_and_sets")
from PIL import ImageFont,Image,ImageDraw
_tt=ImageFont.truetype; IB=_H+"/fonts/Inter-Bold.otf"; IX=_H+"/fonts/Inter-ExtraBold.otf"; SF=_H+"/fonts/LiberationSerif-Bold.ttf"
ImageFont.truetype=lambda font=None,size=10,*a,**k: _tt((SF if "georgia" in str(font) else IX if "ariblk" in str(font) else IB) if str(font).startswith('C:') or not os.path.exists(str(font)) else font,size,*a,**k)
import load_kit as L
from load_kit import *
from mathutils import Vector as Ve, Matrix
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path+=[HERE+"/places",HERE+"/cast"]
import places_ep5 as P5, places_ep6 as P6, places_ep7 as P7, places_ep8 as P8
import cast_ep7 as C7; C6=C7.C6; C5=C7.C5; C7.TEX=L.PICTURES
rad=math.radians; V=lambda *a:Ve(a); RD=lambda *a:tuple(rad(q) for q in a); SCR=HERE+"/scr/%s.png"
sm=lambda x:(lambda u:u*u*(3-2*u))(max(0.,min(1.,x))); mix=lambda a,b,u:a+(b-a)*u
def place(kind):
    if kind=="room": PL.night_windows(); return SK.restaurant(mood="evening",focus="booth4_leo")
    if kind=="kitchen": return P8.kitchen()
    if kind=="street": return P7.street()
class Shot:
    PLACE={}
    def __init__(s,kind="room"):
        s.cam,s.tgt=L.begin((540,960)); s.sc=bpy.context.scene; s.kind=kind; s.S=place(kind) if kind else None; s.P={}; s.F={}; s.C=[]; s.hooks=[]; s.off=0.; s.b={}; s.env=[o for o in bpy.data.objects if o.type in ("MESH","CURVE","FONT","SURFACE") and not o.hide_viewport]; [setattr(o,"hide_viewport",True) for o in s.env]      # the set sleeps while the figures are posed (much faster)
    def wake(s):
        for o in s.env: o.hide_viewport=o.hide_render
        s.env=[]; A.upd()
    def light(s,eye,at,faces=(),keep=()):
        s.wake()
        if s.kind=="street": SK.light(s.S["rest"],eye,at); return
        SK.light(s.S,eye,at) if s.kind in ("room","late") else None
        if s.kind in ("room","late"): print("HID",str(SK.clear_view(s.S,[V(*eye)],[V(*q) for q in faces],keep=keep))[:300])
    def face_light(s,f,eye,e=110,side=1): return P7.facelight(s.S,f,eye,e,side)
    def pose(s,f,t): A.upd(); s.P.setdefault(f.name,(f,[]))[1].append((t,A.snap(f)))
    def face(s,f,t,mood,vis=None,gaze=(0,0),lid=0.): s.F.setdefault(f.name,(f,[]))[1].append((t,mood,vis,gaze,lid))
    def camk(s,t,eye,at,lens=50): s.C.append((t,V(*eye),V(*at),lens))
    def at(s,t):
        if s.env: s.wake()
        for f,ks in s.P.values():
            ks.sort(key=lambda k:k[0]); a=[k for k in ks if k[0]<=t] or ks[:1]; b=[k for k in ks if k[0]>t]
            A.load(f,A.blend(a[-1][1],b[0][1],sm((t-a[-1][0])/(b[0][0]-a[-1][0])))) if b and a[-1] is not b[0] else A.load(f,a[-1][1])
        for f,ks in s.F.values():
            ks.sort(key=lambda k:k[0]); k=([k for k in ks if k[0]<=t+1e-6] or ks[:1])[-1]
            if getattr(f,"_k",0)!=k: v=k[2]; leo=f.cid=="TEEN"; v=None if v in (None,"MBP") else (round(CF.VISEMES[v][0]*.85,3),min(CF.VISEMES[v][1],.1 if leo else .3)); f.show(k[1],v,lid=k[4],gaze=k[3],smile=-2.6 if leo and k[1] not in ("smile","satisfied") else 1. if k[1] in ("smile","satisfied") else -1.); f._k=k
        if s.C:
            a=[k for k in s.C if k[0]<=t] or s.C[:1]; b=[k for k in s.C if k[0]>t]; a=a[-1]; u=sm((t-a[0])/(b[0][0]-a[0])) if b else 0; b=b[0] if b else a
            s.cam.location=a[1].lerp(b[1],u); s.tgt.location=a[2].lerp(b[2],u); s.cam.data.lens=mix(a[3],b[3],u)
            if t>=s.b.get('punch',99): s.cam.data.lens*=s.b['zoom']; s.tgt.location=s.tgt.location+V(*s.b['aim'])   # tighter picture inside a long shot
            for T,k in s.b.get('snaps',()): s.cam.data.lens*=1+k*(1-(1-min(1,max(0,(t-T)/.18)))**3)      # fast zoom on to a punchline
            for T,px in s.b.get('hits',()):      # damped shake on an impact, px of the 1080x1920 picture
                n=round(t*30)-round(T*30)      # steps from picture to picture: a shake inside one exposure doubles every edge
                if 0<=n<5: d=s.tgt.location-s.cam.location; q=px*(1-n/5)*d.length/(s.cam.data.lens/36*1920); r=d.cross(V(0,0,1)).normalized(); s.tgt.location=s.tgt.location+r*(q*math.cos(n*2.5))+r.cross(d).normalized()*(-q*.8*math.cos(n*2.5+.6))
        for h in s.hooks: h(t)
        A.upd()
    def render(s,name,only,pct=50,samples=6):
        r=s.sc.render; c=s.sc.cycles; c.device="CPU"; r.use_persistent_data=True; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=1; c.adaptive_threshold=.1; c.samples=samples; c.use_denoising=True; r.use_motion_blur=False; r.resolution_x,r.resolution_y,r.resolution_percentage=540,960,pct; r.image_settings.file_format="PNG"; r.image_settings.compression=15
        d=f"{HERE}/frames/{name}"; os.makedirs(d,exist_ok=True); t0=time.time()
        for i in only: s.at((i-1)/plan.FPS); r.filepath=f"{d}/k{i:04d}.png"; bpy.ops.render.render(write_still=True)
        print("DONE",name,round(time.time()-t0),flush=True)
