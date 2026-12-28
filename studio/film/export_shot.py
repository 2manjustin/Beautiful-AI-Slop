"""export_shot.py SHOT:FRAMES:LINESTART OUT_DIR [subN:SHUTTER]   needs FILM_SCENES = folder with the episode's shots.py and plan.py (else the current folder)
  KEEPKEY=1 keeps the light reference picture, KEYONLY=1 makes only that, REFAT=n takes the sleeve colours from moment n
  one finished Blender shot -> plain files Roblox Studio can build from (nothing is uploaded, the .blend is never saved).
OUT/key.png (light reference), OUT/scene.json + OUT/blob.bin: meshes, baked colours, lights, camera and every frame's positions."""
import bpy,sys,os,json,math,time,glob,re,hashlib
import numpy as np
from mathutils import Matrix,Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from unwrap import unwrap;import bakecache
T0=time.time();src,out=sys.argv[1],os.path.abspath(sys.argv[2]);os.makedirs(out,exist_ok=True)
sys.path.insert(0,os.path.abspath(os.environ.get('FILM_SCENES') or os.getcwd()));os.chdir(sys.path[0]);import shots as SH
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scenes'));import fastkit;fastkit.on()      # hands and light guests come from disk when they were made before
sid,nf_,off_=src.split(':');SHOT=SH.Shot(SH.KIND.get(sid,'room')) if hasattr(SH,'KIND') else SH.Shot();FPS=getattr(__import__('plan'),'FPS',24);SHOT.len=int(nf_)/FPS;SHOT.off=float(off_);SHOT.b=__import__("plan").info(sid)[2];SH.ALL[sid](SHOT);SHOT.sc.frame_start,SHOT.sc.frame_end=1,int(nf_);SHOT.at(0);FACE={}
def facepic(o):
    m=o.data.materials[0] if o.data.materials else None;n=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),None) if m and m.use_nodes else None
    return bpy.path.abspath(n.image.filepath) if n and n.image else None
S=bpy.context.scene
VL=bpy.context.view_layer;cam=S.camera;MAXT=19000
# TM = the moments that become pictures. Third argument: a frame number (one picture), or subN:SHUTTER = N moments inside every frame, averaged later (motion blur)
TM=[float(f) for f in range(S.frame_start,S.frame_end+1)];ar=sys.argv[3] if len(sys.argv)>3 else '';NS=1
if ar.startswith('sub'): NS,sh=int(ar[3:].split(':')[0]),float(ar.split(':')[1]);TM=[min(max(f+((k+.5)/NS-.5)*sh,S.frame_start),S.frame_end) for f in TM for k in range(NS)]
elif ar: TM=[float(ar)]
N=len(TM);F0,F1=0,N-1
def FS(i): SHOT.at((TM[i]-1)/FPS);bpy.context.view_layer.update()
say=lambda *a:print(f'{time.time()-T0:6.1f}',*a,flush=True)
# faces: the kit makes a new face object for every expression. Paint them all once, keep ONE object per figure and only swap its picture
def oneface(f):
    memo={};orig=f.show
    def paint(*a,**k):
        k_=repr((a,sorted(k.items())))
        if k_ not in memo: orig(*a,**k);memo[k_]=facepic(f.faces[('shown',False)][0])
    f.show=paint;return memo
FG=[f for f,_ in SHOT.F.values()];ME=[oneface(f) for f in FG]
for f in FG: f._k=0
if any('.show(' in l for l in open(SH.__file__)):      # a hook may change a face too: go through everything
    for i in range(N): FS(i)
else:      # only the faces, without moving the whole scene
    rest=SHOT.P,SHOT.hooks,SHOT.C;SHOT.P,SHOT.hooks,SHOT.C={},[],[]
    for i in range(N): SHOT.at((TM[i]-1)/FPS)
    SHOT.P,SHOT.hooks,SHOT.C=rest
for f,memo in zip(FG,ME):
    o=f.faces[('shown',False)][0]
    for x in [x for x in S.objects if x!=o and x.name.startswith(f.name+'_shown')]: bpy.data.objects.remove(x,do_unlink=True)
    o.hide_render=o.hide_viewport=False;nd=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    def show(*a,memo=memo,nd=nd,**k): nd.image=bpy.data.images.load(memo[repr((a,sorted(k.items())))],check_existing=True)
    f.show=show;f._k=0
