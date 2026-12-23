"""Queue for the long scenes.  next | done ID URL | fail ID REASON | build N [--vertical] | season [--vertical] | status"""
import sys,os,json,re,subprocess,time,types
H=os.path.dirname(os.path.abspath(__file__)); K=os.path.normpath(H+'/../kit/yale-quest-kit'); SF=H+'/autorun_state.json'
Q=json.load(open(K+'/prompts/long/scenes.json')); P=json.load(open(K+'/series_plan.json',encoding='utf-8'))
st=json.load(open(SF)) if os.path.exists(SF) else {}
save=lambda: json.dump(st,open(SF,'w'),indent=1)
left=[q for q in Q if st.get(q['id'],{}).get('s') not in('done','skipped')]
cmd=sys.argv[1]
def plan_ai():
    p=json.loads(json.dumps(P))
    for e in p['episodes']:
        k=f"ep{e['number']:02}"; out=[]; used=set()
        for s in e['shots']:
            q=next((q for q in Q if q['id'].startswith(k) and s['id'] in q['shots'] and os.path.exists(f"{K}/clips/{k}/{q['id'][5:]}.mp4")),None)
            if not q: out.append(s)
            elif q['id'] not in used: used.add(q['id']); out.append({**s,'id':q['id'][5:]})
        e['shots']=out
    return p
def ms():
    sys.path.insert(0,K); import make_series as m; return m
def args(): return types.SimpleNamespace(size='1080p',vertical='--vertical' in sys.argv,placeholders=False,no_cards=False)
if cmd=='status':
    for q in Q: print(q['id'],f"{q['sec']}s",st.get(q['id'],{'s':'waiting'}))
elif cmd=='next':
    if not left: print('ALL DONE'); sys.exit()
    q=left[0]; print(f"{q['id']} | {q['sec']} seconds | {len(left)} left\n"+open(f"{K}/prompts/long/{q['id']}.txt",encoding='utf-8').read())
elif cmd=='fail':
    d=st.setdefault(sys.argv[2],{'s':'retry','n':0}); d['n']=d.get('n',0)+1; d['why']=' '.join(sys.argv[3:]); d['s']='skipped' if d['n']>=2 else 'retry'; save(); print(d)
elif cmd=='done':
    i,url=sys.argv[2:4]; q=next(q for q in Q if q['id']==i); assert url.startswith('https://d8j0ntlcm91z4.cloudfront.net/')
    assert url not in [v.get("url") for v in st.values()] and "070359_eb10450a" not in url, "this clip was already used"
    f=f'{K}/ai_drafts/{i}.mp4'; subprocess.run(['curl','-fsS','--max-time','60','-o',f,url],check=True)
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    if abs(d-q["sec"])>2: sys.exit(f'WRONG LENGTH {d} expected {q["sec"]}: probably the wrong video')
    ep=next(e for e in P['episodes'] if i.startswith(f"ep{e['number']:02}")); hud=[]; sfx=[]
    for sid,(a,b) in zip(q['shots'],q['windows']):
        h=next(s for s in ep['shots'] if s['id']==sid).get('hud','') or {'ep05_sceneBshot03':'ACCEPTED  WELCOME TO YALE'}.get(i+sid,'')
        if not h: continue
        ls=[x.strip() for x in re.split(r'\s{2,}|: ',h) if x.strip(' >')]; t1=min(b,d)-.4
        hud.append(dict(t0=t1-3.4,t1=t1,x=.5,y=.14,w=680,title=ls[0],lines=ls[1:4])); sfx.append([round(t1-3.4,2),'chime'])
    A=H+'/ai_shots.json'; J=json.load(open(A,encoding='utf-8')); J[i]=dict(src=i,a=0,frames=int(d*24),bed='bed_soft' if i in('ep03_sceneB','ep06_sceneB') else 'bed_up',huds=hud,subs=[],sfx=sfx); json.dump(J,open(A,'w',encoding='utf-8'),indent=1)
    subprocess.run(['py',H+'/ai_install.py',i],check=True,stderr=subprocess.DEVNULL); st[i]=dict(s='done',url=url,at=time.strftime('%Y-%m-%d %H:%M')); save(); print('installed',i,'left',len(left)-1)
elif cmd=='build':
    m=ms(); p=plan_ai(); e=p['episodes']; n=int(sys.argv[2])-1; m.build_episode(p,e[n],e[n+1] if n+1<len(e) else None,args(),m.find_font())
elif cmd=='season':
    v='_vertical' if '--vertical' in sys.argv else ''; E=K+'/episodes'
    fs=sorted(f for f in os.listdir(E) if re.match(r'EP\d\d_',f) and f.endswith(f'_1080p{v}.mp4')); open(E+f'/list{v}.txt','w').write(''.join(f"file '{f}'\n" for f in fs))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'list{v}.txt','-c','copy',f'FULL_SEASON_1080p{v}.mp4'],cwd=E,check=True); os.remove(E+f'/list{v}.txt'); print('season',len(fs),'episodes')
