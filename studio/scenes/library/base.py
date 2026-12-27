"""base.py: what every episode of Corner Booth to Yale starts from: the figure kit, the rooms of Episodes 4 to 8, the cast, and Shot (one shot: room, poses, faces, camera, light).
An episode's shots.py begins with `from moves import *`. See ../README.md. This is Episode 11's lib.py with the paths taken out."""
import sys, os, time, json, math, random
LIBRARY = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(LIBRARY + "/../../..")
os.environ.setdefault("BRICK_WORK", os.path.join(os.path.expanduser("~"), ".brick_work")); sys.path.insert(0, REPO + "/characters_and_sets")
from PIL import ImageFont, Image, ImageDraw
_tt = ImageFont.truetype; IB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"; IX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; SF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
if not os.path.exists(IB): IB = IX = SF = "C:/Windows/Fonts/arialbd.ttf"
ImageFont.truetype = lambda font=None, size=10, *a, **k: _tt((SF if "georgia" in str(font) else IX if "ariblk" in str(font) else IB) if str(font).startswith("C:") or not os.path.exists(str(font)) else font, size, *a, **k)      # signs look the same on every computer that has these fonts
import load_kit as L
from load_kit import *
from mathutils import Vector as Ve, Matrix
import numpy as np
from set_kit import hexc
HERE = os.path.abspath(os.environ.get("FILM_SCENES") or os.getcwd())      # the episode's scene folder (load_kit has a HERE of its own)
sys.path += [LIBRARY + "/places", LIBRARY + "/cast"]
import places_ep5 as P5, places_ep6 as P6, places_ep7 as P7, places_ep8 as P8
import cast_ep7 as C7; C6 = C7.C6; C5 = C7.C5; C7.TEX = L.PICTURES; PA = P7.PA


class _Pictures:
    """SCR % "name" = the episode's own picture scr/name.png, else the one of the library"""
    def __mod__(s, n): p = f"{HERE}/scr/{n}.png"; return p if os.path.exists(p) or not os.path.exists(f"{LIBRARY}/scr/{n}.png") else f"{LIBRARY}/scr/{n}.png"
    def __add__(s, x): return HERE + "/scr/%s.png" + x


SCR = _Pictures()
TZ = 1.84; CT = 2.16      # table top of the booth, counter top
RY = -28.6; SX = -17.5      # the street's lane, and where the traffic light hangs
rad=math.radians; V=lambda *a:Ve(a); RD=lambda *a:tuple(rad(q) for q in a)
sm=lambda x:(lambda u:u*u*(3-2*u))(max(0.,min(1.,x))); mix=lambda a,b,u:a+(b-a)*u
try: FPS = getattr(__import__("plan"), "FPS", 24)      # pictures per second of the episode
except ImportError: FPS = 24
LIFE = getattr(sys.modules.get("plan"), "LIFE", False)      # acted movement between the poses, see acting.py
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
        SK.light(s.S,eye,at) if s.kind=="room" else None
        if s.kind=="room": print("HID",str(SK.clear_view(s.S,[V(*eye)],[V(*q) for q in faces],keep=keep))[:300])
    def face_light(s,f,eye,e=110,side=1): return P7.facelight(s.S,f,eye,e,side)
    def pose(s,f,t): A.upd(); s.P.setdefault(f.name,(f,[]))[1].append((t,A.snap(f)))
    def face(s,f,t,mood,vis=None,gaze=(0,0),lid=0.): s.F.setdefault(f.name,(f,[]))[1].append((t,mood,vis,gaze,lid))
    def camk(s,t,eye,at,lens=50): s.C.append((t,V(*eye),V(*at),lens))
    def at(s,t):
        if s.env: s.wake()
        live=LIFE and not getattr(s,"still",False)
        if live and not hasattr(s,"actors"): import acting; s.actors={n:acting.Actor(f,ks,s.F.get(n,(f,[]))[1]) for n,(f,ks) in s.P.items()}
        for n,(f,ks) in s.P.items():
            if live: A.load(f,s.actors[n].state(t)); continue
            ks.sort(key=lambda k:k[0]); a=[k for k in ks if k[0]<=t] or ks[:1]; b=[k for k in ks if k[0]>t]
            A.load(f,A.blend(a[-1][1],b[0][1],sm((t-a[-1][0])/(b[0][0]-a[-1][0])))) if b and a[-1] is not b[0] else A.load(f,a[-1][1])
        for n,(f,ks) in s.F.items():
            ks.sort(key=lambda k:k[0]); k=([k for k in ks if k[0]<=t+1e-6] or ks[:1])[-1]
            if live and n in s.actors: k=(*k[:4],s.actors[n].lid(round(t*FPS)/FPS,k[1],k[4]))
            if getattr(f,"_k",0)!=k: v=k[2]; leo=f.cid=="TEEN"; v=None if v in (None,"MBP") else (round(CF.VISEMES[v][0]*.85,3),min(CF.VISEMES[v][1],.1 if leo else .3)); f.show(k[1],v,lid=k[4],gaze=k[3],smile=-2.6 if leo and k[1] not in ("smile","satisfied") else 1. if k[1] in ("smile","satisfied") else -1.); f._k=k
        if s.C:
            a=[k for k in s.C if k[0]<=t] or s.C[:1]; b=[k for k in s.C if k[0]>t]; a=a[-1]; u=sm((t-a[0])/(b[0][0]-a[0])) if b else 0; b=b[0] if b else a
            s.cam.location=a[1].lerp(b[1],u); s.tgt.location=a[2].lerp(b[2],u); s.cam.data.lens=mix(a[3],b[3],u)
        for h in s.hooks: h(t)
        A.upd()
    def render(s,name,only,pct=50,samples=6):
        r=s.sc.render; c=s.sc.cycles; c.device="CPU"; r.use_persistent_data=True; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=1; c.adaptive_threshold=.1; c.samples=samples; c.use_denoising=True; r.use_motion_blur=False; r.resolution_x,r.resolution_y,r.resolution_percentage=540,960,pct; r.image_settings.file_format="PNG"; r.image_settings.compression=15
        d=f"{HERE}/frames/{name}"; os.makedirs(d,exist_ok=True); t0=time.time()
        for i in only: s.at((i-1)/FPS); r.filepath=f"{d}/k{i:04d}.png"; bpy.ops.render.render(write_still=True)
        print("DONE",name,round(time.time()-t0),flush=True)
