"""ai_install.py ID... : AI draft -> 1080p + quest panels + captions + music/sfx -> kit clips/. Originals stay in ai_drafts/."""
import sys,os,json,subprocess,threading,tempfile,shutil
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
os.chdir(os.path.dirname(os.path.abspath(__file__))); KIT='../kit/yale-quest-kit'; ALL=json.load(open('ai_shots.json',encoding='utf-8'))
def one(i):
    S=ALL[i]; ep,shot=i.split('_'); assert i!='ep01_shot01'
    d=S['frames']/24; a=S['a']/24; out=f'{KIT}/clips/{ep}/{shot}.mp4'; tmp=f'out/ai_{i}.mp4'
    cmd=['ffmpeg','-v','error','-y','-i',f"{KIT}/ai_drafts/{S['src']}.mp4",'-f','image2pipe','-c:v','png','-r','24','-i','-','-i',f"audio/{S['bed']}.wav"]
    fc=[f"[0:v]trim=start_frame={S['a']}:end_frame={S['a']+S['frames']},setpts=PTS-STARTPTS,scale=1920:1080:flags=lanczos,setsar=1,unsharp=5:5:0.6[v]","[v][1:v]overlay=format=auto,format=yuv420p[o]",
        f"[0:a]atrim={a}:{a+d},asetpts=PTS-STARTPTS,aresample=48000,volume={S.get("vol",1.7)},apad,atrim=0:{d}[a0]",f"[2]aresample=48000,volume=0.16,apad,atrim=0:{d},afade=t=out:st={d-.5}:d=0.5[a1]"]
    for k,(t,s) in enumerate(S['sfx']): cmd+=['-i',f'audio/{s}.wav']; fc.append(f'[{k+3}]aresample=48000,volume=0.45,adelay={int(t*1000)}:all=1[a{k+2}]')
    n=len(S['sfx'])+2; fc.append(''.join(f'[a{k}]' for k in range(n))+f'amix=inputs={n}:normalize=0:duration=longest,alimiter=limit=0.9,atrim=0:{d},aformat=channel_layouts=stereo[a]')
    p=subprocess.Popen(cmd+['-filter_complex',';'.join(fc),'-map','[o]','-map','[a]','-c:v','h264_nvenc','-preset','p5','-cq','18','-b:v','0','-c:a','aac','-b:a','192k','-t',str(d),tmp],stdin=subprocess.PIPE)
    done=threading.Event(); err=[]
    class H(SimpleHTTPRequestHandler):
        protocol_version='HTTP/1.1'; extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.json':'application/json'}
        def log_message(s,*a): pass
        def do_POST(s):
            b=s.rfile.read(int(s.headers.get('Content-Length') or 0)); c=200
            try:
                if s.path=='/frame': p.stdin.write(b)
                else:
                    if s.path=='/err': err.append(b.decode())
                    done.set()
            except OSError as e: err.append(str(e)); done.set(); c=500
            s.send_response(c); s.send_header('Content-Length','0'); s.end_headers()
    srv=ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start(); prof=tempfile.mkdtemp(prefix='ov_edge_')
    e=subprocess.Popen([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe','--headless=new',f'--user-data-dir={prof}','--no-first-run','--disable-background-timer-throttling',f'http://127.0.0.1:{srv.server_port}/overlay.html?id={i}'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ok=done.wait(90); e.terminate()
    try: p.stdin.close()
    except OSError: pass
    rc=p.wait(60); srv.shutdown(); shutil.rmtree(prof,ignore_errors=True)
    if ok and not err and rc==0: shutil.copyfile(tmp,out); return f'OK {i} {d:.2f}s'
    return f'FAILED {i} ok={ok} rc={rc} {err}'
ids=sys.argv[1:] or list(ALL)
with ThreadPoolExecutor(3) as x: r=list(x.map(one,ids))
print('\n'.join(r)); sys.exit(any(s.startswith('FAILED') for s in r))
