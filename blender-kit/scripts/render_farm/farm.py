"""farm.py jobs.json : shares whole shots between this PC and the MacBook. jobs = [{"shot": folder name in shots/, "start", "end", "camera": "still"|"moving"}]
Each computer takes the next shot when free. Finished shots get a .done file, so it can be stopped and restarted. A shot that fails on the Mac goes back in the queue."""
import json, os, subprocess, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); S = f"{H}/shots"; PY = "C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe"; B = "C:/Windows/System32/OpenSSH/"; O = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=3"]
M = "<REDACTED:MAC_USER>@<REDACTED:MAC_ADDRESS>"; R = "brick_render/farm"; SPP = "32"; lock = threading.Lock(); jobs = json.load(open(sys.argv[1])); n = lambda j: j["end"] - j["start"] + 1
todo = sorted([j for j in jobs if not os.path.exists(f"{S}/{j['shot']}.done")], key=n); busy = set(); report = []
def say(*x): print(time.strftime("%H:%M:%S"), *x, flush=True)
def run(cmd): 
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace"); t = [l for l in (p.stdout + p.stderr).splitlines() if "FARM" in l or "Error" in l and "HIP" not in l]; return p.returncode, t
def pc(j):
    return run([PY, f"{H}/worker.py", f"{S}/{j['shot']}", str(j["start"]), str(j["end"]), SPP, j["camera"]])
def mac(j):
    s = j["shot"]
    for c in (["ssh.exe", *O, M, f"mkdir -p {R}/shots"], ["scp.exe", "-q", "-r", *O, f"{H}/worker.py", f"{H}/layers.py", f"{H}/portable.py", f"{M}:{R}/"], ["scp.exe", "-q", "-r", *O, f"{S}/{s}", f"{M}:{R}/shots/"]):
        k, t = run([B + c[0], *c[1:]])
        if k: return k, t or ["could not reach the Mac"]
    k, t = run([B + "ssh.exe", *O, M, f"cd {R} && caffeinate -i /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P worker.py -- shots/{s} {j['start']} {j['end']} {SPP} {j['camera']} 2>&1"])
    if k: return k, t
    k, u = run([B + "scp.exe", "-q", "-r", *O, f"{M}:{R}/shots/{s}/frames", f"{S}/{s}/"]); return k, t + u
def complete(j): return all(os.path.exists(f"{S}/{j['shot']}/frames/{f:04d}.png") for f in range(j["start"], j["end"] + 1))
def loop(who, fn):
    bad = 0
    while bad < 2:
        with lock:
            if not todo and not busy: return
            j = (todo.pop() if who == "PC" else todo.pop(0)) if todo else None      # PC takes the longest, the Mac the shortest
            if j: busy.add(j["shot"])
        if not j: time.sleep(1); continue
        t = time.time(); say(who, "starts", j["shot"], n(j), "frames"); k, out = fn(j); ok = k == 0 and complete(j)
        with lock:
            busy.discard(j["shot"])
            if ok: open(f"{S}/{j['shot']}.done", "w").write(who); report.append((who, n(j), time.time() - t)); bad = 0
            else: todo.append(j); todo.sort(key=n); bad += 1
        say(who, "finished" if ok else "FAILED", j["shot"], f"{time.time() - t:.0f}s", "|", " | ".join(out[-3:]))
    say(who, "stopped after two failures; its shots stay in the queue")
t0 = time.time(); T = [threading.Thread(target=loop, args=a) for a in (("PC", pc), ("Mac", mac))]; [t.start() for t in T]; [t.join() for t in T]
for w in ("PC", "Mac"): x = [r for r in report if r[0] == w]; say(w, len(x), "shots,", sum(r[1] for r in x), "frames")
say("total", f"{time.time() - t0:.0f}s", "ALL DONE" if not todo else f"NOT finished: {[j['shot'] for j in todo]}"); sys.exit(bool(todo))
