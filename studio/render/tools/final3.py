"""final3.py : finals of Episodes 3 and 4 on the PC and any number of MacBooks (workers.json). Made from ../E2_v3/finals/final.py by make.py; the picture path (scene copy, worker.py, 48 samples, grade, checks) is the same.
  EP=ep03 final3.py release SHOT SCENE_FOLDER "who passed it, when" | serve go | run SHOT,SHOT go | probe SHOT WORKER [frames] | match SHOT WORKER | finish SHOT | aside SHOT | status | link Mac2
Goes to E3_v3/finals (ep03) or E4_v3/finals (ep04). Computers in one "split" group of workers.json share a shot: the first works from the front, the next from the back. Every Mac must first pass the picture comparison with the PC for the look.
PC and Mac wait while an Episode 2 frame is open (finals/go_anyway lifts that); Mac2 does not work for Episode 2 and need not wait. who.json (shot -> computer, list of computers or "later"), order.json, STOP and SHOT/HOLD work as before; SHOT/skip.json = list of frames that must wait.
DRY=1 : no rendering and no contact with any Mac, frames come from the shot's low-res test, everything goes to farm3/_dry; DRY=dead:Mac2 lets that computer fail"""
import sys, os, json, time, subprocess, shutil, threading, hashlib, glob
ME = os.path.abspath(__file__).replace("\\", "/"); C3 = os.path.dirname(ME); D4 = os.path.dirname(C3); EP = os.environ.get("EP", ""); EP in ("ep03", "ep04") or sys.exit("set EP=ep03 or EP=ep04"); H = f"{D4}/{dict(ep03='E3_v3', ep04='E4_v3')[EP]}/finals"; E2F = D4 + "/E2_v3/finals"; L4 = "C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4"
os.environ.pop("GPU_TEST", None); os.environ["TMP"] = os.environ["TEMP"] = "D:/AI slop for claude/render_work/tmp"; sys.dont_write_bytecode = True; sys.path[:0] = [L4 + "/S5/studio_farm", L4 + "/S5", D4 + "/E2_v3", D4 + "/BEAUTY", L4 + "/E2"]; sys.path.insert(0, C3)
import numpy as np
from PIL import Image, ImageFilter
DRY = bool(os.environ.get("DRY")); R = f"{C3}/_dry/{EP}" if DRY else H + "/_try" if os.environ.get("TRY") else H; os.makedirs(R, exist_ok=True); step = lambda w: 8 if w == "PC" else J(C3 + "/workers.json", {}).get(w, {}).get("batch", 12); RES = [1080, 1920]; SPP = 48; CONF = {x["id"]: x for x in json.load(open(os.path.dirname(os.path.dirname(os.path.dirname(D4))) + f"/studio/config/{EP}.json", encoding="utf-8"))["shots"]}; ORDER = list(CONF)
J = lambda p, d=None: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d
def save(p, x): t = p + ".part"; json.dump(x, open(t, "w"), indent=1); os.replace(t, p)
def md5(p):
    h = hashlib.md5()
    for q in sorted(glob.glob(p + "/**/*", recursive=True)):
        if os.path.isfile(q): h.update(os.path.relpath(q, p).replace("\\", "/").encode()); h.update(open(q, "rb").read())
    return h.hexdigest()
def shot(c):
    s = J(f"{R}/{c}/release.json")
    if not s: sys.exit(f"STOP: shot {c} is not released (review first, then: final.py release)")
    return s
def fresh(c, s):
    """the scene folder still holds the reviewed build"""
    b = J(s["source"] + "/built.json"); return bool(b) and b["code"] == s["code"]
def allowed(): pass
def good(p):
    """complete picture of the right size? A cut copy from the Mac is found here"""
    try: im = Image.open(p); im.load(); return im.size == tuple(RES)
    except Exception: return False
load = lambda p, r=0: np.asarray((lambda i: i.filter(ImageFilter.BoxBlur(r)) if r else i)(Image.open(p).convert("RGB")), np.float32)


class Back(Exception): pass      # low-res tests came first while the PC was still waiting for its card
TURN = [None, 0, False, time.time()]      # last job seen on the card, tests since the last batch of finals, own batch running, end of the last own batch
def watch():
    """counts the jobs of others on the card: after two tests, or 3 minutes after its last batch, one batch of 8 finals has its turn (coordinator 2026-12-22 22:22); a running job is never interrupted"""
    while True:
        try: i = os.stat(L4 + "/gpu.lock").st_ino
        except OSError: i = None
        if i and i != TURN[0]:
            if not TURN[2]: TURN[1] += 1
            TURN[0] = i
        if not TURN[2] and time.time() - TURN[3] > 180: TURN[1] = max(TURN[1], 2)
        time.sleep(.5)
