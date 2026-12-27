"""arms.py EPFOLDER [SHOT ...]     finds arms that flip: prints, per shot, each arm part that turns more than 32 degrees from one picture to the next (picture, degrees). Hands put on a point with reach() can spin when the point swings past the shoulder; swing the shoulder instead"""
import sys,os,math
F=os.path.abspath(sys.argv[1]);names=sys.argv[2:]
sys.path[:0]=[F,os.path.dirname(os.path.abspath(__file__))];os.chdir(F);sys.argv=['x']
import bpy,plan,shots as SH; FPS=getattr(plan,'FPS',24)
for n in names or list(SH.ALL):
    s=SH.Shot(SH.KIND.get(n,'room')) if hasattr(SH,'KIND') else SH.Shot();N,s.off,s.b=plan.info(n)[:3];s.len=N/FPS;SH.ALL[n](s)
    obs=[o for o in bpy.data.objects if any(k in o.name for k in ('arm','shoulder','elbow','mitt','sleeve')) and not o.name.startswith('_')]
    prev={};bad={}
    for f in range(1,N+1):
        s.at((f-1)/FPS);bpy.context.view_layer.update()
        for o in obs:
            if o.hide_render: prev.pop(o.name,None);continue
            q=o.matrix_world.to_quaternion()
            if o.name in prev:
                a=math.degrees(prev[o.name].rotation_difference(q).angle);a=min(a,360-a)
                if a>32: bad.setdefault(o.name,[]).append((f,round(a)))
            prev[o.name]=q
    print('==',n,N,{k:v[:6] for k,v in bad.items()},flush=True)
