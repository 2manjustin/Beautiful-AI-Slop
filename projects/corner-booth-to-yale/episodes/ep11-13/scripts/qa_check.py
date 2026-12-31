"""qa_check.py EP [--preview] [--file VIDEO]    checks an episode against the user's guide (numbers in lib/rules.py). FAIL blocks the final, WARN does not. Result in build/EP/qa.json
Also makes, for the eye:  build/EP/continuity.jpg     last picture of every shot beside the first picture of the next
                          build/EP/opening_muted.mp4  seconds 0 to 3 without sound (does it work on mute?)
qa_check.py EP --approve "his words"           notes the user's yes to both. The final stays blocked until then, and again when pictures, cuts or texts change.
It measures; it cannot judge whether a joke is funny or a voice sounds natural."""
import os, re, subprocess, sys, time
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import manifest as M, rules as R, text_layers as T; from manifest import ROOT, J, dump, plain, sha
run = lambda *a: subprocess.run(list(map(str, a)), capture_output=True, text=True)
inside = lambda b, z: b[0] >= z[0] and b[1] >= z[1] and b[2] <= z[2] and b[3] <= z[3]
hit = lambda a, b: min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])
def look(E):
    """fingerprint of everything the user looks at when he says yes: pictures, cuts, moves, texts"""
    from render_episode import pictures; P = [pictures(c, True)[0] for c in E.shots]
    return sha([(c["id"], c["frames"], P[i] and [round(os.path.getmtime(p), 1) for p in (P[i][0], P[i][-1])]) for i, c in enumerate(E.shots)], [(q["text"], round(q["t0"], 2)) for q in E.captions()], [(p["title"], round(p["t0"], 2)) for p in E.hud()], E.d.get("headline"))
def texts(E, add):
    """no tags, no end cards, no calls to follow; the opening has no rewind"""
    spoken = {l["id"]: l["text"] for l in E.d["vo_lines"]}; end = max((l["end"] for l in E.d["vo_lines"] if l["words"]), default=E.length)
    S = [(q["text"], q["t0"], "caption", spoken[q["line"]]) for q in E.captions()] + [(R.clean(p["title"]), p["t0"], "counter", "") for p in E.hud()] + [(R.clean(E.d.get("headline", "")), 0, "headline", "")]
    bad = [t for t, *_ in S if re.search(r"[\[\]<>{}]|BLEEP", t)]; add(not bad, "no tags such as [BLEEP] on screen", "; ".join(bad))
    bad = [f"{k} '{t}'" for t, a, k, says in S if (m := R.CTA.search(t)) and ("SUBSCRIBE" in m[0].upper() or m[0].lower() not in says.lower())]; add(not bad, "no Follow, Like or Subscribe", "; ".join(bad))
    bad = [f"'{t}' at {a:.2f} s" for t, a, *_ in S if a >= end - .05] + [f"picture {os.path.basename(g['file'])}" for g in E.graphics() if g["t1"] > end + .1 and g["t0"] >= end - .5]; add(not bad, "no end card after the last word", "; ".join(bad))
    bad = [l["id"] for l in E.d["vo_lines"] if R.REWIND.search(l["text"])] + [t for t, *_ in S if R.REWIND.search(t)]; add(not bad, "no 'seconds earlier' rewind", " ".join(bad))
    long = [t for t, _, k, _ in S if k == "caption" and R.nwords(t) > R.WORDS_MAX]; add(not long, f"captions of at most {R.WORDS_MAX} words", "; ".join(long))
    h = R.nwords(S[-1][0]); add(R.HEADLINE_WORDS[0] <= h <= R.HEADLINE_WORDS[1], "headline of 3 to 7 words", f"{h}: {S[-1][0]}", h > 0)
