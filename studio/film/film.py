"""film.py WORK REEL test|full SECONDS SHOT..   one turn at the graphics card, started by run_film.py, not by hand.
Opens ONE Roblox Studio with a reel (several shots in one place file) and films shot after shot: lamps matched to the Blender key picture, then every picture at 1080x1920 -> WORK/shots/ID/raw/0001.png ..
Ends with 0 = everything asked for is done, 4 = time over, the next turn goes on at the first missing picture. Lamps, colours and corrections are those of Episode 10, unchanged."""
import sess,rbx,sys,os,json,time,shutil,glob,re,numpy as np,state
from PIL import Image
TMP=os.path.expandvars(r'%LOCALAPPDATA%\Roblox\tmp-capture-storage');SZ=(135,240)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def load(p): return lin(np.asarray(Image.open(p).convert('RGB').resize(SZ,Image.BOX),np.float64)/255).reshape(-1,3)
def nnls(A,b,reg,x0,lo=0,hi=1e9):
    G=A.T@A;r=reg*np.trace(G)/len(G);G=G+np.eye(len(G))*r;h=A.T@b+r*x0;L=np.linalg.eigvalsh(G)[-1];x=x0.copy();y=x;t=1
    for _ in range(3000): z=np.clip(y-(G@y-h)/L,lo,hi);u=(1+(1+4*t*t)**.5)/2;y=z+(t-1)/u*(z-x);x,t=z,u
    return x
def rig(L): return 'local T={'+','.join('{%.5g,%.5g,%.5g,%.5g}'%tuple(x) for x in L)+'} for i,q in _G.EP.lamps do local t=T[i] q.Color=Color3.new(t[2]^(1/2.2),t[3]^(1/2.2),t[4]^(1/2.2)) q.Brightness=t[1] end '
glow=lambda k:f'for _,g in _G.EP.glow do g[1].EmissiveStrength=g[2]*{k:.5g} end '
amb=lambda c:'game.Lighting.Ambient=Color3.new(%.5g,%.5g,%.5g) '%tuple(min(1,max(0,x)) for x in c)
s2=lambda x:x*12.92 if x<=.0031308 else 1.055*x**(1/2.4)-.055
def fit(S,s,f,O):
    n=int(S.lua(f'_G.EP.step({f}) print(#_G.EP.lamps)'));J=json.load(open(f'{rbx.W}/shots/{s}/scene.json'));T=load(f'{rbx.W}/shots/{s}/key.png');col=np.array([[max(c,.05) for c in l['color']] for l in J['lights']]).reshape(-1,3);b0=.45
    def cap(k): S.lua('if _G.EP.hold() then task.wait(.1) _G.EP.hold() end');S.shot(f'{O}/{k}.jpg');return load(f'{O}/{k}.jpg')
    S.lua(rig([(0,*c) for c in col])+amb((0,0,0))+glow(0)+'task.wait(.7)');Z=cap('none');S.lua(amb([.5]*3)+'task.wait(.25)');X=[cap('amb')-Z];S.lua(amb((0,0,0))+glow(.5)+'task.wait(.25)');X.append(cap('glow')-Z)
    for i in range(n): S.lua((glow(0) if i==0 else '')+rig([(b0*(k==i),*col[k]) for k in range(n)])+'task.wait(.18)');X.append(cap('solo')-Z)
    X=np.maximum(np.array(X),0);w=1/(.05+T.mean(1))**.35;K=np.zeros((n+2,3));best=None;b=np.maximum(T-Z,0)
    k0=nnls((X*w[None,:,None]).reshape(len(X),-1).T,(b*w[:,None]).reshape(-1),1e-3,np.zeros(n+2));K[:]=k0[:,None]
    for r in range(5):
        for c in range(3): K[:,c]=nnls((X[:,:,c]*w).T,b[:,c]*w,8e-3,K[:,c],k0*np.r_[.4,.6,np.full(n,.72)],k0*np.r_[2.2,1.6,np.full(n,1.35)]+1e-6)      # lamps keep nearly their own colour: free colours turned hair and clothes red
        A=[s2(min(1,k*lin(np.array(.5)))) for k in K[0]];g=float((K[1]*X[1].sum(0)).sum()/max(X[1].sum(),1e-9))*.5;L=[]
        for i in range(n): v=col[i]*K[i+2]*b0;m=max(v.max(),1e-5);L.append([float(m),*(float(max(x/m,1e-3)) for x in v)])
        S.lua(rig(L)+amb(A)+glow(g)+'task.wait(.5)');P=cap('fit');e=float((np.abs(P-T).mean(1)*w).mean()/(T.mean(1)*w).mean())
        if best is None or e<best['err']: best=dict(ambient=A,glow=g,lamps=L,err=e,frame=f)
        b=np.maximum((X*K[:,None,:]).sum(0)+.7*(T-P),0)
    S.lua(rig(best['lamps'])+amb(best['ambient'])+glow(best['glow'])+'task.wait(.6)');S.shot(f'{O}/look.jpg');match(S,s,f,O,T);json.dump(best,open(f'{rbx.W}/shots/{s}/look.json','w'));return best
