"""fastget.py: resumable multi-connection download of the model files, each checked against Hugging Face's published sha256."""
import os,sys,json,time,hashlib,threading,urllib.request,queue
D='C:/Users/justi/ComfyUI-Local/dl/'; B='https://huggingface.co/'; S=32<<20; N=int(os.environ.get('N','16')); LIM=float(os.environ.get('LIMIT','1e9'))
F=[('unsloth/LTX-2.3-GGUF','vae/ltx-2.3-22b-distilled_audio_vae.safetensors'),('unsloth/LTX-2.3-GGUF','vae/ltx-2.3-22b-distilled_video_vae.safetensors'),('unsloth/LTX-2.3-GGUF','text_encoders/ltx-2.3-22b-distilled_embeddings_connectors.safetensors'),
   ('unsloth/LTX-2.3-GGUF','distilled-1.1/ltx-2.3-22b-distilled-1.1-Q3_K_M.gguf'),('Comfy-Org/ltx-2','split_files/text_encoders/gemma_3_12B_it_fp4_mixed.safetensors')]
def save(st,done): # written whole or not at all, so a sudden shutdown cannot damage it
    with open(st+'.tmp','w') as f: json.dump(sorted(done),f); f.flush(); os.fsync(f.fileno())
    os.replace(st+'.tmp',st)
def load(st):
    try: return set(json.load(open(st)))
    except ValueError: print('progress note damaged, fetching again',st,flush=True); return set()
q=queue.Queue(); got=[0]; lk=threading.Lock(); info={}; t0=time.time()
for r,p in F:
    n=p.split('/')[-1]
    import glob
    if os.path.exists(D+n) or glob.glob('C:/Users/justi/ComfyUI-Local/ComfyUI_windows_portable/ComfyUI/models/*/'+n): print('have',n); continue
    m=next(x for x in json.load(urllib.request.urlopen(f'{B}api/models/{r}/tree/main?recursive=true',timeout=30)) if x['path']==p)
    z=m['size']; part=D+n+'.part'; st=D+n+'.json'
    if os.path.exists(st): done=load(st)
    else:  # the old download was sequential, so its whole blocks are good
        h=os.path.getsize(part) if os.path.exists(part) else 0; done=set(range(h//S))
        save(st,done)
    with open(part,'ab'): pass
    with open(part,'r+b') as f: f.truncate(z)
    info[n]=dict(z=z,sha=m['lfs']['oid'],done=done,part=part,st=st,url=f'{B}{r}/resolve/main/{p}',k=-(-z//S))
    for i in range(info[n]['k']):
        if i not in done: q.put((n,i))
print('blocks left',q.qsize(),flush=True)
def work():
    while time.time()-t0<LIM:
        try: n,i=q.get_nowait()
        except queue.Empty: return
        I=info[n]; a=i*S; b=min(a+S,I['z'])-1
        try:
            d=urllib.request.urlopen(urllib.request.Request(I['url'],headers={'Range':f'bytes={a}-{b}','User-Agent':'python-download'}),timeout=60).read(); assert len(d)==b-a+1
            with open(I['part'],'r+b') as f: f.seek(a); f.write(d); f.flush(); os.fsync(f.fileno())
            with lk: I['done'].add(i); save(I['st'],I['done']); got[0]+=len(d)
        except Exception as e: print('retry',n,i,repr(e)[:160],flush=True); q.put((n,i)); time.sleep(3)
T=[threading.Thread(target=work) for _ in range(N)]; [t.start() for t in T]; last=0
while any(t.is_alive() for t in T):
    time.sleep(1)
    if time.time()-last>60: last=time.time(); print(f'{got[0]/1e9:.2f} GB, {got[0]/1e6/(time.time()-t0):.1f} MB/s',flush=True)
print(f'{got[0]/1e6/(time.time()-t0):.1f} MB/s average'); bad=0
for n,I in info.items():
    if len(I['done'])<I['k']: print('partial',n,len(I['done']),'/',I['k']); bad=1; continue
    h=hashlib.sha256()
    with open(I['part'],'rb') as f:
        while c:=f.read(1<<24): h.update(c)
    if h.hexdigest()==I['sha']: os.rename(I['part'],D+n); os.remove(I['st']); print('OK verified',n)
    else: print('BAD',n); os.remove(I['st']); os.rename(I['part'],I['part']+'.bad'); bad=1
sys.exit(bad)