def zones(E, add):
    """real drawn pixels, not planned ones"""
    B = []; head = R.clean(E.d.get("headline", "")); bad = []
    if head: L, x, y = T.headline(head); b = T.box(L, x, y); B.append((0, R.HEADLINE_TO, b, "headline")); inside(b, R.HEADLINE) or bad.append(f"headline {b}")
    for q in E.captions(): b = T.box(*T.caption(q)); B.append((q["t0"], q["t1"], b, q["text"])); o = q.get("box"); inside(b, o if o and inside(o, (80, R.HUD_Y[0] - 10, 1000, R.CAPTION[3])) else R.CAPTION) or bad.append(f"caption '{q['text']}' {b}")
    H_ = E.hud(); ts = sorted({t for p in H_ for t in (p["t0"], p["t1"] - 1e-3)} | {R.HEADLINE_TO - 1e-3, R.HEADLINE_TO}); two = 0
    for a, z in zip(ts, ts[1:] + [E.length]):
        on = T.huds(H_, a, head)
        if sum(p["t0"] <= a < p["t1"] for p in H_) > 2: bad.append(f"3 counters at {a:.2f} s")
        two = max(two, len(on))
        for L, x, y, p in on: b = T.box(L, x, y); r = R.HUD_Y_HEADLINE if head and a < R.HEADLINE_TO else R.HUD_Y; B.append((a, min(z, p["t1"]), b, p["title"])); (b[0] >= R.HUD_X[0] and b[2] <= R.HUD_X[1] and b[1] >= r[0] and b[3] <= r[1] + (r[1] - r[0] + 10 if len(on) > 1 else 0)) or bad.append(f"counter '{p['title']}' {b}")
    add(not bad, "captions, counters and headline inside their zones", "; ".join(bad[:6]) or f"{len(B)} boxes measured"); bad = [f"{m} / {n}" for i, (a0, a1, b, m) in enumerate(B) for c0, c1, d, n in B[i + 1:] if min(a1, c1) - max(a0, c0) > .02 and hit(b, d)]; add(not bad, "nothing covers another text", "; ".join(bad[:6]))
    short = [f"{q['text']} {q['t1'] - q['t0']:.2f} s" for q in E.captions() if q["t1"] - q["t0"] < .3]; add(not short, "captions long enough to read", "; ".join(short), False)