GROUP=re.compile(r'(_hair|_head|_neck|torso|jacket|shirt|_arm|_hand|_leg|_kleg|foil|milk8|carton|crate|stand|bench|lid)',re.I)
SKIN=re.compile(r'^([A-Z]+)_(headm|neck|slab[LR]|cup[LR]|mitt[LR]|cap[LR]|shown)')
def group(J,B,d):
    """parts that must keep one colour share a group: all bare skin of one person (not a red burning face), both arms, both legs"""
    n=re.sub(r'\.\d+$','',d['name']);m=SKIN.match(n)
    if m:
        a=albedo(J,B,d)
        if a is not None and a[0]>a[1]*3.2: return None
        return 'SKIN_'+m[1]
    return re.sub(r'(armm|kleg)[LR]$',r'\1',n)
def albedo(J,B,d): return np.array(d['alb']) if d.get('alb') else None      # worked out before the copy (pack.py)
def match(S,s,f,O,T):
    """colour of single parts: hide one, see which pixels change, compare them with the Blender picture, tint the part. Repairs what the shared lamps cannot (brown hair turning red)"""
    J=json.load(open(f'{rbx.W}/shots/{s}/scene.json'));B=None;tint={};ALB={}
    def cap(k): S.lua('if _G.EP.hold() then task.wait(.1) _G.EP.hold() end');S.shot(f'{O}/{k}.jpg');return load(f'{O}/{k}.jpg')
    G={}
    for i,d in enumerate(J['parts']):
        g=group(J,B,d) if GROUP.search(d['name']) or SKIN.match(d['name']) else None
        if g and g.startswith('SKIN_') and 'headm' in d['name']: ALB[g]=albedo(J,B,d)
        if g and not d.get('emit') and not d.get('blend') and 'imgseq' not in d and 'alpha' not in d and not(isinstance(d.get('hidden'),list) and d['hidden'][f]): G.setdefault(g,[]).append(i+1)
    G=dict(sorted(G.items(),key=lambda q:-sum(J['parts'][i-1]['nt'] for i in q[1]))[:46])
    P=cap('m_all');M={}
    for g,I in G.items():
        L='{'+','.join(map(str,I))+'}';S.lua(f'for _,i in {L} do _G.EP.parts[i].p.Transparency=1 end task.wait(.12)');Q=cap('m_one');S.lua(f'for _,i in {L} do local r=_G.EP.parts[i] r.p.Transparency=r.t0 end')
        m=np.abs(P-Q).max(1)>.012
        if m.sum()>=70: q=np.abs(P-Q).max(1);m&=q>=np.quantile(q[m],.4)      # the part itself, not its shadow
        if m.sum()>=70: M[g]=(I,m)
    S.lua('task.wait(.2)')
    for r in range(3):
        P=cap('m_all');c='';
        for g,(I,m) in M.items():
            a,b=np.median(P[m],0),np.median(T[m],0)
            if g.startswith('SKIN_'):      # skin: brightness from the Blender picture, colour mostly from one fixed tone, the same in every shot
                q=ALB.get(g,None);q=q if q is not None else {'SKIN_DEVON':np.array([.58,.30,.17])}.get(g,np.array([.80,.50,.35]));q=q*np.array([1.10,1.,.90]);W3=np.array([.2126,.7152,.0722]);q=q/(q@W3)*(b@W3);b=.75*q+.25*b
            k=np.clip(((b+.004)/(a+.004))**.8,.55,1.5);tint[g]=np.clip(tint.get(g,np.ones(3))*k,.3,1.);tint[g]=np.maximum(tint[g],tint[g].max()*(.35 if 'hair' in g else .6 if 'SKIN' in g else .72))
            if g=='DEVON_hair': tint[g]=tint[g]*np.array([.80,1,1])/max(tint[g][0],.8) if tint[g][0]>.8 else tint[g]
            v=[s2(float(x)) for x in tint[g]]
            c+='for _,i in {'+','.join(map(str,I))+'} do local r=_G.EP.parts[i] if r.sa then r.sa.Color=Color3.new(%.4g,%.4g,%.4g) end end '%tuple(v)
        S.lua(c+'task.wait(.4)')
    json.dump({g:[M[g][0],[s2(float(x)) for x in v]] for g,v in tint.items()},open(f'{rbx.W}/shots/{s}/tint.json','w'));print('TINT',{g:v.round(2).tolist() for g,v in tint.items() if np.abs(v-1).max()>.1},flush=True);S.shot(f'{O}/look2.jpg');return tint
