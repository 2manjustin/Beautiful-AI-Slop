"""render.py EP [--preview] [--shot shotNN]
Preview: one frame per second per shot -> out/epNN_<shot>_sheet.jpg
Full: silent video -> out/epNN_<shot>.mp4"""
import sys, os, subprocess, threading, tempfile, shutil, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out', exist_ok=True)
ep = sys.argv[1].zfill(2); prev = '--preview' in sys.argv
shot = sys.argv[sys.argv.index('--shot') + 1] if '--shot' in sys.argv else ''
procs, done, errs = {}, threading.Event(), []
def ff(s):
    b = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '24', '-i', '-']
    if prev: b += ['-vf', 'scale=640:-1,tile=3x4', '-frames:v', '1', '-update', '1', f'out/ep{ep}_{s}_sheet.jpg']
    else: b += ['-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '19', '-b:v', '0', '-pix_fmt', 'yuv420p', f'out/ep{ep}_{s}.mp4']
    return subprocess.Popen(b, stdin=subprocess.PIPE)
class H(SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.json': 'application/json'}
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def do_POST(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        d = self.rfile.read(int(self.headers.get('Content-Length') or 0)); s = q.get('shot')
        try:
            if u.path == '/frame': procs.setdefault(s, None) or procs.__setitem__(s, ff(s)); procs[s].stdin.write(d)
            elif u.path == '/end': procs[s].stdin.close(); procs[s].wait(); print('OK', s, flush=True)
            elif u.path == '/err': errs.append(s); print('ERROR', s, d.decode(), flush=True)
            elif u.path == '/done': done.set()
            c = 200
        except OSError as e: print('PIPE', s, e, flush=True); c = 500
        self.send_response(c); self.send_header('Content-Length', '0'); self.end_headers()
srv = ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
prof = tempfile.mkdtemp(prefix='render_edge_')
url = f'http://127.0.0.1:{srv.server_port}/page.html?ep={ep}&step={24 if prev else 1}' + (f'&shot={shot}' if shot else '')
t = time.time()
e = subprocess.Popen([r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', '--headless=new', f'--user-data-dir={prof}', '--no-first-run', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--disable-background-timer-throttling', '--window-size=800,600', url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ok = done.wait(60 if prev else 420)
e.terminate(); time.sleep(.4); shutil.rmtree(prof, ignore_errors=True)
print('finished' if ok else 'TIMED OUT', round(time.time() - t, 1), 's', 'errors:', errs)
sys.exit(0 if ok and not errs else 1)
