"""background plate + live layer. Plate = far set, rendered once with the cast hidden from camera but still casting shadows.
Live layer = cast, props, hero table and booth over transparent film. Composited in linear light, then the same view transform."""
import bpy,os,numpy as np
LIVE=("GRANDPA","GRANDMA","TEEN","MOM","GIRL","pot","cup","tea","pb","st","test","hero","div")
RECV=("hero","div")   # still objects that catch the cast's contact shadows: rendered in both
def top(o):
    while o.parent: o=o.parent
    return o.name
def tagged(o):
    """the studio marks every character and prop, so any name works"""
    while o:
        if o.get("studio_live"): return True
        o=o.parent
    return False
def split(sc):
    live,recv,bg=[],[],[]
    for o in sc.objects:
        if o.type in("EMPTY","LIGHT","CAMERA"): continue
        n=top(o); hit=lambda P:any(n==p or n.startswith(p+"_") or n.startswith(p+".") or (p=="pb" and n[:2]=="pb") for p in P)
        (live if tagged(o) else recv if hit(RECV) else live if hit(LIVE) else bg).append(o)
    return live,recv,bg
def cam_vis(objs,v):
    for o in objs: o.visible_camera=v
def rend(sc,path):
    s=sc.render.image_settings; s.file_format="OPEN_EXR"; s.color_depth="16"; s.exr_codec="NONE"; s.color_mode="RGBA"; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
def load(path):
    im=bpy.data.images.load(path,check_existing=False); im.colorspace_settings.name="Non-Color"; im.alpha_mode="PREMUL"; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1]
def view(c):
    """Khronos PBR Neutral + sRGB, 0..255"""
    c=np.maximum(c,0); x=c.min(-1,keepdims=True); c=c-np.where(x<.08,x-6.25*x*x,.04); p=c.max(-1,keepdims=True); s=.76; d=1-s
    n=1-d*d/(np.maximum(p,s)+d-s); g=1-1/(.15*(p-n)+1); c=np.where(p<s,c,c*n/np.maximum(p,1e-6)*(1-g)+n*g); c=np.clip(c,0,1)
    return np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)*255
def over(fg,plate): return fg[...,:3]+plate[...,:3]*(1-fg[...,3:4])
def auto_split(sc,frames,gap=.4):
    """by position, not name: background = far enough behind the cast that it can neither cover them nor catch their contact shadow, and never moves"""
    from mathutils import Vector
    cam=sc.camera; f=cam.data.lens/cam.data.sensor_width; M=[o for o in sc.objects if o.type not in("EMPTY","LIGHT","CAMERA")]; S={o.name:[] for o in M}; keep=sc.frame_current
    for fr in frames:
        sc.frame_set(fr); dg=bpy.context.evaluated_depsgraph_get(); ci=cam.evaluated_get(dg).matrix_world.inverted()
        for o in M: e=o.evaluated_get(dg); S[o.name].append(np.array([e.matrix_world@Vector(v) for v in e.bound_box]))
    ci=np.array(ci); sc.frame_set(keep); info={}
    for o in M:
        w=np.stack(S[o.name]); mv=np.abs(w-w[0]).max()>1e-4; q=w.reshape(-1,3); v=q@ci[:3,:3].T+ci[:3,3]; d=-v[:,2]; dd=np.maximum(d,.1); info[o.name]=(q.min(0),q.max(0),d.min(),d.max(),(v[:,0]/dd*f).min(),(v[:,0]/dd*f).max(),(v[:,1]/dd*f).min(),(v[:,1]/dd*f).max(),mv)
    names=[o for o in split(sc)[0]]+[o for o in M if "steam" in o.name.lower()]; live=set(o.name for o in names)|{o.name for o in M if info[o.name][8]}; I=[info[n] for n in live if not sc.objects[n].hide_render]
    rec=set()
    for o in M:
        if o.name in live: continue
        a=info[o.name]
        if ((a[1]-a[0])>14).sum()>=2: continue   # room shell stays in the plate
        for b in I:
            g=np.linalg.norm(np.maximum(0,np.maximum(a[0]-b[1],b[0]-a[1])))
            if g<gap: rec.add(o.name); break
    return [o for o in M if o.name in live],[o for o in M if o.name in rec],[o for o in M if o.name not in live and o.name not in rec]

def set_mode(sc,sp,mode):
    """plate: only the background is seen (the rest still casts shadows). layer: background blocks the view (holdout) but keeps lighting the cast. full: normal"""
    live,recv,bg=sp
    for o in live+recv: o.visible_camera=mode!="plate"
    for o in bg: o.is_holdout=mode=="layer"
    sc.render.film_transparent=mode=="layer"