def wobs(): return set(glob.glob(TMP+'/wob-*'))
SHOOT='''local C=game:GetService("CaptureService") local R=game:GetService("RunService") local ids={} for f=%d,%d do _G.EP.step(f) R.Heartbeat:Wait() R.Heartbeat:Wait() R.Heartbeat:Wait() _G.EP.hold() local got C:CaptureScreenshot(function(id) got=id end) local t=os.clock() while not got and os.clock()-t<6 do R.Heartbeat:Wait() end ids[#ids+1]=tostring(got) end print(table.concat(ids," "))'''
def test(S,s,N,step):
    """quick run: every STEPth film frame at half size, held -> shots/ID/test/0001.jpg .."""
    sub=json.load(open(f'{rbx.W}/shots/{s}/scene.json')).get('sub') or 1;out=f'{rbx.W}/shots/{s}/test';shutil.rmtree(out,ignore_errors=True);os.makedirs(out);t0=time.time();n=N//sub
    for p in range(0,n,step):
        S.lua(f'_G.EP.step({p*sub+sub//2}) task.wait(.06) _G.EP.hold()');S.shot(f'{out}/t.jpg');im=Image.open(f'{out}/t.jpg').convert('RGB').resize((540,960),Image.LANCZOS)
        for k in range(p,min(n,p+step)): im.save(f'{out}/{k+1:04d}.png')
    os.remove(f'{out}/t.jpg');return time.time()-t0
