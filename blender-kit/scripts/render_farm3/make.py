"""makes final3.py from ../E2_v3/finals/final.py : every change is listed here and must fit exactly once"""
import re
s = open("../E2_v3/finals/final.py", encoding="utf-8").read()
def r(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
s = s[s.index('import sys, os, json'):]
s = '''"""final3.py : finals of Episodes 3 and 4 on the PC and any number of MacBooks (workers.json). Made from ../E2_v3/finals/final.py by make.py; the picture path (scene copy, worker.py, 48 samples, grade, checks) is the same.
  EP=ep03 final3.py release SHOT SCENE_FOLDER "who passed it, when" | serve go | run SHOT,SHOT go | probe SHOT WORKER [frames] | match SHOT WORKER | finish SHOT | aside SHOT | status | link Mac2
Goes to E3_v3/finals (ep03) or E4_v3/finals (ep04). Computers in one "split" group of workers.json share a shot: the first works from the front, the next from the back. Every Mac must first pass the picture comparison with the PC for the look.
PC and Mac wait while an Episode 2 frame is open (finals/go_anyway lifts that); Mac2 does not work for Episode 2 and need not wait. who.json (shot -> computer, list of computers or "later"), order.json, STOP and SHOT/HOLD work as before; SHOT/skip.json = list of frames that must wait.
DRY=1 : no rendering and no contact with any Mac, frames come from the shot's low-res test, everything goes to farm3/_dry; DRY=dead:Mac2 lets that computer fail"""
''' + s
r('H = os.path.dirname(os.path.abspath(__file__)).replace("\\\\", "/"); L4', 'ME = os.path.abspath(__file__).replace("\\\\", "/"); C3 = os.path.dirname(ME); D4 = os.path.dirname(C3); EP = os.environ.get("EP", ""); EP in ("ep03", "ep04") or sys.exit("set EP=ep03 or EP=ep04"); H = f"{D4}/{dict(ep03=\'E3_v3\', ep04=\'E4_v3\')[EP]}/finals"; E2F = D4 + "/E2_v3/finals"; L4')
r('os.path.dirname(H), os.path.dirname(os.path.dirname(H)) + "/BEAUTY", L4 + "/E2"]', 'D4 + "/E2_v3", D4 + "/BEAUTY", L4 + "/E2"]; sys.path.insert(0, C3)')
r('R = H + "/_dry" if DRY', 'R = f"{C3}/_dry/{EP}" if DRY')
r('STEP = dict(PC=8, Mac=12)', 'step = lambda w: 8 if w == "PC" else J(C3 + "/workers.json", {}).get(w, {}).get("batch", 12)')
r('ORDER = json.load(open(os.path.dirname(H) + "/timing.json", encoding="utf-8"))["order"]', 'CONF = {x["id"]: x for x in json.load(open(os.path.dirname(os.path.dirname(os.path.dirname(D4))) + f"/studio/config/{EP}.json", encoding="utf-8"))["shots"]}; ORDER = list(CONF)')
s = re.sub(r"\nEXTRA = .*", "", s, count=1)
a = s.index("    if DRY:\n        os.makedirs(f\"{d}/{out}\""); b = s.index("def grader(spec):")
s = s[:a] + '''    if DRY:
        if os.environ["DRY"] == "dead:" + who: time.sleep(.5); return list(F), None
        os.makedirs(f"{d}/{out}", exist_ok=True); time.sleep((.04 if who == "PC" else .09) * len(F))
        for f in F: t = f"{d}/{out}/{f:04d}.{who}.part"; Image.open(f"{s['source']}/motion/{f:04d}.png").convert("RGB").resize(RES, Image.BICUBIC).save(t, "PNG", compress_level=1); os.replace(t, f"{d}/{out}/{f:04d}.png")
        return [f for f in F if not good(f"{d}/{out}/{f:04d}.png")], 0
    import msvcrt, farm3
    while shutil.disk_usage("D:/").free < 12 * 2**30: print("waiting: under 12 GB free on D", flush=True); time.sleep(30)
    solo = who == "PC" and "_probe_" in out      # one test frame: gpu.lock alone keeps the card to one job
    L = open(f"{L4}/S5/work/farm_{who}.lock", "w")
    while not solo:
        try: msvcrt.locking(L.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError:
            time.sleep(1)
            if who == "PC" and tests_wait(): L.close(); raise Back
    try:
        while who == "PC" and not solo and TURN[1] < 2 and os.path.isdir(L4 + "/gpu.lock"):
            if tests_wait(): raise Back
            time.sleep(1)
        my = who == "PC" and not solo
        if my: TURN[2] = True; (TURN[1] > 1 or None) and os.environ.update(GPU_TEST="1")      # its turn: this one batch queues like a test, otherwise it would never get the card
        spf = farm3.one(who, dict(shot=d, name=s["code"], label=f"{EP} {c} {F[0]}-{F[-1]}", out=out, frames=F, res=RES, spp=SPP, camera=s["camera"]), f"{d}/tmp_{who}")
    finally:
        if who == "PC" and not solo and TURN[2]: os.environ.pop("GPU_TEST", None); TURN[1:] = [0, False, time.time()]
        L.seek(0); solo or msvcrt.locking(L.fileno(), msvcrt.LK_UNLCK, 1); L.close()
    bad = []
    for f in F:
        p = f"{d}/{out}/{f:04d}.png"
        if not good(p): bad.append(f); os.path.exists(p) and os.remove(p)      # damaged on the way: rendered again
    return bad, spf


''' + s[b:]
a = s.index("    import look as LK; lk = b.get"); b = s.index('    if lk != LK.name()')
s = s[:a] + '''    import look as LK; lk = b.get("look", "approved"); G = LK.LOOKS[lk]["grade"]; tm = CONF[c]\n''' + s[b:]
r("timing.json says {tm['frames']}", "studio/config/{EP}.json says {tm['frames']}")
a = s.index('    if not sp and (c == "s9a"'); b = s.index("    if sp and not green"); s = s[:a] + s[b:]
r('for x in ("pack", "probe_PC", "probe_Mac")', 'for x in ("pack", *(os.path.basename(p) for p in glob.glob(d + "/final_probe_*")))')
a = s.index("    if not DRY and R == H:      # the old 67 s"); b = s.index("def probe(c, who, F):"); s = s[:a] + "\n\n" + s[b:]
r('os.environ["GPU_TEST"] = "1"; F = F or', 'os.environ["GPU_TEST"] = "1"; assert who == "PC" or DRY or who in __import__("farm3").usable(), who + " is not enabled in workers.json"; F = F or')
r('def match(c):', 'def match(c, w):'); r('fr = sorted(from_("PC") & from_("Mac"))', 'fr = sorted(from_("PC") & from_(w))')
r('a, b = (f"{R}/{c}/final_probe_{w}/{f}" for w in ("PC", "Mac"))', 'a, b = (f"{R}/{c}/final_probe_{q}/{f}" for q in ("PC", w))')
r('save(f"{R}/{c}/match.json"', 'save(f"{R}/{c}/match_{w}.json"'); r('M[s["look"]] = dict(', 'M[s["look"] + "@" + w] = dict(')
r('H + "/final.py", *a]', 'ME, *a]')
a = s.index("PACE = dict("); b = s.index("def aside(c):")
s = s[:a] + open("run3.py", encoding="utf-8").read() + "\n\n" + s[b:]
r('for w in ("PC", "Mac")}; print("measured', 'for w in sorted({x["who"] for x in v})}; print("measured')
r('str((J(f"{R}/{c}/match.json") or {}).get("ok", "-"))', 'str({os.path.basename(p)[6:-5]: J(p)["ok"] for p in glob.glob(f"{R}/{c}/match_*.json")} or "-")')
r('elif a[0] == "match": match(a[1])', 'elif a[0] == "match": match(a[1], a[2])\n    elif a[0] == "link": sys.exit(0 if __import__("farm3").link(a[1]) else 1)')
r('os.path.dirname(H) + "/motion/work/" + a[1]', 'sys.exit("give the scene folder")')
a = s.index("        who = next((x for x in a if x in"); s = s[:a] + '        run(a[1].split(",") if a[0] == "run" else None)\n'
r('camera=b["camera"], look=lk', 'camera=b.get("camera", "moving"), look=lk')      # Episode 4 builds do not name it; moving = every frame is rendered in full
r('def tests_wait(): return any(', """TURN = [None, 0, False, time.time()]      # last job seen on the card, tests since the last batch of finals, own batch running, end of the last own batch
def watch():
    \"\"\"counts the jobs of others on the card: after two tests, or 3 minutes after its last batch, one batch of 8 finals has its turn (coordinator 2026-12-22 22:22); a running job is never interrupted\"\"\"
    while True:
        try: i = os.stat(L4 + "/gpu.lock").st_ino
        except OSError: i = None
        if i and i != TURN[0]:
            if not TURN[2]: TURN[1] += 1
            TURN[0] = i
        if not TURN[2] and time.time() - TURN[3] > 180: TURN[1] = max(TURN[1], 2)
        time.sleep(.5)
def tests_wait(): return TURN[1] < 2 and tests_queue()
def tests_queue(): return any(""")
r("    while not stop() and not done():\n        W = workers()", "    DRY or threading.Thread(target=watch, daemon=True).start()\n    while not stop() and not done():\n        W = workers()")
open("final3.py", "w", encoding="utf-8").write(s); print("final3.py", len(s), "| still naming the old files:", [k for k in ("timing.json", "EXTRA", "STEP[", "mac_wanted") if k in s])
