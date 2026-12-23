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
