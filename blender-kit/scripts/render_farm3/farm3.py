"""farm3.py : one batch of frames on one named computer (PC, Mac, Mac2 ...). Same steps, locks and renderer (worker.py) as S5/studio_farm/farm.py, which stays unchanged; only the address, folder and lock come from workers.json"""
import json, os, re, sys, time
C = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); L4 = "C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4"; F = L4 + "/S5/studio_farm"
sys.path.insert(0, F); import farm as A
def settings(): return json.load(open(C + "/workers.json", encoding="utf-8"))
def cfg(w):
    x = dict(settings()[w])
    if x.get("from"): x.update(address=A.CF["mac"], dir=A.CF["mac_dir"], blender=A.CF["mac_blender"], lock=A.CF["mac_lock"])
    elif x.get("lock") and "/" not in x["lock"]: x["lock"] = f"{L4}/{x['lock']}"
    return x
def usable(): return [w for w, x in settings().items() if isinstance(x, dict) and x.get("enabled") and (w == "PC" or cfg(w).get("address"))]
def _safe(x):
    assert re.fullmatch(r"[\w.-]+@[\w.-]+", x["address"]) and re.fullmatch(r"brick_render(/[\w-]+)+", x["dir"]), "address or folder in workers.json looks wrong"; return x
def ssh(x, c, t=None): return A.cmd([A.B + "ssh.exe", *A.O, x["address"], c], t)
def scp(t, *a): return A.cmd([A.B + "scp.exe", "-q", *A.O, *a], t)
def mac(w, j, tmp):
    x = _safe(cfg(w)); M, R, n = x["address"], x["dir"], j["name"]; assert re.fullmatch(r"[0-9a-f]{10}", n); p = f"{tmp}/mac_jobs.json"; json.dump([dict(j, shot=f"shots/{n}")], open(p, "w"))
    k, t = ssh(x, f"mkdir -p {R}/shots/{n}", 30)
    if k: return k, [f"{w} can't be reached"]
    k, t = scp(60, f"{F}/worker.py", f"{F}/layers.py", f"{F}/portable.py", p, f"{M}:{R}/")
    if not k: k, t = scp(600, "-r", f"{j['shot']}/pack", f"{M}:{R}/shots/{n}/")
    if k: return k, t or [f"copying to {w} failed"]
    with A.locked(x["lock"], 5): k, t = ssh(x, f"cd {R} && caffeinate -is {x['blender']} -b --factory-startup -P worker.py -- mac_jobs.json 2>&1")
    q, u = scp(600, "-r", f"{M}:{R}/shots/{n}/{j['out']}", f"{j['shot']}/")
    if not (k or q): ssh(x, f"rm -rf {R}/shots/{n}", 30)      # only this batch's own copy
    return k or q, t + u
def one(w, j, tmp):
    """-> seconds per frame as the renderer measured it (None if unknown). Tried twice; the caller looks which frames are there"""
    os.makedirs(tmp, exist_ok=True); spf = None
    for i in (1, 2):
        if not A.missing(j): break
        A.say(w, "takes", j["label"], f"({len(A.missing(j))} frames)"); t = time.time()
        try: k, out = A.pc([j], tmp) if w == "PC" else mac(w, j, tmp)
        except Exception as e: k, out = 1, [repr(e)]
        for l in out: m = re.search(r"([\d.]+)s per frame", l); spf = float(m[1]) if m else spf
        A.say(w, "FAILED" if A.missing(j) else "finished", j["label"], f"{time.time() - t:.0f}s |", " | ".join(out[-3:] if A.missing(j) else out[-1:]))
    return spf
def link(w):
    """first look at a newly linked Mac: chip, free space, Blender version. Changes nothing there"""
    import subprocess; x = _safe(cfg(w)); r = subprocess.run([A.B + "ssh.exe", *A.O, x["address"], f"sysctl -n machdep.cpu.brand_string; sw_vers -productVersion; df -g ~ | tail -1; {x['blender']} --version | head -1"], capture_output=True, text=True, timeout=60); print(r.stdout + r.stderr); want = settings()["blender_version"]
    ok = r.returncode == 0 and re.search(rf"Blender {re.escape(want)}\b", r.stdout); print(w, "OK" if ok else f"NOT READY: needs Blender {want} and a login by SSH key"); return bool(ok)
