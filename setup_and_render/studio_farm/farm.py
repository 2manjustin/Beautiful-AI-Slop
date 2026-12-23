"""farm.py - shares jobs between this PC and the MacBook. run(jobs) -> list of jobs that did not finish. Each computer takes the next batch when free;
a batch that fails goes back in the queue, a computer with two failures in a row stops. Locks (config.json) keep other programs off the card meanwhile."""
import glob, contextlib, json, os, re, subprocess, threading, time
H = os.path.dirname(os.path.abspath(__file__)); CF = json.load(open(f"{H}/config.json")); B = CF["ssh"]; O = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=3"]
def say(*x): print(time.strftime("%H:%M:%S"), *x, flush=True)
def cmd(c, t=None):
    try: p = subprocess.run(c, capture_output=True, text=True, errors="replace", timeout=t)
    except subprocess.TimeoutExpired: return 1, ["took too long"]
    return p.returncode, [l for l in (p.stdout + p.stderr).splitlines() if "FARM" in l or "Error" in l and "HIP" not in l]


@contextlib.contextmanager
def locked(path, stale):
    """same rule as gpu.sh / still_mac.sh: the lock is a folder; one that nobody refreshed for `stale` minutes belongs to a dead job"""
    if not path or not os.path.isdir(os.path.dirname(path)): yield; return
    T = os.path.join(os.path.dirname(path), "gpu_tests"); test = os.environ.get("GPU_TEST"); me = f"{T}/{os.getpid()}.wait"; pc_ = os.path.basename(path) == "gpu.lock" and os.path.isdir(T)
    while True:
        if pc_ and test: open(me, "w").close()      # as in gpu.sh: small tests go first
        elif pc_ and any(time.time() - os.path.getmtime(w) < 60 for w in glob.glob(T + "/*.wait") if os.path.exists(w)): time.sleep(1.5); continue
        try:
            os.mkdir(path)
            if pc_ and test: os.remove(me)
            break
        except (FileExistsError, PermissionError):
            with contextlib.suppress(OSError):
                if time.time() - os.path.getmtime(path) > stale * 60: os.rmdir(path); continue
            time.sleep(1)
    stop = threading.Event()
    def beat():
        while not stop.wait(30):
            with contextlib.suppress(OSError): os.utime(path)
    threading.Thread(target=beat, daemon=True).start()
    try: yield
    finally:
        stop.set()
        with contextlib.suppress(OSError): os.rmdir(path)


def missing(j): return [f for f in j["frames"] if not os.path.exists(f"{j['shot']}/{j['out']}/{f:04d}.png")]


def pc(js, tmp):
    p = f"{tmp}/pc_jobs.json"; json.dump(js, open(p, "w"))
    with locked(CF.get("pc_lock"), 8): return cmd([CF["python"], f"{H}/worker.py", p])


def mac(js, tmp):
    M, R = CF["mac"], CF["mac_dir"]; p = f"{tmp}/mac_jobs.json"; rj = [dict(j, shot=f"shots/{j['name']}") for j in js]; json.dump(rj, open(p, "w")); assert all(re.fullmatch(r"[0-9a-f]{10}", j["name"]) for j in js)
    k, t = cmd([B + "ssh.exe", *O, M, f"mkdir -p {R}/shots " + " ".join(f"{R}/shots/{j['name']}" for j in js)], 30)
    if k: return k, ["the Mac can't be reached"]
    k, t = cmd([B + "scp.exe", "-q", *O, f"{H}/worker.py", f"{H}/layers.py", f"{H}/portable.py", p, f"{M}:{R}/"], 60)
    for j in js:
        if not k: k, t = cmd([B + "scp.exe", "-q", "-r", *O, f"{j['shot']}/pack", f"{M}:{R}/shots/{j['name']}/"], 600)
    if k: return k, t or ["copying to the Mac failed"]
    with locked(CF.get("mac_lock"), 5): k, t = cmd([B + "ssh.exe", *O, M, f"cd {R} && caffeinate -i {CF['mac_blender']} -b --factory-startup -P worker.py -- mac_jobs.json 2>&1"])
    for j in js:
        q, u = cmd([B + "scp.exe", "-q", "-r", *O, f"{M}:{R}/shots/{j['name']}/{j['out']}", f"{j['shot']}/"], 600); k = k or q; t += u
    if not k: cmd([B + "ssh.exe", *O, M, "rm -rf " + " ".join(f"{R}/shots/{j['name']}" for j in js)], 30)      # only this run's own copies
    return k, t


def run(jobs, tmp, batch=1, use=("PC", "Mac")):
    todo = sorted([j for j in jobs if missing(j)], key=lambda j: len(missing(j))); busy = [0]; lk = threading.Lock(); os.makedirs(tmp, exist_ok=True); t0 = time.time(); total = sum(len(missing(j)) for j in todo); done = [0]
    def loop(who, fn):
        bad = 0
        while bad < 2:
            with lk:
                js = [todo.pop(-1 if who == "PC" else 0) for _ in range(min(batch, len(todo)))]; busy[0] += len(js)
                if not js and not busy[0]: return
            if not js: time.sleep(.5); continue
            n = sum(len(missing(j)) for j in js); say(who, "takes", ", ".join(j["label"] for j in js), f"({n} frames)"); t = time.time()
            try: k, out = fn(js, tmp)
            except Exception as e: k, out = 1, [repr(e)]
            left = [j for j in js if missing(j)]
            with lk: busy[0] -= len(js); todo.extend(left); todo.sort(key=lambda j: len(missing(j))); done[0] += n - sum(len(missing(j)) for j in left)
            bad = bad + 1 if left else 0; say(who, "FAILED" if left else "finished", ", ".join(j["label"] for j in js), f"{time.time() - t:.0f}s | {done[0]}/{total} frames |", " | ".join(out[-1:] if not left else out[-3:]))
        say(who, "stopped after two failures; its shots stay in the queue")
    T = [threading.Thread(target=loop, args=(w, dict(PC=pc, Mac=mac)[w])) for w in use]; [t.start() for t in T]; [t.join() for t in T]
    if total: say(f"render time {time.time() - t0:.0f}s")
    return [j for j in jobs if missing(j)]