def story(E, add):
    D = E.d; W = [l for l in D["vo_lines"] if l["words"]]; n = sum(R.nwords(l["text"]) for l in D["vo_lines"]); talk = sum(l["end"] - l["start"] for l in W); tw = E.twist()
    add(E.length <= D["max_seconds"] + 1e-6, "length", f"{E.length:.2f} s of at most {D['max_seconds']:.0f}"); add(R.SECONDS[0] <= E.length <= R.SECONDS[1], "38 to 44 s", f"{E.length:.1f} s", False); add(R.WORDS[0] <= n <= R.WORDS[1], "95 to 125 words", str(n), False); talk and add(n / talk <= R.WPS + .005, "at most 3.00 words a second while talking", f"{n / talk:.2f}; fastest: " + ", ".join(f"{i} {v:.2f}" for v, i in sorted(((R.nwords(l["text"]) / (l["end"] - l["start"]), l["id"]) for l in W), reverse=True)[:3]), False)
    long = [f"{c['id']} {c['length']:.1f} s" for c in E.shots if c["length"] > R.RESET + .02 and not c.get("cuts_inside")]; add(not long, "new picture at least every 2.5 s", ", ".join(long), False)
    o = D.get("open_loop") or {}
    if o: a, m, z = E.t(o["opens"]), E.t(o["second_loop"]), E.t(o["answered"]); add(z >= E.length * .4, "answer not too early", f"answered at {z:.1f} s = {z / E.length:.0%}"); add(15 <= m <= 26, "second question at 15 to 26 s", f"{m:.1f} s", False)
    for p in D.get("props", []): a, z = E.t(p["planted"]), E.t(p["returns"]); add(a <= 3 and z >= E.length * .66, f"first prop comes back: {p['name']}", f"{a:.1f} s -> {z:.1f} s", False)
    e = D.get("easter_egg"); add(bool(e) and R.EGG[0] - .01 <= e.get("seconds", 0) <= R.EGG[1] + .01, "one hidden joke, seen 0.8 to 1.2 s", f"{e['what']}: {e.get('seconds')} s" if e else "not named in the table (EGG)", False)
    # who talks is seen, or somebody who listens
    bad, open_ = [], []
    for l in W:
        if re.search(r"voice.?over|phone audio|off screen|off-screen", l.get("delivery", ""), re.I): continue
        for c in E.shots:
            t = min(l["end"], c["start"] + c["length"]) - max(l["start"], c["start"])
            if t < .4: continue
            if "who" not in c: open_.append(c["id"])
            elif l["character"] not in c["who"] and "listener" not in c["who"]: bad.append(f"{c['id']} shows {' '.join(c['who'])}, {l['character']} speaks")
    add(not bad, "the one who speaks is in the picture (or a listener is)", "; ".join(bad)); open_ and add(False, "who is seen is written down", "WHO is missing in the table for " + " ".join(dict.fromkeys(open_)), False)
    if tw is None: add(False, "last twist named", "TWIST is missing in the table"); return
    r = [min(k, key=lambda l: l["start"]) for c in E.shots if c["id"] in D.get("relief", []) if (k := [l for l in W if l["start"] >= c["start"] - .5])]      # the line that belongs to each relief shot
    if r: l = r[-1]; add(tw >= l["words"][-1][1], "the last disaster is not seen before the relief is cut off", f"picture at {tw:.2f} s, relief until {l['end']:.2f} s"); add(l["end"] - l["start"] <= R.RELIEF + .05, "relief of at most 1.5 s", f"{l['end'] - l['start']:.2f} s", False)
    lead = [round(tw - t, 2) for t in [E.t(s["at"]) - (R.JCUT if s["sound"] in R.LEADS and abs(E.t(s["at"]) - tw) < 2e-3 and not s.get("sync") else 0) for s in D["sfx"]] + [l["start"] for l in W] if .15 <= tw - t <= .30]; add(bool(lead), "the last twist is heard 0.20 to 0.25 s before it is seen", f"{lead[0]:.2f} s" if lead else "nothing starts before the cut", False)
def gaps(E):
    """stretches without a voice, from the finished voice track: (from, to, sound there: silent / effects / music, all marked as wanted)"""
    import numpy as np, sound_kit as S; O = E.build + "/audio/"; v, m, a = (S.load(O + f).mean(1) for f in ("voices.wav", "music.wav", "mix.wav")); h = S.SR // 100; n = min(map(len, (v, m, a))) // h; env = lambda x: np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, 1)) + 1e-9; ev, em, ea = env(v), env(m), env(a); on = ev > .02 * np.percentile(ev, 97); out = []; i = 0
    while i < n:
        if on[i]: i += 1; continue
        j = i
        while j < n and not on[j]: j += 1
        if (j - i) / 100 > R.GAP_WARN: kind = "music" if (em[i:j] > 1e-3).mean() > .5 else "effects" if (ea[i:j] > 10 ** (-32 / 20)).mean() > .3 else "silent"; C = [c for c in E.shots if c["start"] < j / 100 - .05 and c["start"] + c["length"] > i / 100 + .05]; out.append((i / 100, j / 100, kind, any(c.get("intentional_silence") for c in C)))
        i = j
    return out