def tests_wait(): return TURN[1] < 2 and tests_queue()
def tests_queue(): return any(os.path.exists(p) and time.time() - os.path.getmtime(p) < 60 for p in glob.glob(L4 + "/gpu_tests/*.wait"))
def part(who, c, s, F, out):
    """one batch on one computer -> (frames still missing, seconds per frame as the renderer measured it)"""
    d = f"{R}/{c}"
    if DRY:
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


def grader(spec):
    """grade of a look -> (function(src, dst, frame), fingerprint of its code)"""
    import importlib, inspect; m, _, lv = spec.partition(":"); m = importlib.import_module(m); a = inspect.signature(m.grade).parameters
    return (lambda src, dst, f: m.grade(src, dst, **({"level": lv} if lv else {}), **({"seed": f} if "seed" in a else {}))), hashlib.md5(open(m.__file__, "rb").read()).hexdigest()
def approved(c):
    """approved still of the shot: ../stills/CLIP.png or CLIP_*.png, None if there is none"""
    b = sorted(glob.glob(f"{os.path.dirname(H)}/stills/{c}.png") + glob.glob(f"{os.path.dirname(H)}/stills/{c}_*.png")); return b[-1] if b else None
def nearest(c, d, N):
    """frame in folder d that is closest to the approved still"""
    a = np.asarray(Image.open(approved(c)).convert("L").resize((54, 96), Image.BOX), np.float32); best = (1e9, 1)
    for f in range(1, N + 1, 4):
        p = f"{d}/{f:04d}.png"
        if os.path.exists(p): b = np.asarray(Image.open(p).convert("L").resize((54, 96), Image.BOX), np.float32); best = min(best, (float(abs((a - a.mean()) - (b - b.mean())).mean()), f))
    return best[1]


def sponge(p):
    """names of the scene's sponge parts and whether the new green side (props.py, 18:25) is in it"""
    import zstandard, re
    with open(p, "rb") as f: B = f.read() if f.read(4) != b"\x28\xb5\x2f\xfd" else (f.seek(0), zstandard.ZstdDecompressor().stream_reader(f, read_across_frames=True).read())[1]
    return sorted({x.decode() for x in re.findall(rb"OB([\w.]*sponge[\w.]*)", B)}), b"MAv3_scour" in B
def release(c, src, note):
    src = os.path.abspath(src).replace("\\", "/"); b = J(src + "/built.json"); d = f"{R}/{c}"; assert c in ORDER and b, ("no built scene", src); old = J(d + "/release.json")
    import look as LK; lk = b.get("look", "approved"); G = LK.LOOKS[lk]["grade"]; tm = CONF[c]
    if lk != LK.name(): sys.exit(f"STOP: {c} was built with the look '{lk}', look.json says '{LK.name()}': build it again")
    if not DRY and b["frames"] != tm["frames"]: sys.exit(f"STOP: {c} was built with {b['frames']} frames, studio/config/{EP}.json says {tm['frames']}: build it again")
    if old and old["code"] == b["code"]: print("already released", c, b["code"]); return
    if old and glob.glob(d + "/final_raw/*.png"): sys.exit(f"STOP: {d} holds frames of build {old['code']}. First: final.py aside {c}")
    assert os.path.isfile(f"{src}/pack/{b['code']}.blend"), "the packed scene is missing"
    sp, green = sponge(f"{src}/pack/{b['code']}.blend")
    if sp and not green and not os.environ.get("OLD_SPONGE_HIDDEN"): sys.exit(f"STOP: {c} holds the old sponge without the green side ({', '.join(sp[:4])}): build it again with the new props.py (OLD_SPONGE_HIDDEN=1 only if it is never in the picture)")
    os.makedirs(d, exist_ok=True)
    for x in ("pack", *(os.path.basename(p) for p in glob.glob(d + "/final_probe_*"))): shutil.rmtree(f"{d}/{x}", ignore_errors=True)
    for x in ("match.json", "still.json"): os.path.exists(f"{d}/{x}") and os.remove(f"{d}/{x}")
    shutil.copytree(src + "/pack", d + "/pack"); assert J(src + "/built.json")["code"] == b["code"] and md5(d + "/pack") == md5(src + "/pack"), "the scene changed while it was copied"
    save(d + "/release.json", dict(code=b["code"], frames=b["frames"], camera=b.get("camera", "moving"), look=lk, grade=G, grade_code=grader(G)[1], source=src, pack=md5(d + "/pack"), note=note, at=time.strftime("%Y-%m-%d %H:%M"))); print("RELEASED", c, b["code"], b["frames"], "frames |", note)


