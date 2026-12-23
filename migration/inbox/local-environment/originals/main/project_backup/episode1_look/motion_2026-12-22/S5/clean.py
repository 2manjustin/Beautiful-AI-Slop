import os,re,glob,sys,shutil,json,time
KEEP={open(p).read().strip() for p in glob.glob('work/ix_*.txt')}|{'5ffe22b620','7eaae4160b','544427d531','6065a442a2','08017ce01d','18f18442a7'}
for p in [q for z in ('S1','S3','S4','S7','N_mo') for e in ('py','txt','json','md','sh') for q in glob.glob(f'../{z}/**/*.{e}',recursive=True)]+glob.glob('../*.md')+glob.glob('../*.sh'):
    try: KEEP|=set(re.findall(r'(?<![0-9a-f])[0-9a-f]{10}(?![0-9a-f])',open(p,encoding='utf-8',errors='replace').read()))
    except OSError: pass
txt=''.join(open(p,encoding='utf-8',errors='replace').read() for p in ['episode/clips.json',*glob.glob('stories/booth_four_studio/*.json')])
hx=lambda n: re.fullmatch('[0-9a-f]{10}',n)
size=lambda d: sum(os.path.getsize(os.path.join(a,f)) for a,_,F in os.walk(d) for f in F)/1e6
D=[]
for d in sorted(glob.glob('work/*')):
    n=os.path.basename(d)
    if os.path.isdir(d) and n not in KEEP and n not in txt and not (n.startswith('tmp_') and n.split('_')[1] in KEEP) and (hx(n) or re.fullmatch(r'c\w+_v\d+|part_c\w+|nb|t4c|tmp_[0-9a-f]{10}_\w+',n)): D.append(d)
R=[]
for d in sorted(glob.glob('stories/*_studio/shots/*')):
    n=os.path.basename(d)
    if hx(n): (R if n in txt or n in KEEP or any(q in os.listdir(d) for q in ('final','full','big','stills')) else D).append(d)
t0=min(os.path.getmtime(d) for d in D); print(len(D),'folders',round(sum(map(size,D))),'MB; oldest',time.strftime('%d %H:%M',time.localtime(t0)),'| referenced, kept:',len(R),round(sum(map(size,R))),'MB')
print(' '.join(f"{os.path.basename(d)}:{size(d):.0f}" for d in D if d.startswith('work')))
if any(os.path.islink(os.path.join(a,x)) or os.path.isjunction(os.path.join(a,x)) for d in D for a,B,_ in os.walk(d) for x in B): print('LINKS INSIDE'); sys.exit()
if 'go' in sys.argv:
    free=shutil.disk_usage('.').free
    for d in D: shutil.rmtree(d)
    b1=[p for p in glob.glob('work/*/pack/*.blend1')]; [os.remove(p) for p in b1]; print('deleted',len(D),'folders and',len(b1),'.blend1 | free',round(free/1e9,1),'->',round(shutil.disk_usage('.').free/1e9,1),'GB')