def sound(E, add):
    reg = J(ROOT + "/templates/sfx.json"); import foley; miss = sorted({s["sound"] for s in E.d["sfx"]} - set(reg) - set(foley.FX) - set(R.BANNED) - {f[:-4] for f in os.listdir(ROOT + "/assets/sfx_own")}); add(not miss, "all sounds exist", " ".join(miss)); add(not E.missing, "all voices exist", " ".join(E.missing)); O = E.build + "/audio/"
    toon = sorted({s["sound"] for s in E.d["sfx"]} & set(R.BANNED)); add(not toon, "no cartoon sounds asked for", "replaced: " + ", ".join(f"{k} -> {R.BANNED[k]}" for k in toon) if toon else "", False)
    if not all(os.path.exists(O + f) for f in ("mix.wav", "voices.wav", "music.wav", "report.json")): add(False, "sound made", "run build_audio.py first"); return
    import numpy as np, sound_kit as S; r = J(O + "report.json"); I, P = S.measure(O + "mix.wav"); add(abs(I - R.LUFS) <= 1, "loudness -14 LUFS, 1 more or less", f"{I:.1f}"); add(P <= -1. + 1e-6, "no clipping", f"true peak {P:.1f} dBTP"); add(abs(r["samples"] / S.SR - E.length) < .03, "sound as long as the picture", f"{r['samples'] / S.SR:.2f} / {E.length:.2f} s")
    bad = [f"{w['why']} at {w['t']:.2f} s" for w in r["mute_windows"] if w["music_peak"] > 1e-4]; add(not bad, "music at zero in the first 2 s and from the last twist", "; ".join(bad)); add(not r["clicks"], "no clicks in the voices", str(r["clicks"]), False)
    G = gaps(E); f = [f"{a:.2f}-{b:.2f} s {k}" for a, b, k, ok in G if b - a > R.GAP_FAIL and k != "music" and not ok]; add(not f, "no dead air over 0.8 s", "; ".join(f)); w = [f"{a:.2f}-{b:.2f} s {k}" for a, b, k, ok in G if not ok and (b - a > R.GAP_FAIL if k == "music" else R.GAP_WARN < b - a <= R.GAP_FAIL)]; add(not w, "no pauses over 0.4 s without music, over 0.8 s with", "; ".join(w), False)
    e, o = empty(E); add(not e, "background under every line", "; ".join(e)); add(not o, f"voices at least {R.OVER:.0f} dB above the background", "; ".join(o), False)
    v = np.abs(S.load(O + "voices.wav")).max(1); k = np.flatnonzero(v > .02 * v.max()); tail = E.length - k[-1] / S.SR; add(tail <= R.TAIL_FAIL, "film ends on the last word", f"{tail:.2f} s after it")
def empty(E):
    """half seconds in which a voice stands in an empty room: room, music and effects together, above 300 Hz because a phone plays nothing below, against the voice of that line"""
    import numpy as np, sound_kit as S; O = E.build + "/audio/"; hp = lambda x: S.filt(x.mean(1), ("hp", 300)); rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); g = 10 ** (J(O + "report.json").get("lift", 0) / 20); v = hp(S.load(O + "voices.wav")) * g; b = hp(S.load(O + "room.wav") + S.load(O + "music_sfx.wav")); bad, loud = [], []; h = S.SR // 2
    for l in E.d["vo_lines"]:
        a, z = S._n(l["start"]), S._n(l["end"]); u = rms(v[a:z]); at = [i / S.SR for i in range(a, max(a + 1, z - h), h) if (E.d.get("room_sound") or not any(p - .5 < i / S.SR < q for p, q, _ in E.windows())) and rms(b[i:i + h]) - u < R.UNDER and not any(c.get("intentional_silence") and c["start"] - .5 < i / S.SR < c["start"] + c["length"] for c in E.shots)]
        if u - rms(b[a:z]) < R.OVER: loud.append(f"{l['id']} {u - rms(b[a:z]):.1f} dB")
        if at: bad.append(f"{l['id']} at {at[0]:.1f} s" + (f" and {len(at) - 1} more" if len(at) > 1 else ""))
    return bad, loud
