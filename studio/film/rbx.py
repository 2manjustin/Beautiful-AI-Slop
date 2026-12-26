"""Own Roblox Studio for these jobs: starts it with our local place, talks to it through Studio's own connector, serves local files to it on 127.0.0.1 and closes only what it started. Nothing is uploaded or published."""
import subprocess,json,os,sys,time,threading,queue,base64,http.server,socketserver
W='';RB=os.path.expandvars(r'%LOCALAPPDATA%\Roblox')
CAP='local __o={} local function print(...) local t={...} for i=1,select("#",...) do t[i]=tostring(t[i]) end __o[#__o+1]=table.concat(t," ") end local function warn(...) print("WARN",...) end '
def pids():
    r=subprocess.run(['powershell','-NoProfile','-Command',"Get-Process RobloxStudioBeta -ErrorAction SilentlyContinue | Where-Object { -not $_.HasExited } | ForEach-Object { $_.Id }"],capture_output=True,text=True).stdout.split();return {int(x) for x in r}
class Studio:
    def __init__(s,place):
        s.place=place;s.t0=time.time();s.pid=None
        for _ in range(20):      # our last window may still be shutting down
            s.before=pids()
            if not s.before: break
            time.sleep(1)
        if s.before: raise SystemExit('Studio is already open (not ours): '+str(s.before))
        v=max((os.path.getmtime(f'{RB}/Versions/{d}/RobloxStudioBeta.exe'),d) for d in os.listdir(RB+'/Versions') if os.path.exists(f'{RB}/Versions/{d}/RobloxStudioBeta.exe'))[1]
        s.exe=subprocess.Popen([f'{RB}/Versions/{v}/RobloxStudioBeta.exe',place]);s.pid=s.exe.pid
        s.P=subprocess.Popen(['cmd.exe','/c',RB+r'\mcp.bat'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,encoding='utf-8');s.Q=queue.Queue();threading.Thread(target=lambda:[s.Q.put(l) for l in s.P.stdout],daemon=True).start();s.n=0
        s.rpc('initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'film','version':'1'}});s.send({'method':'notifications/initialized'});s.id=None
        name=os.path.splitext(os.path.basename(place))[0]
        while time.time()-s.t0<150:
            t=s.tool('list_roblox_studios',raw=1);
            try: L=json.loads(t).get('studios',[])
            except ValueError: L=[]
            M=[x for x in L if name in json.dumps(x)]
            if M: s.id=next(str(M[0][k]) for k in('studio_id','id','studioId') if k in M[0]);break
            time.sleep(1.5)
        else: s.close();raise SystemExit('Studio did not connect: '+t)
        print(f'studio ready after {time.time()-s.t0:.0f} s',flush=True)
    def send(s,m): s.P.stdin.write(json.dumps({'jsonrpc':'2.0',**m})+'\n');s.P.stdin.flush()
    def rpc(s,method,params,wait=120):
        s.n+=1;s.send({'id':s.n,'method':method,'params':params})
        while True:
            l=s.Q.get(timeout=wait)
            try: m=json.loads(l)
            except ValueError: continue
            if m.get('id')==s.n and 'method' not in m:
                if 'error' in m: raise RuntimeError(json.dumps(m['error']))
                return m['result']
    def tool(s,name,raw=0,**a):
        if getattr(s,'id',None): a['studio_id']=s.id
        r=s.rpc('tools/call',{'name':name,'arguments':a});
        if raw==2: return r
        t='\n'.join(c['text'] for c in r.get('content',[]) if c['type']=='text')
        if r.get('isError') and not raw: raise RuntimeError(t)
        return t
    def lua(s,code): return s.tool('execute_luau',code=CAP+code+'\nreturn table.concat(__o,"\\n")',datamodel_type='Edit')
    def shot(s,out,**a):
        r=s.tool('screen_capture',raw=2,capture_id='ScreenCapture_1',datamodel_type='Edit',**a);t=''
        for c in r['content']:
            if c['type']=='image': open(out,'wb').write(base64.b64decode(c['data']));return out
            t+=c.get('text','')
        raise RuntimeError(t)
    def close(s):
        try: s.P.kill()
        except Exception: pass
        for p in pids()-s.before: subprocess.run(['taskkill','/PID',str(p),'/T','/F'],capture_output=True)      # only windows that were not there before this job