def probe(c, who, F):
    s = shot(c); allowed(); os.environ["GPU_TEST"] = "1"; assert who == "PC" or DRY or who in __import__("farm3").usable(), who + " is not enabled in workers.json"; F = F or [s["frames"] // 3]; left, spf = part(who, c, s, F, f"final_probe_{who}")
    if left: sys.exit(f"BAD probe {c} {who} {left}")
    cpu("probe_grade", c, who); t = J(f"{R}/speed.json", []); t.append(dict(clip=c, who=who, n=len(F), spf=spf, probe=True)); save(f"{R}/speed.json", t); print("PROBE", c, who, F, "seconds per frame", spf)


def match(c, w):
    from_ = lambda w: {os.path.basename(p) for p in glob.glob(f"{R}/{c}/final_probe_{w}/g_*.png")}; s = shot(c); X = {}; fr = sorted(from_("PC") & from_(w)); assert fr, "no common probe frame"
    for f in fr:
        a, b = (f"{R}/{c}/final_probe_{q}/{f}" for q in ("PC", w)); A, B = load(a), load(b); d = abs(A - B); X[f[2:6]] = dict(mean=round(float(d.mean()), 3), p999=round(float(np.percentile(d, 99.9)), 2), shift=round(float(abs((A - B).mean((0, 1))).max()), 3), patch=round(float(abs(load(a, 8) - load(b, 8)).max()), 2)); print("MATCH", c, f[2:6], X[f[2:6]])
    ok = all(r["mean"] < 1.0 and r["shift"] < .25 and r["patch"] < 4 for r in X.values()); save(f"{R}/{c}/match_{w}.json", dict(code=s["code"], ok=ok, frames=X)); M = J(R + "/matched.json", {}); M[s["look"] + "@" + w] = dict(ok=ok, clip=c, code=s["code"]); save(R + "/matched.json", M); print("MATCH", c, "OK" if ok else "NOT OK", "(limits of 255: mean 1.0, colour shift .25, 17-pixel patch 4)")


def still(c):
    if not approved(c): print("STILL", c, "no approved still in ../stills, nothing to compare"); return
    import finish_kit as K; s = shot(c); o = f"{R}/{c}/graded"; g = [f"{o}/{nearest(c, o, s['frames']):04d}.png"] if os.path.isdir(o) else sorted(glob.glob(f"{R}/{c}/final_probe_*/g_*.png")); assert g, "no frames yet"; q = approved(c); S0 = K.stats(q)[0]; A = load(q); out = {}
    for p in g:
        B = load(p); S1 = K.stats(p)[0]; col = [round(float(x), 2) for x in (B - A).mean((0, 1))]; T = lambda Z: Z[:1920, :1080].reshape(16, 120, 9, 120, 3).mean((1, 3)); tile = abs(T(A) - T(B)).max(-1)
        r = dict(colour=col, tone={k: [round(S0[k], 3), round(S1[k], 3)] for k in ("mean", "p50", "p90", "p99", "sat", "warm")}, noise=[round(S0["noise"], 5), round(S1["noise"], 5)], sharp=[round(S0["sharp"], 3), round(S1["sharp"], 3)], tiles=round(float(np.median(tile)), 2))
        r["ok"] = bool(max(map(abs, col)) < 5 and abs(S1["mean"] / S0["mean"] - 1) < .06 and abs(S1["sat"] - S0["sat"]) < .03 and S1["noise"] <= max(.0035, 1.3 * S0["noise"]) and r["tiles"] < 6); out[p[len(R) + 1:]] = r; print("STILL", c, os.path.relpath(p, R), r)
    ims = [Image.open(x).convert("RGB").resize((540, 960), Image.LANCZOS) for x in (q, g[0])]; C = Image.new("RGB", (1080, 960)); C.paste(ims[0], (0, 0)); C.paste(ims[1], (540, 0)); C.save(f"{R}/{c}/still.jpg", quality=92); save(f"{R}/{c}/still.json", dict(code=s["code"], look=s["look"], frames=out)); s["look"] != "approved" and print("this look is meant to differ from the still: the numbers are only for information"); print("left: approved still, right: probe ->", f"{R}/{c}/still.jpg  (the numbers cannot judge the drawing: look at it)")


def cpu(*a):
    """processor work goes through cpu.sh, never inside a card job; capped there at 7 min, so it is repeated and goes on where it stopped"""
    for _ in range(4):
        k = subprocess.run(["C:/Program Files/Git/bin/bash.exe", L4 + "/cpu.sh", sys.executable, "-X", "utf8", ME, *a]).returncode
        if k not in (75, 124): return k
    return k


def workers():
    """computers to use now, read again while it runs: a Mac can be added or taken out in workers.json"""
    if DRY: return os.environ.get("DRY_WORKERS", "PC,Mac,Mac2").split(",")
    import farm3; return farm3.usable()
def split(): return json.load(open(C3 + "/workers.json", encoding="utf-8")).get("split", [])
def ep2_open():
    """is a released Episode 2 frame still to be rendered?"""
    for p in glob.glob(E2F + "/s*/release.json"):
        d = os.path.dirname(p); s = J(p); k = J(d + "/check.json")
        if not (k and k.get("ok")) and len(glob.glob(d + "/final_raw/[0-9]*.png")) < s["frames"]: return True
    return False
def run(clips):
    """clips None = serve: also waits for shots that are released later"""
    lk = threading.RLock(); S = {}; T = {}; FT = []; ended = {}; said = set(); mt = {}; T0 = time.time(); stop = lambda: os.path.exists(H + "/STOP") or os.path.exists(R + "/STOP") or os.path.exists(f"{H}/stop_{os.getpid()}")      # stop_PID ends exactly this run after its batches
    gate = [0, False]
    say = lambda *x: print(time.strftime("%H:%M:%S"), *x, flush=True); once = lambda *x: x in said or said.add(x) or say(*x)
    def scan():
        """S: shot -> release, open frames, frames in work, side of each computer"""
        listed = clips or ORDER + ([] if DRY else J(H + "/parts.json", []))
        for c in [c for c in S if c not in listed and not S[c]["fly"]]: S.pop(c); say(c, "is no longer listed and is left out")
        for c in listed:      # parts.json: folders SHOT_CODE with frames of a further build of a shot; skip.json there = frames that are not wanted from it
            s = J(f"{R}/{c}/release.json"); d = f"{R}/{c}"
            if not s or S.get(c, {}).get("code") == s["code"]: continue
            if S.get(c) and S[c]["fly"]: continue
            why = None if os.path.exists(f"{d}/pack/{s['code']}.blend") and md5(d + "/pack") == s["pack"] else "the frozen scene was changed or is not the released one"
            if glob.glob(d + "/final_raw/*.png") and J(d + "/raw_code.json") != s["code"]: why = "final_raw holds frames of another build"
            if why: once("STOP", c, why, "- skipped"); continue
            os.makedirs(d + "/final_raw", exist_ok=True); save(d + "/raw_code.json", s["code"]); S[c] = dict(code=s["code"], s=s, open=[f for f in range(1, s["frames"] + 1) if not good(f"{d}/final_raw/{f:04d}.png")], fly=set(), side={}, by=J(d + "/by.json", {}))
    def group(w): return next((set(g) for g in split() if w in g), {w})
    def take(w):
        """next batch for computer w -> (shot, frames): first the shot it or its split partner has begun, then a new one, then one whose crew is gone"""
        with lk:
            scan(); q = R if DRY else H; ow = J(q + "/who.json", {}); o = J(q + "/order.json", []); place = {k: i for i, k in enumerate(o + [k for k in ORDER + ([] if DRY else J(H + "/parts.json", [])) if k not in o])}
            may = lambda c: (lambda v: v is None or v == w or isinstance(v, list) and w in v)(ow.get(c)); av = lambda c: (lambda k: [f for f in S[c]["open"] if f not in k])(set(J(f"{R}/{c}/skip.json", [])))      # skip.json: frames of a shot that wait for a repaired build
            free = [c for c in S if c in place and av(c) and may(c) and not os.path.exists(f"{R}/{c}/HOLD")]
            crew = lambda c: set(S[c]["side"]) or set(S[c]["by"].values()); g = group(w); mine = [c for c in free if crew(c) & g]; new = [c for c in free if not crew(c)]; rest = [c for c in free if not S[c]["side"]]
            L = mine or new or rest
            if not L: return None
            c = min(L, key=lambda c: place.get(c, 999)); x = S[c]
            if w not in x["side"]: x["side"][w] = "back" if "front" in x["side"].values() else "front"; say(w, "takes shot", c, f"from the {x['side'][w]},", len(x["open"]), "of", x["s"]["frames"], "frames open")
            n = step(w); q = av(c); B = q[:n] if x["side"][w] == "front" else q[-n:]; x["open"] = [f for f in x["open"] if f not in B]; x["fly"] |= set(B); return c, B
    def give(w, c, B, miss, note):
        with lk:
            x = S[c]; x["fly"] -= set(B); x["open"] = sorted(x["open"] + list(miss)); x["by"].update({str(f): w for f in B if f not in miss}); B and save(f"{R}/{c}/by.json", x["by"])
            if B and len(miss) == len(B): x["side"].pop(w, None)
            if note: say(c, w, f"{B[0]}-{B[-1]}", f"missing {miss}" if miss else "ok", "|", len(x["open"]) + len(x["fly"]), "to go")
            if not x["open"] and not x["fly"] and ended.get(c) != x["code"]:
                ended[c] = x["code"]; k = J(f"{R}/{c}/check.json")
                if not (k and k["code"] == x["code"] and k["ok"]): t = threading.Thread(target=one_finish, args=(c,)); t.start(); FT.append(t)
    fl = threading.Lock()
    def one_finish(c):
        """one colour job at a time, so that the processor stays free for others"""
        with fl: cpu("finish", c)
    def matched(w, c):
        """this Mac and the PC proven equal for the shot's look? Tested once, one frame on both. The first Mac's proof from Episode 2 counts (same look, grade and renderer)"""
        s = S[c]["s"]; key = s["look"] + "@" + w
        with mt.setdefault(w, threading.Lock()):      # one lock per computer: a new Mac's test must not stop the others
            m = J(R + "/matched.json", {}).get(key)
            if not m and w == "Mac" and not DRY: m = J(E2F + "/matched.json", {}).get(s["look"])
            if not m:
                say(w, "is compared with the PC for the look", s["look"]); X = [threading.Thread(target=subprocess.run, args=([sys.executable, "-X", "utf8", ME, "probe", c, q],)) for q in ("PC", w)]; [t.start() for t in X]; [t.join() for t in X]; cpu("match", c, w); m = J(R + "/matched.json", {}).get(key)
        return m
    def done(): return all(ended.get(c) for c in clips) if clips else len(ended) == len(ORDER)
    def blocked(w):
        if w == "Mac2" or DRY or os.path.exists(H + "/go_anyway"): return False
        with lk:
            if time.time() - gate[0] > 10: gate[:] = [time.time(), ep2_open()]
        gate[1] and once(w, "waits: Episode 2 still has open frames"); return gate[1]
    def loop(w):
        bad = 0
        while not stop() and not done() and w in workers():
            if blocked(w) or w == "PC" and not DRY and tests_wait(): time.sleep(4); continue
            try: j = take(w)
            except Exception as e: say(w, "ERROR while choosing the next batch:", repr(e), "- next try in 20 s"); time.sleep(20); continue      # one bad entry must not stop a computer for good
            if not j: time.sleep(.3 if DRY else 4); continue
            c, B = j
            if w != "PC":
                m = matched(w, c)
                if not (m and m["ok"]):
                    give(w, c, B, B, False)
                    if m: say("STOP:", w, "does not match the PC for this look and does not render"); return
                    bad += 1; say(w, "comparison with the PC did not finish; next try in", 120 * min(bad, 5), "s"); time.sleep(1 if DRY else 120 * min(bad, 5)); continue
            t = time.time(); back = False
            try: miss, spf = part(w, c, S[c]["s"], B, "final_raw")
            except Back: miss, spf, back = B, None, True
            except Exception as e: miss, spf = [f for f in B if not good(f"{R}/{c}/final_raw/{f:04d}.png")], None; say(w, "ERROR", repr(e))
            give(w, c, B, miss, not back)
            if len(miss) < len(B):
                with lk: v = J(f"{R}/speed.json", []); v.append(dict(clip=c, who=w, n=len(B) - len(miss), spf=spf, wall=round(time.time() - t, 1))); save(f"{R}/speed.json", v)
            bad = 0 if back or not miss else bad + 1
            if bad >= 2: say(w, "failed twice (asleep or not reachable?); its frames go to the others, next try in", 120 * min(bad - 1, 5), "s"); time.sleep(1 if DRY else 120 * min(bad - 1, 5))
            elif w != "PC" and not DRY: time.sleep(6)      # low-res tests waiting for the Mac get their turn between two batches
    DRY or threading.Thread(target=watch, daemon=True).start()
    while not stop() and not done():
        W = workers()
        for w in W:
            if w not in T: T[w] = threading.Thread(target=loop, args=(w,), daemon=True); T[w].start(); say(w, "joins")
        for w in [w for w in T if w not in W and not T[w].is_alive()]: T.pop(w); say(w, "was taken out")
        with lk:
            scan()
            for c in S:
                if not S[c]["open"] and not S[c]["fly"] and ended.get(c) != S[c]["code"]: give("", c, [], [], False)
        time.sleep(.3 if DRY else 3)
    [t.join() for t in T.values()]; [t.join() for t in FT]; left = [c for c in clips or ORDER if not (J(f"{R}/{c}/check.json") or {}).get("ok")]; say("ENDED" + (" (STOP file)" if stop() else ""), f"{time.time() - T0:.0f}s | not finished or to be looked at:", *(left or ["none"]))


def aside(c):
    s = shot(c); os.makedirs(R + "/old", exist_ok=True); n = f"{R}/old/{c}_{s['code']}"; k = J(f"{R}/{c}/check.json")
    if busy_run() and not k: sys.exit("STOP: a run is active and this shot is not finished. Make finals/STOP, wait for its end, then again")
    os.rename(f"{R}/{c}", n); print("moved to", n)
def busy_run():
    import msvcrt; k = open(R + "/run.lock", "w")
    try: msvcrt.locking(k.fileno(), msvcrt.LK_NBLCK, 1); msvcrt.locking(k.fileno(), msvcrt.LK_UNLCK, 1); return False
    except OSError: return True


def _grade(j): t = j[1] + ".part.png"; grader(j[3])[0](j[0], t, j[2]); os.replace(t, j[1])
def _small(p): im = Image.open(p); im.load(); g = np.asarray(im.convert("RGB"), np.float32); return im.size, float(g.mean()), float(g.std()), g[:1920 // 120 * 120, :1080].reshape(16, 120, 9, 120, 3).mean((1, 3)) if im.size == tuple(RES) else None, float(((g[..., 0] > 200) & (g[..., 2] > 200) & (g[..., 1] < 60)).mean())
def finish(c):
    from concurrent.futures import ProcessPoolExecutor
    s = shot(c); d = f"{R}/{c}"; N = s["frames"]; F = range(1, N + 1); o = d + "/graded"; assert J(d + "/raw_code.json") == s["code"], "raw frames of another build"; assert grader(s["grade"])[1] == s["grade_code"], "the grade was changed after the release (aside + release, or restore it)"
    if J(d + "/graded_code.json") != s["code"]: shutil.rmtree(o, ignore_errors=True)
    os.makedirs(o, exist_ok=True); save(d + "/graded_code.json", s["code"]); miss = [f for f in F if not good(f"{d}/final_raw/{f:04d}.png")]
    if miss: sys.exit(f"NOT FINISHED {c}: missing or damaged {miss}")
    r_ = lambda f: f"{d}/final_raw/{f:04d}.png"; g_ = lambda f: f"{o}/{f:04d}.png"; J_ = [(r_(f), g_(f), f, s["grade"]) for f in F if not os.path.exists(g_(f)) or os.path.getmtime(g_(f)) < os.path.getmtime(r_(f))]
    with ProcessPoolExecutor(3) as ex: list(ex.map(_grade, J_)); st = list(ex.map(_small, [g_(f) for f in F], chunksize=8))
    v = f"{d}/{c}.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", o + "/%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "3", "-preset", "medium", "-crf", "14", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", v + ".part.mp4"], check=True); os.replace(v + ".part.mp4", v)
    P = lambda *a: subprocess.run(a, capture_output=True, text=True); pr = P("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "csv=p=0", v).stdout.strip(); er = P("ffmpeg", "-v", "error", "-i", v, "-f", "null", "-").stderr.strip()
    broken = [f for f, x in zip(F, st) if x[0] != tuple(RES) or x[1] < 15 or x[2] < 8 or x[4] > .0015]; by = J(d + "/by.json", {}); rep = dict(code=s["code"], frames=N, video=pr, decode=er or "none", black_empty_magenta_or_size=broken)
    if not broken:
        T = np.stack([x[3] for x in st]); mv = lambda a, b: float(np.median(abs(T[a] - T[b]).max(-1))); D = [0.] + [mv(i, i - 1) for i in range(1, N)]      # typical change of the picture's 144 fields from frame to frame
        cut = [i + 1 for i in range(1, N) if D[i] > 6 and D[i] > 5 * np.median(D[max(1, i - 6):i + 7])]
        rep["frames unlike both neighbours"] = [i + 1 for i in range(1, N - 1) if min(D[i], D[i + 1]) > 2 + 3 * mv(i - 1, i + 1)]      # a damaged or foreign frame
        rep["cuts or hard moves"] = cut; bord = [f for f in range(2, N + 1) if by.get(str(f)) != by.get(str(f - 1))]; B = {}
        for f in bord:      # signed step of the whole picture at a border, compared with the steps just before and after
            i = f - 1; near = [T[k] - T[k - 1] for k in (i - 2, i - 1, i + 1, i + 2) if 1 <= k < N and k + 1 not in cut]; step = T[i] - T[i - 1] - (np.mean(near, 0) if near else 0); B[f] = "cut, look at it" if f in cut else round(float(abs(np.median(step.reshape(-1, 3), 0)).max()), 2)
        rep["step at computer changes (of 255)"] = B; rep["steps above 1"] = [f for f, x in B.items() if isinstance(x, str) or x > 1]; rep["range"] = [round(min(x[1] for x in st)), round(max(x[1] for x in st))]
    rep["ok"] = not (broken or er or rep.get("frames unlike both neighbours") or rep.get("steps above 1") or pr != f"1080,1920,24/1,{N}"); save(d + "/check.json", rep); print("FINAL", c, "OK" if rep["ok"] else "CHECK", json.dumps(rep), flush=True); still(c)


def status():
    v = J(R + "/speed.json", []); sp = {w: (lambda q: sum(x["spf"] * x["n"] for x in q) / sum(x["n"] for x in q) if q else None)([x for x in v if x["who"] == w and x.get("spf") and x["n"]]) for w in sorted({x["who"] for x in v})}; print("measured seconds per frame:", {k: x and round(x, 1) for k, x in sp.items()})
    for c in ORDER:
        s = J(f"{R}/{c}/release.json"); k = J(f"{R}/{c}/check.json"); n = len(glob.glob(f"{R}/{c}/final_raw/*.png")); print(f"{c:3}", "not released" if not s else f"{s['code']} {n}/{s['frames']} frames | " + ("scene folder unchanged" if fresh(c, s) else "SCENE WAS BUILT AGAIN") + " | match " + str({os.path.basename(p)[6:-5]: J(p)["ok"] for p in glob.glob(f"{R}/{c}/match_*.json")} or "-") + " | check " + ("OK" if k and k["ok"] and k["code"] == s["code"] else "CHECK" if k else "-"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "release": release(a[1], a[2] if len(a) > 3 else sys.exit("give the scene folder"), a[-1])
    elif a[0] == "probe": probe(a[1], a[2], [int(x) for x in a[3].split(",")] if len(a) > 3 else None)
    elif a[0] == "probe_grade": [_grade((p, os.path.dirname(p) + "/g_" + os.path.basename(p), int(os.path.basename(p)[:4]), shot(a[1])["grade"])) for p in glob.glob(f"{R}/{a[1]}/final_probe_{a[2]}/[0-9]*.png")]
    elif a[0] == "match": match(a[1], a[2])
    elif a[0] == "link": sys.exit(0 if __import__("farm3").link(a[1]) else 1)
    elif a[0] == "still": still(a[1])
    elif a[0] == "finish": finish(a[1])
    elif a[0] == "aside": aside(a[1])
    elif a[0] == "status": status()
    elif a[0] in ("run", "serve"):
        if a[-1] != "go": sys.exit("only after the reviewer's pass; the last word must be: go")
        import msvcrt; K_ = open(R + "/run.lock", "w")
        try: msvcrt.locking(K_.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError: sys.exit("another run of this tool is active")
        run(a[1].split(",") if a[0] == "run" else None)