def sheets(E, video):
    """for the eye: pairs around every cut and the muted opening, both out of the rendered file"""
    from PIL import Image, ImageDraw; import tempfile; w, h = 216, 384; cuts = [c["first"] for c in E.shots[1:]]; F = sorted({f for c in cuts for f in (c - 1, c)}); P = {}
    with tempfile.TemporaryDirectory() as t:
        run("ffmpeg", "-v", "error", "-nostdin", "-y", "-i", video, "-vf", "select='" + "+".join(f"eq(n,{f})" for f in F) + f"',scale={w}:{h}", "-vsync", "0", t + "/%04d.png")
        for i, f in enumerate(F, 1):
            if os.path.exists(f"{t}/{i:04d}.png"): P[f] = Image.open(f"{t}/{i:04d}.png").convert("RGB")
    cols = 5; row = h + 34; S = Image.new("RGB", (cols * (2 * w + 24) + 24, -(-len(cuts) // cols) * row + 10), (24, 24, 28)); d = ImageDraw.Draw(S)
    for i, (c, a, b) in enumerate(zip(cuts, E.shots, E.shots[1:])): x, y = 24 + i % cols * (2 * w + 24), 28 + i // cols * row; [S.paste(P[f], (x + k * (w + 2), y)) for k, f in enumerate((c - 1, c)) if f in P]; d.text((x, y - 18), f"{a['id']} | {b['id']}   {c / E.fps:.2f} s", font=T.font(14), fill=(255, 255, 255))
    S.save(E.build + "/continuity.jpg", quality=88); run("ffmpeg", "-v", "error", "-nostdin", "-y", "-i", video, "-t", "3", "-an", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", E.build + "/opening_muted.mp4")
def main(ep, before, video, preview):
    from render_episode import pictures; E = M.Episode(ep); L = []; add = lambda ok, what, info="", hard=True: L.append(("OK" if ok else "FAIL" if hard else "WARN", what, info)); final = before or bool(video and not preview)
    if E.missing: add(False, "all voices exist", " ".join(E.missing))
    else: texts(E, add); zones(E, add); story(E, add); sound(E, add)
    kinds = {c["id"]: pictures(c)[1] for c in E.shots}; open_ = [k for k, v in kinds.items() if v != "final"]; add(not open_, "all pictures finished", f"{len(kinds) - len(open_)} of {len(kinds)}" + (f"; open: {' '.join(open_)}" if open_ else ""), final)
    a = E.build + "/approval.json"; a = J(a) if os.path.exists(a) else {}; ok = not E.missing and a.get("look") == look(E); add(ok, "the user said yes to the opening and the cuts", f"'{a['words']}', {a['date']}" if ok else ("something changed since his yes; " if a else "") + 'show continuity.jpg and opening_muted.mp4, then: qa_check.py ' + ep + ' --approve "his words"', final)
    if video:
        s = run("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_frames,r_frame_rate", "-of", "csv=p=0", video).stdout.strip(); add(s.endswith(f",{E.frames}") and f",{R.FPS}/1," in s and (preview or s.startswith(f"{R.W},{R.H},")), "size, 30 pictures a second, every picture in the file", s)
        e = run("ffmpeg", "-v", "info", "-nostdin", "-i", video, "-vf", "blackdetect=d=0.03:pix_th=0.05", "-af", "ebur128=peak=true", "-f", "null", "-").stderr; add("black_start" not in e, "no black pictures", " ".join(re.findall(r"black_start:[\d.]+", e))); P = re.findall(r"Peak:\s+(-?[\d.]+)", e); P and add(float(P[-1]) <= -.5, "finished file does not clip", f"true peak {P[-1]} dBTP"); sheets(E, video)
    for s, w, i in L: print(f"  {s:4}  {w}" + (f": {i}" if i else ""))
    n = lambda k: sum(q[0] == k for q in L); dump(E.build + "/qa.json", [dict(result=a, check=b, info=c) for a, b, c in L]); print(f"CHECK {ep}: {'FAIL' if n('FAIL') else 'OK'}, {n('FAIL')} faults, {n('WARN')} warnings"); return 1 if n("FAIL") else 0
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    if "--approve" in a:
        E = M.Episode(a[0]); w = a[a.index("--approve") + 1].strip() if len(a) > a.index("--approve") + 1 else ""
        if not w: sys.exit("STOP: the user's own words are missing")
        dump(E.build + "/approval.json", dict(words=w, date=time.strftime("%Y-%m-%d"), look=look(E))); print("noted"); sys.exit()
    sys.exit(main(a[0], "--before-final" in a, a[a.index("--file") + 1] if "--file" in a else None, "--preview" in a))