def shoot(S,s,N,until):
    """photographs what is still missing. False = the time of this turn is nearly over"""
    out=f'{rbx.W}/shots/{s}/raw';os.makedirs(out,exist_ok=True);first=True
    for a in range(0,N,10):
        z=min(N,a+10)
        if all(os.path.exists(f'{out}/{k+1:04d}.png') for k in range(a,z)): continue
        if time.time()+15>until: return False
        if first: S.lua(f'_G.EP.step({a}) task.wait(.4)');first=False
        old=wobs();ids=S.lua(SHOOT%(a,z-1)).split();new=[]
        for _ in range(60):
            new=sorted(wobs()-old,key=lambda p:int(re.search(r'(\d+)$',p)[1]))
            if len(new)>=z-a: break
            time.sleep(.05)
        if len(new)!=z-a: raise RuntimeError(f'{s}: {len(new)} pictures for {z-a} frames, ids {ids[:3]}')
        for k,p in enumerate(new):
            for _ in range(40):
                try: im=Image.open(p);im.load();assert im.size==(1080,1920),im.size;break
                except OSError: time.sleep(.05)
            else: raise RuntimeError(f'{s}: picture {a+k+1} cannot be read')
            t=f'{out}/{a+k+1:04d}.png';shutil.move(p,t+'.part');os.replace(t+'.part',t)      # a crash never leaves half a picture under a finished name
    return True
def relight(S,s):
    """the look that was fitted before"""
    d=f'{rbx.W}/shots/{s}';L=state.load(d+'/look.json');S.lua(rig(L['lamps'])+amb(L['ambient'])+glow(L['glow']))
    for I,v in state.load(d+'/tint.json').values(): S.lua('for _,i in {'+','.join(map(str,I))+'} do local r=_G.EP.parts[i] if r.sa then r.sa.Color=Color3.new(%.4g,%.4g,%.4g) end end'%tuple(v))
    return L
def corrections(S,s):
    """by eye: {part name start: [glow strength, colour]}, first for the whole episode, then for the shot"""
    for f in state.fixes(rbx.W,s):
        for k,v in state.load(f).items(): S.lua('for _,r in _G.EP.parts do if r.sa and string.sub(r.p.Name,1,%d)=="%s" then r.sa.EmissiveStrength=%.3g r.sa.Color=Color3.new(%.3g,%.3g,%.3g) end end'%(len(k),k,v[0],*v[1]))
def one(S,s,mode,until):
    """one shot. False = no time left in this turn"""
    W=rbx.W;d=f'{W}/shots/{s}';N=state.load(d+'/scene.json')['frames'];O=d+'/fit';os.makedirs(O,exist_ok=True);keep=state.look_ok(W,s)
    if time.time()+(35 if keep else state.LIGHTS)>until: return False
    t0=time.time();sess.build(S,s);t1=time.time()
    if keep: L=relight(S,s)
    else: L=fit(S,s,N//2,O);state.look_made(W,s)
    corrections(S,s);S.lua('_G.EP.moved=0');t2=time.time();done=True
    if mode=='test': test(S,s,N,4);state.save(d+'/test/done.json',dict(stamp=state.stamp(W,s)))
    else: state.start_raw(W,s);done=shoot(S,s,N,until)
    t3=time.time();moved=int(S.lua('print(_G.EP.moved)') or 0)
    if done and mode=='full': state.save(d+'/raw/done.json',dict(stamp=state.stamp(W,s),frames=N))
    state.log(W,shot=s,mode=mode,frames=N,build=round(t1-t0,1),lights=round(t2-t1,1),pictures=round(t3-t2,1),light_error=round(L['err'],3),camera_moved=moved,finished=done)
    print('FILMED' if done else 'PART OF',s,mode,'| build',round(t1-t0,1),'| lights',round(t2-t1,1),'| pictures',round(t3-t2,1),'s | light error',round(L['err'],3),'| camera moved by hand',moved,'times',flush=True);return done
def main():
    W,reel,mode,sec=sys.argv[1:5];t0=time.time();until=t0+float(sec);rbx.W=os.path.abspath(W).replace('\\','/');S=sess.open_place(reel);state.log(rbx.W,mode=mode,open=round(time.time()-t0,1),shots=sys.argv[5:])
    try:
        for s in sys.argv[5:]:
            if not one(S,s,mode,until): print('TURN OVER at',s,flush=True);return 4
    finally: S.close()
    return 0
if __name__=='__main__': sys.exit(main())
