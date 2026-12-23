"""Local version of the Higgsfield workflow. No website, credits or limits.
  py local_studio.py setup                 unpack ComfyUI, place models, install the GGUF add-on
  py local_studio.py make SCENE [--only N] [--seed S] [--redo]
SCENE = local_scenes/<SCENE>.json: {"style": "...", "voices": {...}, "shots": [{"start": "mom_window", "sec": 5, "action": "..."}]}
Steps copied from the website workflow: reference picture -> timed prompt -> video with voices -> join -> 1080p."""
import sys,os,json,time,subprocess,shutil,urllib.request,urllib.error,glob
H=os.path.dirname(os.path.abspath(__file__)); K=os.path.normpath(H+'/../kit/yale-quest-kit')
R='C:/Users/justi/ComfyUI-Local'; C=R+'/ComfyUI_windows_portable'; U='http://127.0.0.1:8199'
UNET='ltx-2.3-22b-distilled-1.1-Q3_K_M.gguf'; VV='ltx-2.3-22b-distilled_video_vae.safetensors'; AV='ltx-2.3-22b-distilled_audio_vae.safetensors'
CONN='ltx-2.3-22b-distilled_embeddings_connectors.safetensors'; GEM='gemma_3_12B_it_fp4_mixed.safetensors'
W,HH,FPS=864,480,24
def get(p,body=None,t=30):
    r=urllib.request.Request(U+p,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    try: return json.load(urllib.request.urlopen(r,timeout=t))
    except urllib.error.HTTPError as e: sys.exit('ComfyUI refused: '+e.read().decode()[:3000])
def setup():
    if not os.path.exists(C+'/ComfyUI/main.py'): subprocess.run(['C:/Program Files/NVIDIA Corporation/NVIDIA App/7z.exe','x','-y','-bso0','-bsp0',R+'/dl/comfy.7z','-o'+R],check=True)
    M=C+'/ComfyUI/models'
    for f,d in ((UNET,'unet'),(VV,'vae'),(AV,'checkpoints'),(CONN,'text_encoders'),(GEM,'text_encoders')):
        os.makedirs(f'{M}/{d}',exist_ok=True)
        if os.path.exists(f'{R}/dl/{f}'): shutil.move(f'{R}/dl/{f}',f'{M}/{d}/{f}')
        print(f,'ok' if os.path.exists(f'{M}/{d}/{f}') else 'MISSING')
    N=C+'/ComfyUI/custom_nodes/ComfyUI-GGUF'
    if not os.path.exists(N):
        subprocess.run(['git','clone','-q','https://github.com/city96/ComfyUI-GGUF',N],check=True); subprocess.run(['git','-C',N,'checkout','-q','6ea2651e7df66d7585f6ffee804b20e92fb38b8a'],check=True)
        subprocess.run([C+'/python_embeded/python.exe','-s','-m','pip','install','-q','-r',N+'/requirements.txt'],check=True)
# --- keep the PC safe: only ever stops the ComfyUI this script started ---
TRIP=[]; MIN_RAM,MIN_COMMIT,MAX_HEAT=2.0,2.0,84 # GB free, GB free, degrees C
def memory():
    import ctypes
    class M(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in ('tp','ap','tc','ac','tv','av','ax')]
    m=M(); m.n=ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap/2**30,m.ac/2**30
def heat(): return int(subprocess.run(['nvidia-smi','--query-gpu=temperature.gpu','--format=csv,noheader'],capture_output=True,text=True,timeout=20).stdout.strip())
def guard(p):
    strikes=0
    while p.poll() is None:
        try:
            ram,com=memory(); hot=heat(); why=f'low memory ({ram:.1f} GB free, {com:.1f} GB headroom)' if ram<MIN_RAM or com<MIN_COMMIT else f'graphics card at {hot} C' if hot>=MAX_HEAT else ''
        except Exception as e: why='cannot read memory or temperature: '+repr(e)[:80]
        strikes=strikes+1 if why else 0
        if strikes>=3: TRIP.append(why); print('SAFETY STOP:',why,flush=True); p.kill(); return
        time.sleep(1)
def cool():
    for _ in range(60):
        if heat()<70: return
        time.sleep(5)
def server():
    if TRIP: sys.exit('SAFETY STOP: '+TRIP[-1])
    try: get('/system_stats',t=3); return None
    except Exception: pass
    if memory()[0]<12: sys.exit(f'Only {memory()[0]:.0f} GB of memory is free. Close some programs first (12 GB needed).')
    log=open(R+'/logs/comfy.log','w')
    p=subprocess.Popen([C+'/python_embeded/python.exe','-s',C+'/ComfyUI/main.py','--listen','127.0.0.1','--port','8199','--disable-auto-launch','--reserve-vram','1.0'],cwd=C,stdout=log,stderr=log,creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    import threading; threading.Thread(target=guard,args=(p,),daemon=True).start()
    for _ in range(90):
        time.sleep(1)
        if p.poll() is not None: sys.exit('ComfyUI stopped, see '+R+'/logs/comfy.log')
        try: get('/system_stats',t=3); return p
        except Exception: pass
    p.terminate(); sys.exit('ComfyUI did not start in 90s')
def graph(img,prompt,frames,seed,prefix):
    n=lambda c,**i: {'class_type':c,'inputs':i}
    g={'u':n('UnetLoaderGGUF',unet_name=UNET),'c':n('DualCLIPLoader',clip_name1=GEM,clip_name2=CONN,type='ltxv',device='default'),'vv':n('VAELoader',vae_name=VV),'av':n('LTXVAudioVAELoader',ckpt_name=AV),
     'p':n('CLIPTextEncode',text=prompt,clip=['c',0]),'z':n('ConditioningZeroOut',conditioning=['p',0]),'k':n('LTXVConditioning',positive=['p',0],negative=['z',0],frame_rate=float(FPS)),
     'ev':n('EmptyLTXVLatentVideo',width=W,height=HH,length=frames,batch_size=1),'ea':n('LTXVEmptyLatentAudio',frames_number=frames,frame_rate=FPS,batch_size=1,audio_vae=['av',0])}
    vid=['ev',0]
    if img: g['im']=n('LoadImage',image=img); g['pp']=n('LTXVPreprocess',image=['im',0],img_compression=18); g['iv']=n('LTXVImgToVideoInplace',vae=['vv',0],image=['pp',0],latent=vid,strength=1.0,bypass=False); vid=['iv',0]
    g.update({'cat':n('LTXVConcatAVLatent',video_latent=vid,audio_latent=['ea',0]),'cfg':n('CFGGuider',model=['u',0],positive=['k',0],negative=['k',1],cfg=1.0),'no':n('RandomNoise',noise_seed=seed),'sa':n('KSamplerSelect',sampler_name='euler'),
     'si':n('ManualSigmas',sigmas='1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0'),'s':n('SamplerCustomAdvanced',noise=['no',0],guider=['cfg',0],sampler=['sa',0],sigmas=['si',0],latent_image=['cat',0]),
     'sep':n('LTXVSeparateAVLatent',av_latent=['s',0]),'dv':n('VAEDecodeTiled',samples=['sep',0],vae=['vv',0],tile_size=512,overlap=64,temporal_size=64,temporal_overlap=8),'da':n('LTXVAudioVAEDecode',samples=['sep',1],audio_vae=['av',0]),
     'cv':n('CreateVideo',images=['dv',0],fps=float(FPS),audio=['da',0]),'sv':n('SaveVideo',video=['cv',0],filename_prefix=prefix,format='auto',codec='auto')})
    return g
STYLE="Glossy plastic blocky toy-figure characters with square box heads and block hands in a stylized 3D animated family film, rich cinematic lighting, shallow depth of field, crisp detail. Characters keep exactly the same design as the first frame. Every movement eases in and out, never one steady speed. No text or captions."
SOUND="Clear spoken dialogue with matching lip movement, one speaker at a time, sounds land exactly on contact, soft natural room ambience, no music."
ROOM="in a cozy family-run Chinese restaurant with glowing red paper lanterns, red leather booths and dark wood walls"
CAST={ # pictures for people the website clips never showed; made once, then used as starting pictures
 'gary_door':f"Medium shot, the tired bald man with a square head, a tan raincoat and an order ticket in his hand stands just inside the front door {ROOM}, looking at us, weary and patient.",
 'bao_window':f"Medium shot, the huge chef with a square head, a big black mustache, a tiny white chef hat and a white apron fills a steamy kitchen pass-through window {ROOM}, looking at us, proud and dramatic.",
 'servo_floor':f"Medium shot, the small white serving robot on wheels with a rounded body, two blue dot eyes and a crooked red bow tie carries a tray and looks up at us {ROOM}.",
 'mia_table':f"Medium shot, the tiny girl with a square head, two black pigtails and a yellow sweater sits at a table behind a plate of steaming dumplings {ROOM}, holding a small blank card, bossy smile.",
 'leo_gym':"Medium shot, the teenage boy with a square head, messy black hair and a blue denim jacket over a white t-shirt sits at a small exam desk with a pencil and paper in a school gym full of other blocky toy students at desks, a big wall clock behind.",
 'leo_dorm':"Medium shot, the teenage boy with a square head, messy black hair and a blue denim jacket over a white t-shirt stands in a cozy college dorm room at night with a stone gothic window, a desk lamp, a bed and an open suitcase."}
def run_graph(g,p,what):
    cool()
    pid=get('/prompt',{'prompt':g})['prompt_id']
    while True:
        time.sleep(2)
        try: h=get('/history/'+pid).get(pid)
        except (OSError,ValueError): h=None
        if h: break
        if p and p.poll() is not None: sys.exit('ComfyUI stopped, see comfy.log')
    st=h['status']
    if st['status_str']!='success': sys.exit(f"FAILED {what}: {[m[1].get('exception_message') for m in st['messages'] if m[0]=='execution_error']}")
    o=next(x for v in h['outputs'].values() for k in v.values() if isinstance(k,list) for x in k if isinstance(x,dict) and x.get('filename','').endswith('.mp4'))
    return f"{C}/ComfyUI/output/{o['subfolder']}/{o['filename']}"
def cast(p):
    for n,d in CAST.items():
        for take in (1,2):
            f=f'{K}/refs/keyframes/{n}.png' if take==1 else f'{K}/refs/keyframes/alt/{n}.png'
            if os.path.exists(f): continue
            os.makedirs(os.path.dirname(f),exist_ok=True)
            v=run_graph(graph(None,STYLE.replace('Characters keep exactly the same design as the first frame. ','')+' '+d+' Nearly still, gentle breathing. Quiet room, nobody speaks.',25,40*take+len(n),'studio/cast_'+n),p,'picture '+n)
            subprocess.run(['ffmpeg','-v','error','-y','-ss','0.5','-i',v,'-frames:v','1','-update','1',f],check=True); print('picture',n,'take',take,flush=True)
def install(i):
    """finished local scene -> quest panels -> clips/epNN/<scene>.mp4"""
    import re
    S=json.load(open(f'{H}/local_scenes/{i}.json',encoding='utf-8'))['shots']; ep=next(e for e in json.load(open(K+'/series_plan.json',encoding='utf-8'))['episodes'] if i.startswith(f"ep{e['number']:02}"))
    shots=next(q for q in json.load(open(K+'/prompts/long/scenes.json')) if q['id']==i)['shots']; src='local_'+i; shutil.copyfile(f'{K}/local_drafts/{i}/{i}_1080p.mp4',f'{K}/ai_drafts/{src}.mp4')
    n=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f'{K}/ai_drafts/{src}.mp4']).decode().strip().strip(',')); hud=[];sfx=[];t=0
    for k,sid in enumerate(shots,1):
        t+=sum((int(s['sec']*FPS)//8*8+1)/FPS for s in S if s['part']==k); h=next(s for s in ep['shots'] if s['id']==sid).get('hud','') or {'ep05_sceneBshot03':'ACCEPTED  WELCOME TO YALE'}.get(i+sid,'')
        ls=[x.strip() for x in re.split(r'\s{2,}|: ',h) if x.strip(' >')]
        if ls: e=min(t,n/FPS)-.4; hud.append(dict(t0=e-3,t1=e,x=.5,y=.14,w=680,title=ls[0],lines=ls[1:4])); sfx.append([round(e-3,2),'chime'])
    A=H+'/ai_shots.json'; J=json.load(open(A,encoding='utf-8')); J[i]=dict(src=src,a=0,frames=n,vol=1.0,bed='bed_soft' if i in('ep03_sceneB','ep06_sceneB') else 'bed_up',huds=hud,subs=[],sfx=sfx); json.dump(J,open(A,'w',encoding='utf-8'),indent=1)
    subprocess.run(['py',H+'/ai_install.py',i],check=True,stderr=subprocess.DEVNULL)
def go():
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001) # no idle sleep while this runs
    if subprocess.run(['py',R+'/fastget.py'],env={**os.environ,'N':'8'}).returncode: sys.exit('Downloads are not finished. Say go again to resume.')
    setup(); p=server(); ids=[q['id'] for q in json.load(open(K+'/prompts/long/scenes.json'))]; bad=[]
    try:
        cast(p)
        for i in ids:
            if os.path.exists(f'{K}/local_drafts/{i}/installed'): continue
            if os.path.exists(f'{K}/ai_drafts/{i}.mp4'): print('keeping the finished website version of',i,flush=True); continue
            for attempt in (1,2):
                try: make(i); install(i); open(f'{K}/local_drafts/{i}/installed','w').close(); print('SCENE DONE',i,flush=True); break
                except (SystemExit,Exception) as e:
                    if TRIP: raise SystemExit('SAFETY STOP: '+TRIP[-1])
                    print('problem',i,str(e)[:600],flush=True)
                    if attempt==2: bad.append(i)
                    if p and p.poll() is not None or p is None: p=server()
            n=i[3:4]; last=[x for x in ids if x.startswith(i[:4])][-1]
            if i==last:
                for v in ([],['--vertical']): subprocess.run(['py',H+'/autorun.py','build',n]+v)
    finally:
        if p: p.terminate()
    for v in ([],['--vertical']): subprocess.run(['py',H+'/autorun.py','season']+v)
    print('ALL DONE' if not bad else 'DONE EXCEPT '+', '.join(bad))
def make(name):
    S={'style':STYLE,'sound':SOUND,**json.load(open(f'{H}/local_scenes/{name}.json',encoding='utf-8'))}; O=f'{K}/local_drafts/{name}'; os.makedirs(O,exist_ok=True)
    a=sys.argv; only=int(a[a.index('--only')+1]) if '--only' in a else None; seed=int(a[a.index('--seed')+1]) if '--seed' in a else 7
    p=server(); files=[]
    try:
        for i,s in enumerate(S['shots'],1):
            f=f'{O}/{i:02}.mp4'; files.append(f)
            if only and i!=only or os.path.exists(f) and '--redo' not in a: continue
            img=None
            if s.get('start')=='last': # carry on from the previous shot's final frame
                img=f'{name}_{i}_last.png'; subprocess.run(['ffmpeg','-v','error','-y','-sseof','-0.1','-i',files[-2],'-update','1','-frames:v','1',f'{C}/ComfyUI/input/{img}'],check=True)
            elif s.get('start'): img=s['start']+'.png'; shutil.copyfile(f'{K}/refs/keyframes/{img}',f'{C}/ComfyUI/input/{img}')
            fr=int(s['sec']*FPS)//8*8+1; t=time.time(); v=run_graph(graph(img,S['style']+' '+s['action']+' '+S['sound'],fr,seed+i,f'studio/{name}_{i:02}'),p,f'{name} shot {i}')
            shutil.copyfile(v,f); print(f'shot {i}: {fr/FPS:.1f}s made in {time.time()-t:.0f}s',flush=True)
    finally:
        if p: p.terminate()
    if not only and all(map(os.path.exists,files)):
        cmd=['ffmpeg','-v','error','-y']; [cmd.extend(['-i',f]) for f in files]; n=len(files)
        fc=''.join(f'[{i}:v]scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1,unsharp=5:5:0.6[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.04[a{i}];' for i in range(n))
        fc+=''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[v][b];[b]loudnorm=I=-16:TP=-1.5,aresample=48000[a]'
        subprocess.run(cmd+['-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','h264_nvenc','-preset','p5','-cq','18','-b:v','0','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',f'{O}/{name}_1080p.mp4'],check=True); print('joined',f'{O}/{name}_1080p.mp4')
if __name__=='__main__':
    {'setup':setup,'go':go}.get(sys.argv[1],lambda:make(sys.argv[2]))()