say('faces',[len(m) for m in ME])
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],np.float64)            # Blender z-up -> Roblox y-up
SKIP=re.compile(r'halo|pool_|_pool|haze|volume',re.I)
def vis(o): return not o.hide_render and o.type in('MESH','CURVE','FONT','SURFACE') and not SKIP.search(o.name)
LENS=[]
for f in range(F0,F1+1): FS(f);LENS.append(cam.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.lens)
KEY=out+'/key.png'
if not(os.environ.get('KEEPKEY') and os.path.exists(KEY)):      # the Blender picture that the Roblox lamps are matched to (small is enough: film.py reads it at 135x240)
    r=S.render;c=S.cycles;c.device='CPU';c.samples=32;c.use_denoising=True;c.max_bounces=4;r.use_motion_blur=False;r.resolution_x,r.resolution_y,r.resolution_percentage=270,480,100;r.image_settings.file_format='PNG';FS(N//2);r.filepath=KEY;bpy.ops.render.render(write_still=True);say('key picture')
if os.environ.get('KEYONLY'): sys.exit(0)
FS(F0);H=math.atan(18/min(LENS));HW=math.atan(math.tan(H)*1080/1920)
def seen(cm,c,r):
    p=cm.inverted()@c;x,y,z=p.x,p.y,-p.z
    if z<-r: return False
    return abs(x)*math.cos(HW)-z*math.sin(HW)<r and abs(y)*math.cos(H)-z*math.sin(H)<r
# ---- every frame: matrices, visibility, camera, lights; vertices of deforming objects
def deform(o):
    d=o.data
    return bool(getattr(d,'shape_keys',None)) or any(m.type in('HOOK','ARMATURE','LATTICE','SOFT_BODY','CLOTH','CAST','WAVE','SIMPLE_DEFORM','SHRINKWRAP') for m in o.modifiers)
objs=[o for o in S.objects if o.type in('MESH','CURVE','FONT','SURFACE') and not SKIP.search(o.name) and o.visible_camera]
say('hidden from camera',[o.name for o in S.objects if o.type=='MESH' and not o.visible_camera and not o.hide_render][:12])
mats={};hid={};cams=[];lights=[];focus=[];keep=set()
def look(o,dg):
    e=o.evaluated_get(dg);b=[e.matrix_world@Vector(x) for x in e.bound_box];c=sum(b,Vector())/8;return c,max((x-c).length for x in b)
for f in range(F0,F1+1):
    FS(f);dg=bpy.context.evaluated_depsgraph_get();cm=cam.evaluated_get(dg).matrix_world.copy();cams.append(cm)
    d=cam.data.dof;focus.append(((d.focus_object.evaluated_get(dg).matrix_world.translation-cm.translation).length if d.focus_object else d.focus_distance))
    for o in objs:
        if '_shown' in o.name: FACE.setdefault(o.name,[]).append(facepic(o))
        e=o.evaluated_get(dg);mats.setdefault(o.name,[]).append(e.matrix_world.copy());hid.setdefault(o.name,[]).append(bool(o.hide_render or not o.visible_get(view_layer=VL) and o.hide_viewport))
        q=mats[o.name]      # a part that hides or moves can be in the picture for a moment only (flash, pop-up): look every time, else every 6th picture
        if o.name not in keep and not hid[o.name][-1] and (f in(F0,F1) or (f-F0)%(6*NS)==0 or any(hid[o.name]) or len(q)>1 and (q[-1].translation-q[-2].translation).length>.02):
            c,r=look(o,dg)
            if seen(cm,c,r*1.05+.05): keep.add(o.name)
objs=[o for o in objs if o.name in keep];say('objects in view',len(objs),'of',len(mats))
FS((F0+F1)//2);dg=bpy.context.evaluated_depsgraph_get()
def who(o):      # lamps that only light a character: where that character is
    c=o.light_linking.receiver_collection
    if not c: return {}
    R=[x for x in c.all_objects if x.type=='MESH' and not x.hide_render]
    if not R or len(R)>.6*len([x for x in S.objects if x.type=='MESH']) or c.name.endswith('noceil'): return {}
    p=np.array([list(C@np.array(x.evaluated_get(dg).matrix_world@v)) for x in R for v in [Vector(b) for b in x.bound_box]]);v=np.array([seen(cams[(F1-F0)//2],Vector((q[0],-q[2],q[1])),.1) for q in p])
    if v.sum()<8: return {}
    p=p[v];lo,hi=np.percentile(p,5,axis=0),np.percentile(p,95,axis=0);return dict(who=c.name,wc=((lo+hi)/2).tolist(),wr=float(np.linalg.norm(hi-lo)/2))
for o in S.objects:
    if o.type=='LIGHT' and not o.hide_render:
        l=o.data;m=o.matrix_world;lights.append(dict(name=o.name,type=l.type,energy=l.energy,color=list(l.color),pos=list(C@np.array(m.translation)),dir=list(C@np.array(-m.col[2].xyz.normalized())),size=getattr(l,'size',0),spot=math.degrees(getattr(l,'spot_size',0)),links=bool(o.light_linking.receiver_collection),**who(o)))
# short-range helper lamps around each lit character (Roblox has no light linking)
seenw={}
for l in lights:
    if 'who' in l and l['who'] not in seenw: seenw[l['who']]=(l['wc'],l['wr'])
uq=[]
for c,rr in seenw.values():
    if all(np.linalg.norm(np.array(c)-np.array(x))>.8 for x,_ in uq): uq.append((c,rr))
cp=C@np.array(cams[(F1-F0)//2].translation)
for n,(c,rr) in enumerate(uq[:3]):
    c=np.array(c);z=cp-c;z[1]=0;z/=max(np.linalg.norm(z),1e-6);x=np.cross([0,1,0],z)
    for k,(a,b,h) in dict(front=(0,1,.35),left=(-1,.45,.35),right=(1,.45,.35),top=(0,.35,1.1)).items():
        v=x*a+z*b+np.array([0,h,0]);v/=np.linalg.norm(v);R_=min(max(rr,1.2),2.6);p=c+v*R_*2.1;lights.append(dict(name=f'near_{k}_{n}',type='AREA',energy=60,color=[1,.9,.78],pos=p.tolist(),dir=(-v).tolist(),size=2,spot=0,links=True,who='near',wc=c.tolist(),wr=R_))
FS(F0);dg=bpy.context.evaluated_depsgraph_get()
# ---- materials: constant ones go to a palette, all others are baked
def info(m):
    if not m or not m.use_nodes: return dict(kind='const',rgb=(.8,.8,.8),rough=.5,metal=0,emit=0,alpha=1)
    p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None);em=next((n for n in m.node_tree.nodes if n.type=='EMISSION'),None)
    ou=next((n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None);sf=ou.inputs['Surface'].links[0].from_node if ou and ou.inputs['Surface'].is_linked else None
    if sf and sf.type=='EMISSION': p=None;em=sf
    if sf and sf.type=='MIX_SHADER':
        k=[l.from_node for i in sf.inputs[1:] for l in i.links]
        if {x.type for x in k}=={'BSDF_TRANSPARENT','EMISSION'}:
            em=next(x for x in k if x.type=='EMISSION');p=None
            if not em.inputs[0].is_linked: return dict(kind='bake',glow=1,puff=1,rgb=tuple(em.inputs[0].default_value[:3]),rough=.9,metal=0,emit=float(em.inputs[1].default_value) or .7,alpha=1,emit_rgb=(1,1,1))      # soft cloud: steam, flour
    if not p and em and em.inputs[0].is_linked: return dict(kind='bake',glow=1,view=1,rgb=(1,1,1),rough=.6,metal=0,emit=float(em.inputs[1].default_value) if not em.inputs[1].is_linked else 1.,alpha=1,emit_rgb=(1,1,1))      # coloured glow such as flames
    if not p:
        return dict(kind='const',rgb=tuple(em.inputs[0].default_value[:3]) if em else (.8,.8,.8),rough=.5,metal=0,emit=float(em.inputs[1].default_value) if em else 0,alpha=1 if em else 0)
    I=p.inputs;g=lambda k,d:d if I[k].is_linked else I[k].default_value;tex=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image];seq=next((n for n in tex if n.image.source=='SEQUENCE'),None)
    e=float(g('Emission Strength',1.0));ec=I['Emission Color'];el=max(ec.default_value[:3]) if not ec.is_linked else 1
    d=dict(kind='const',rgb=tuple(I['Base Color'].default_value[:3]),rough=float(g('Roughness',.5)),metal=float(g('Metallic',0.)),emit=e*el if e>0 else 0,alpha=float(g('Alpha',1.)),emit_rgb=tuple(ec.default_value[:3]))
    if float(g('Transmission Weight',0.))>.5: d['alpha']=min(d['alpha'],.72 if max(d['rgb'])-min(d['rgb'])>.3 else .25)
    if m.name.startswith('e_skin_red_'): d.update(kind='grad',mat=m.name)
    elif I['Alpha'].is_linked and not tex:
        d.update(kind='const',alpha=1.) if m.name.startswith('jt8') else d.update(kind='bake',soft=1,view=1,puff=1,emit=max(d['emit'],.25))
    elif d['metal']>.5 and re.search('foil',m.name): d.update(kind='bake',lit=1,view=1)
    elif I['Alpha'].is_linked and tex: d.update(kind='alphaimg',seq=bool(seq),image=(seq or tex[0]).image,node=(seq or tex[0]))
    elif I['Base Color'].is_linked: d['kind']='bake'
    elif ec.is_linked and e>0: d.update(kind='bake',glow=1,view=int(any(n.type=='LAYER_WEIGHT' for n in m.node_tree.nodes)))      # a picture that only glows
    return d
MI={m.name:info(m) for m in bpy.data.materials};pal=[];palk={}
def cell(i):
    k=(tuple(round(x,3) for x in i['rgb']),round(i['rough'],2),round(i['metal'],2))
    if k not in palk: palk[k]=len(pal);pal.append(k)
    n=palk[k];return ((n%16+.5)/16,(n//16+.5)/16)
# ---- geometry
blob=bytearray();
def put(a): 
    while len(blob)%4: blob.append(0)
    o=len(blob);b=a.tobytes();blob.extend(b);return [o,len(b)]
def geo(o,dg,need_uv=True):
    e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();nl=len(me.loops);nv=len(me.vertices)
    v=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',v);lv=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',lv);nr=np.empty(nl*3,np.float32);me.corner_normals.foreach_get('vector',nr)
    t=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',t);mi=np.empty(len(me.loop_triangles),np.int32);me.loop_triangles.foreach_get('material_index',mi)
    uv=np.zeros(nl*2,np.float32)
    if me.uv_layers.active: me.uv_layers.active.data.foreach_get('uv',uv)
    r=v.reshape(-1,3)[lv],nr.reshape(-1,3),uv.reshape(-1,2),t.reshape(-1,3),mi,[m.name if m else None for m in me.materials] or [None];e.to_mesh_clear();return r
def split(m):          # world matrix -> rigid part and the leftover scale/shear
    q=m.to_quaternion().to_matrix();a=np.array(q);L=a.T@np.array(m.to_3x3());return a,np.array(m.translation),L
def cf(a,t):          # rigid Blender transform -> 12 numbers of a Roblox CFrame
    R=C@a@C.T;p=C@t;return [*p,*R.reshape(-1)]
statics=[];movers=[];baked=[];alphas=[];SC=bpy.data.scenes.new('BAKE');SC.render.engine='CYCLES';SC.cycles.device='CPU';SC.cycles.samples=1;SC.render.threads_mode='FIXED';SC.render.threads=3;SC.render.bake.use_pass_direct=SC.render.bake.use_pass_indirect=False;SC.render.bake.use_pass_color=True;SC.render.bake.margin=6
def emitpart(name,P,Nn,UV,tri,kind,extra):
    """weld corners, cut into pieces under the engine limit"""
    for s in range(0,len(tri),MAXT):
        t=tri[s:s+MAXT];u=t.reshape(-1);q=np.concatenate([np.round(P[u],4),np.round(Nn[u],2),np.round(UV[u],4)],1);_,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);yield u[ix],inv.reshape(-1,3).astype(np.uint16)
# deforming parts (paper, ribbons, cloth): measured at the frame where they are most open, with room for every frame
def ptsmove():
    """names of meshes whose points a scene hook moves by itself (hood of The Free Haircut): deform() cannot see those"""
    A0={};M=set()
    for f in sorted({F0+round((F1-F0)*k/12) for k in range(13)}):
        FS(f)
        for o in objs:
            if o.type!='MESH' or o.name in M: continue
            q=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',q);k=(o.data.name,len(q));a=A0.setdefault(o.name,(k,q))
            if a[0]==k and len(q) and np.abs(a[1]-q).max()>1e-4: M.add(o.name)
    return M
MOVED=ptsmove();say('points moved by a hook',sorted(MOVED)[:12])
REF={};BOX={};DO=[o for o in objs if deform(o) or o.name=='fuse8_rope' or o.name in MOVED]
def scl(o): L0=split(mats[o.name][0])[2];return any(np.abs(split(m)[2]-L0).max()>1e-3 for m in mats[o.name])
DO+=[o for o in objs if o not in DO and scl(o)];AR={};AREA={}
for f in range(F0,F1+1):
    if not DO: break
    FS(f);dg=bpy.context.evaluated_depsgraph_get()
    for o in DO:
        if hid[o.name][f-F0]: continue
        try: P,_,_,tt,_,_=geo(o,dg)
        except RuntimeError: continue
        if not len(tt): continue
        T=C@split(mats[o.name][f-F0])[2];p=P@T.T;b=BOX.get(o.name);lo,hi=p.min(0),p.max(0);BOX[o.name]=(lo,hi) if b is None else (np.minimum(b[0],lo),np.maximum(b[1],hi))
        q=p[tt];a=float(np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1).sum())
        AREA.setdefault(o.name,[]).append((a,f))
        if a>AR.get(o.name,(-1,0))[0]*1.02: AR[o.name]=(a,f)
STRETCH={k:[round(max(v)[0]/sorted(v)[len(v)//2][0],2),sorted(v)[len(v)//2][1]] for k,v in AREA.items() if 'arm' in k and not os.environ.get('REFAT') and max(v)[0]>1.35*sorted(v)[len(v)//2][0]}      # sleeve colours would come from a stretched arm (dark patches in Episode 10); preflight warns
REF={k:v[1] for k,v in AR.items()};REF.update({k:int(os.environ['REFAT']) for k in REF if 'arm' in k and os.environ.get('REFAT')});GEO={};MESHR={}
for f in sorted(set(REF.values())):
    FS(f);dg=bpy.context.evaluated_depsgraph_get()
    for k in [k for k,v in REF.items() if v==f]: GEO[k]=geo(S.objects[k],dg);MESHR[k]=bpy.data.meshes.new_from_object(S.objects[k].evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
FS(F0);dg=bpy.context.evaluated_depsgraph_get();say('reference frames',REF)
queue=[]
for o in objs:
    try: P,Nn,UV,tri,mi,names=GEO.get(o.name) or geo(o,dg)
    except RuntimeError: continue
    if not len(tri): continue
    A=[split(m) for m in mats[o.name]];L0=A[REF.get(o.name,F0)-F0][2];mov=any(np.abs(a[0]-A[0][0]).max()>1e-4 or np.abs(a[1]-A[0][1]).max()>1e-4 for a in A) or len(set(hid[o.name]))>1;de=o.name in REF
    if np.linalg.det(L0)<0: tri=tri[:,::-1]
    for k,mn in enumerate(names):
        t=tri[mi==k] if len(names)>1 else tri
        if not len(t): continue
        i=MI.get(mn) or info(None)
        if i['alpha']<.02 and i['kind']=='const': continue
        queue.append(dict(o=o,t=t,m=mn,i=i,A=A,L0=L0,mov=mov,de=de,P=P,N=Nn,UV=UV))
say('pieces',len(queue),'to bake',sum(q['i']['kind']=='bake' for q in queue))
# ---- bake colours of everything that is not one flat colour (Cycles on the processor, 1 sample)
imgs=[]
def addimg(a):         # a: h,w,4 uint8, top row first
    h=hashlib.md5(a.tobytes()+bytes(str(a.shape),'ascii')).hexdigest()
    for n,x in enumerate(imgs):
        if x['h']==h: return n
    imgs.append(dict(h=h,w=a.shape[1],hh=a.shape[0],data=put(a)));return len(imgs)-1
FS(F0);nb=0;cm=cams[0];groups={}
for q in queue:
    if q['i']['kind']=='bake': groups.setdefault(q['o'].name,[]).append(q)
dg=bpy.context.evaluated_depsgraph_get();MESH={k:MESHR[k] if k in MESHR else bpy.data.meshes.new_from_object(Q[0]['o'].evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg) for k,Q in groups.items()}
CACHE=bakecache.Cache(os.environ.get('BAKE_CACHE') or os.path.join(os.path.dirname(os.path.dirname(out)),'bake_cache'));say('meshes',len(MESH),'empty',[k for k,m in MESH.items() if not len(m.polygons)][:5]);bpy.context.window.scene=SC
for name,Q in groups.items():
    me=MESH[name]
    if not len(me.polygons): continue
    b=bpy.data.objects.new('bk_'+name,me);b.matrix_world=mats[name][REF.get(name,F0)-F0];SC.collection.objects.link(b)
    for k in Q[0]['o'].keys():      # values the material reads from the object, such as a lantern's brightness
        try: b[k]=Q[0]['o'][k]
        except Exception: pass
    c=sum((b.matrix_world@Vector(x) for x in b.bound_box),Vector())/8;r=max((b.matrix_world@Vector(x)-c).length for x in b.bound_box);z=max(.5,-(cm.inverted()@c).z);px=r/z/math.tan(H)*1920;sz=1024 if px>420 else 512 if px>150 else 256 if px>50 else 128
    for x in SC.objects: x.select_set(False)
    if not any(q['i'].get('lit') for q in Q):      # baked light depends on the whole scene and is always made new
        for m in {x for x in me.materials if x and x.use_nodes}:      # the same change the bake makes below
            p=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if p and not p.inputs['Metallic'].is_linked: p.inputs['Metallic'].default_value=0
    kc=CACHE.key(b,me,sz,[q['i'] for q in Q],cm if any(q['i'].get('view') for q in Q) else None,S.camera.data);hit=CACHE.get(kc)
    if hit:
        k=addimg(hit[0])
        for q in Q:
            if len(hit[1])==len(q['UV']): q['UV']=hit[1];q['img']=k
            else: say('UV MISMATCH',name)
        bpy.data.objects.remove(b);bpy.data.meshes.remove(me);nb+=1;continue
    b.select_set(True);SC.view_layers[0].objects.active=b;old=me.uv_layers.active.name if me.uv_layers.active else None;nu=me.uv_layers.new(name='RBX')
    for x in me.uv_layers: x.active_render=(x.name==old) if old else x.name=='RBX'
    me.uv_layers.active=me.uv_layers['RBX']
    # implicit UV users keep the original layer: name it in every texture-coordinate free image node
    OV=dict(scene=SC,view_layer=SC.view_layers[0],active_object=b,object=b,selected_objects=[b],selected_editable_objects=[b])
    me.uv_layers['RBX'].data.foreach_set('uv',unwrap(me,[max(abs(x),1e-4) for x in b.matrix_world.to_scale()]).reshape(-1))
    lit=any(q['i'].get('lit') for q in Q);soft=any(q['i'].get('soft') for q in Q);im=bpy.data.images.new('bk',sz,sz,float_buffer=lit);undo=[];rew=[]
    if soft:
        for m in {x for x in me.materials if x and x.use_nodes}:
            nt=m.node_tree;p=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED');ou=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output);em=nt.nodes.new('ShaderNodeEmission');nt.links.new(p.inputs['Alpha'].links[0].from_socket,em.inputs[0]);old_=ou.inputs['Surface'].links[0].from_socket;nt.links.new(em.outputs[0],ou.inputs['Surface']);rew.append((nt,em,old_,ou))
    for m in {x for x in me.materials if x and x.use_nodes}:
        n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n;undo.append((m,n));p=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if p and not lit and not p.inputs['Metallic'].is_linked: p.inputs['Metallic'].default_value=0
    SC.camera=S.camera;SC.render.bake.view_from='ACTIVE_CAMERA' if any(q['i'].get('view') for q in Q) else 'ABOVE_SURFACE'
    try:
        if lit:
            o_=Q[0]['o'];SC.collection.objects.unlink(b);[c_.objects.link(b) for c_ in o_.users_collection];LK=[l_.light_linking.receiver_collection for l_ in S.objects if l_.type=='LIGHT' and l_.light_linking.receiver_collection];[c_.objects.link(b) for c_ in {x.name:x for x in LK}.values() if o_.name in c_.all_objects and b.name not in c_.objects]
            h_=o_.hide_render;FS(F1//2);o_.hide_render=True;bpy.context.window.scene=S;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=24;S.render.threads_mode='FIXED';S.render.threads=3;S.render.bake.view_from='ACTIVE_CAMERA';S.render.bake.use_pass_direct=S.render.bake.use_pass_indirect=True;[x.select_set(False) for x in S.objects];b.select_set(True);VL.objects.active=b;OV=dict(scene=S,view_layer=VL,active_object=b,object=b,selected_objects=[b],selected_editable_objects=[b])
            with bpy.context.temp_override(**OV): bpy.ops.object.bake(type='COMBINED',uv_layer='RBX',margin=6)
            bpy.context.window.scene=SC;o_.hide_render=h_
        else:
         with bpy.context.temp_override(**OV): bpy.ops.object.bake(type='EMIT',uv_layer='RBX',margin=6) if soft or all(q['i'].get('glow') for q in Q) else bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},uv_layer='RBX',margin=6)
        ok=True
    except RuntimeError as x: say('BAKE FAILED',name,str(x)[:120]);ok=False
    a=np.empty(sz*sz*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(sz,sz,4)[::-1,:,:3]
    if all(q['i'].get('glow') for q in Q): g=max(Q[0]['i']['emit'],1e-3);l=np.where(a<=.04045,a/12.92,((np.maximum(a,0)+.055)/1.055)**2.4)/g;a=np.where(l<=.0031308,l*12.92,1.055*np.maximum(l,1e-9)**(1/2.4)-.055)
    lin=np.clip(a,0,1);s=np.where(lin<=.0031308,lin*12.92,1.055*lin**(1/2.4)-.055) if im.colorspace_settings.name!='sRGB' or True else lin
    raw=np.dstack([np.clip(a,0,1)*255+.5,np.full((sz,sz),255)]).astype(np.uint8)
    for nt,em,old_,ou in rew: nt.links.new(old_,ou.inputs['Surface']);nt.nodes.remove(em)
    if lit:      # the bake leaves covered edges black: lift them to the metal's own dark tone
        y_=a.max(-1);g_=y_[y_>.004];lo_=np.median(a[y_>.004],0)*.5 if len(g_) else 0;a=np.maximum(a,lo_);e=np.clip(a,0,1);raw=np.dstack([np.where(e<=.0031308,e*12.92,1.055*np.maximum(e,1e-9)**(1/2.4)-.055)*255+.5,np.full((sz,sz),255)]).astype(np.uint8);say('lit metal',name,e.mean((0,1)).round(3))
    if soft:
        c=np.array(Q[0]['i']['rgb']);y=np.where(a<=.04045,a/12.92,((np.maximum(a,0)+.055)/1.055)**2.4).max(-1);e=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);raw=np.dstack([np.broadcast_to(e*255+.5,(sz,sz,3)),np.clip(y,0,1)*255+.5]).astype(np.uint8);say('soft',name,'mean alpha',round(float(y.mean()),3),'max',round(float(y.max()),3))
    elif all(q['i'].get('puff') for q in Q):
        c=np.array(Q[0]['i']['rgb']);y=np.where(a<=.04045,a/12.92,((np.maximum(a,0)+.055)/1.055)**2.4).max(-1)/max(c.max(),1e-3);e=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);raw=np.dstack([np.broadcast_to(e*255+.5,(sz,sz,3)),np.clip(y,0,1)*255+.5]).astype(np.uint8)
    uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers['RBX'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);k=addimg(raw)
    if ok: CACHE.put(kc,raw,uv)
    for q in Q:
        if len(uv)==len(q['UV']): q['UV']=uv;q['img']=k
        else: say('UV MISMATCH',name)
    for m,n in undo: m.node_tree.nodes.remove(n)
    bpy.data.images.remove(im);bpy.data.objects.remove(b);bpy.data.meshes.remove(me);nb+=1
bpy.context.window.scene=S;say('baked',nb,'images',len(imgs),'|',CACHE.report())
# ---- parts
parts=[];static={}
for q in queue:
    i=q['i'];uv=q['UV'].copy();extra={}
    if i['kind']=='const' or (i['kind']=='bake' and 'img' not in q): uv[:]=cell(i);extra['pal']=1
    elif i['kind']=='grad':
        z=q['P'][:,2];z0,z1=float(z.min()),float(z.max());uv[:,0]=.5;uv[:,1]=1-(z-z0)/max(z1-z0,1e-6)*.96-.02;extra.update(grad=(i['mat'],z0,z1),rough=round(i['rough'],2))
    elif i['kind']=='bake': uv[:,1]=1-uv[:,1];extra.update(img=q['img'],rough=round(i['rough'],2),metal=0 if i.get('lit') else round(i['metal'],2),**({'blend':1} if i.get('puff') else {}),**({'lit':1} if i.get('lit') else {}))
    else: uv[:,1]=1-uv[:,1];extra.update(alphaimg=i['image'].name,seq=i['seq'],rough=round(i['rough'],2))
    if i['emit']>0:
        extra.update(emit=i['emit'],rgb=i.get('emit_rgb',i['rgb']))
        if i['kind']=='const': r=[min(e/max(b,.02),60) for e,b in zip(extra['rgb'],i['rgb'])];extra.update(bulb=max(r)*i['emit'],btint=[x/max(max(r),1e-6) for x in r])
    if i['alpha']<1 and i['kind']!='alphaimg': extra['alpha']=i['alpha']
    if not q['o'].visible_shadow: extra['noshadow']=1
    if not q['mov'] and not q['de'] and 'pal' in extra and 'emit' not in extra and 'alpha' not in extra:
        a,t,L=q['A'][0];M=np.array(mats[q['o'].name][0]);p=(q['P']@M[:3,:3].T+M[:3,3])@C.T;n=q['N']@np.linalg.inv(M[:3,:3])@C.T;static.setdefault('noshadow' in extra,[]).append((p,n,uv,q['t']));continue
    q['uv']=uv;q['extra']=extra;parts.append(q)
P_out=[]
def write(name,P,Nn,UV,tri,extra,box=None):
    for u,ix in emitpart(name,P,Nn,UV,tri,None,extra):
        p=P[u];lo,hi=(p.min(0),p.max(0)) if box is None else box;c=(lo+hi)/2;n=Nn[u];n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        d=dict(name=name,nv=len(p),nt=len(ix),center=c.tolist(),v=put((p-c).astype(np.float32)),n=put(n.astype(np.float32)),uv=put(UV[u].astype(np.float32)),t=put(ix),**extra);P_out.append((d,u))
        if box is not None: d['half']=((hi-lo)/2).tolist()
for ns,LL in static.items():
    off=0;a=[[],[],[],[]]
    for p,n,uv,t in LL: a[0].append(p);a[1].append(n);a[2].append(uv);a[3].append(t+off);off+=len(p)
    write('static_flat',*(np.concatenate(x) for x in a),dict(pal=1,**({'noshadow':1} if ns else {})))
say('flat static done')
deformers={}
for q in parts:
    L=q['L0'];T=C@L;p=q['P']@T.T;n=q['N']@np.linalg.pinv(L)@C.T;k=len(P_out);write(q['o'].name,p,n,q['uv'],q['t'],q['extra'],BOX.get(q['o'].name))
    for d,u in P_out[k:]:
        if q['mov']: d['cf']=put(np.array([cf(a,t) for a,t,_ in q['A']],np.float32));d['hidden']=[int(x) for x in hid[q['o'].name]] if any(hid[q['o'].name]) else None
        else: d['cf0']=cf(*q['A'][0][:2]);
        if q['de']: deformers.setdefault(q['o'].name,[]).append((d,u,q))
if deformers:
    base={}
    for f in range(F0,F1+1):
        FS(f);dg=bpy.context.evaluated_depsgraph_get()
        for nme,Q in deformers.items():
            P,Nn,_,_,_,_=geo(S.objects[nme],dg);L=split(mats[nme][f-F0])[2];T=C@L;p=P@T.T;n=Nn@np.linalg.pinv(L)@C.T
            for d,u,q in Q:
                if len(p)!=len(q['P']):      # a mesh that loses points (the burning rope): every old point goes to the nearest one left
                    if not len(p): d.setdefault('df',[]).append(d['df'][-1] if d['df'] else 0);continue
                    w=q['P']@T.T;near=np.concatenate([((w[a:a+400,None]-p[None])**2).sum(2).argmin(1) for a in range(0,len(w),400)]);pp,nn=p[near],n[near]
                else: pp,nn=p,n
                x=(pp[u]-np.array(d['center'])).astype(np.float32);m=nn[u];m=m/np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9);key=(id(d));last=base.get(key)
                if last is not None and np.abs(last-x).max()<2e-4: d['df'].append(d['df'][-1]);continue
                if last is None: d['df']=[]
                base[key]=x;d['df'].append([put(x),put(m.astype(np.float32))])
for d,_ in P_out:
    if 'df' in d and not any(d['df']): del d['df']
say('deforming',{k:len(v) for k,v in deformers.items()})
# ---- pictures with see-through parts (faces): one image, or one per frame
from PIL import Image
def pil(p):
    a=Image.open(p).convert('RGBA');m=max(a.size);a=a.resize((round(a.width*1024/m),round(a.height*1024/m)),Image.LANCZOS) if m>1024 else a;return addimg(np.asarray(a).copy())
cache={}
for d,_ in P_out:
    if 'alphaimg' not in d: continue
    i=bpy.data.images[d.pop('alphaimg')];
    if d['name'] in FACE: d.pop('seq',0);fr=[cache.setdefault(x,None) if cache.get(x) is not None else cache.__setitem__(x,pil(x)) or cache[x] for x in FACE[d['name']]];d['imgseq']=fr;d['blend']=1;continue
    p=bpy.path.abspath(i.filepath_raw)
    if d.pop('seq',False):
        fr=[]
        for f in range(F0,F1+1):
            x=re.sub(r'(\d+)(\.\w+)$',lambda m:f'{round(TM[f]):0{len(m[1])}d}{m[2]}',p);fr.append(pil(x) if os.path.exists(x) else fr[-1])
        d['imgseq']=fr
    elif os.path.exists(p): d['img']=pil(p)
    else:
        a=np.empty(i.size[0]*i.size[1]*4,np.float32);i.pixels.foreach_get(a);a=(np.clip(a.reshape(i.size[1],i.size[0],4)[::-1],0,1)*255+.5).astype(np.uint8);d['img']=addimg(np.asarray(Image.fromarray(a).resize((min(1024,i.size[0]),min(1024,i.size[1])))).copy())
    d['blend']=1
def gradimg(mn,z0,z1):      # the red that climbs up a face: colour depends only on the height
    nt=bpy.data.materials[mn].node_tree;mu=next(n for n in nt.nodes if n.type=='MATH' and n.outputs[0].links and n.outputs[0].links[0].to_node.type=='MIX');mr=next(l.from_node for i in mu.inputs for l in i.links);mx=mu.outputs[0].links[0].to_node;ca=[s for s in mx.inputs if s.type=='RGBA'];base=np.array(ca[0].default_value[:3]) if not ca[0].is_linked else None
    if base is None and ca[0].links[0].from_node.type=='VECT_MATH': base=np.array(ca[0].links[0].from_node.inputs[0].default_value[:3])
    if base is None: base=np.array(next((n.color_ramp.elements[-1].color[:3] for n in nt.nodes if n.type=='VALTORGB'),(.8,.5,.35)));say('GRAD base is linked',mn,base.round(3))
    a,b,k=mr.inputs['From Min'].default_value,mr.inputs['From Max'].default_value,mu.inputs[1].default_value;H_=128;v=(np.arange(H_)+.5)/H_;z=z0+(1-v-.02)/.96*(z1-z0);t=np.clip((z-a)/(b-a),0,1);t=1-t*t*(3-2*t);t=(t*k)[:,None];c=base*(1-t)+np.array(ca[1].default_value[:3])*t;c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);return np.dstack([np.broadcast_to((c*255+.5)[:,None],(H_,8,3)),np.full((H_,8),255)]).astype(np.uint8)
GR=[d for d,_ in P_out if 'grad' in d]
if GR:
    for d in GR: d['imgseq']=[]
    for f in range(F0,F1+1):
        FS(f)
        for d in GR: d['imgseq'].append(addimg(gradimg(*d['grad'])))
    for d in GR:
        del d['grad']
        if len(set(d['imgseq']))==1: d['img']=d.pop('imgseq')[0]
srgb=lambda x:(lambda v:np.where(v<=.0031308,v*12.92,1.055*np.maximum(v,1e-9)**(1/2.4)-.055))(np.clip(np.array(x,np.float64),0,1))
pc=np.zeros((256,256,4),np.uint8);pr=pc.copy();pm=pc.copy()
for n,(rgb,r,m) in enumerate(pal[:256]):
    s=np.s_[n//16*16:n//16*16+16,n%16*16:n%16*16+16];pc[s]=[*(srgb(rgb)*255+.5).astype(int),255];pr[s]=[int(r*255)]*3+[255];pm[s]=[int(m*255)]*3+[255]
J=dict(key=hashlib.sha256(open(KEY,'rb').read()).hexdigest()[:16],key_kept=bool(os.environ.get('KEEPKEY')),stretched=STRETCH,frames=N,sub=NS,tm=[round(t,4) for t in TM],vfov=[math.degrees(2*math.atan(18/x)) for x in LENS],lens=cam.data.lens,fstop=cam.data.dof.aperture_fstop,focus=focus,cam=put(np.array([[*(C@np.array(m.translation)),*(C@np.array(m.to_quaternion().to_matrix())).reshape(-1)] for m in cams],np.float32)),pal=[addimg(pc),addimg(pr),addimg(pm)],npal=len(pal),lights=lights,parts=[d for d,_ in P_out],images=[{k:v for k,v in x.items() if k!='h'} for x in imgs],
 world=[float(x) for x in (S.world.node_tree.nodes['Background'].inputs[0].default_value[:3])]+[float(S.world.node_tree.nodes['Background'].inputs[1].default_value)] if S.world and S.world.use_nodes and 'Background' in S.world.node_tree.nodes else None)
json.dump(J,open(out+'/scene.json','w'));open(out+'/blob.bin','wb').write(blob)
say('DONE parts',len(P_out),'tris',sum(d['nt'] for d,_ in P_out),'images',len(imgs),'palette',len(pal),'MB',round(len(blob)/1e6,1),'moving',sum('cf' in d for d,_ in P_out),'seq',sum('imgseq' in d for d,_ in P_out),'world',J['world'])
