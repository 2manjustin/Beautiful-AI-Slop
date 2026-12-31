"""mk_ep54.py -> config/ep54.json : "No." (SP-04), the New Year's Day film Justin asked for on 2026-12-31 ("make another video specifically for just New Year's"). Story and words by Claude, after Episode 6. The cuts follow the words."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H).replace("\\", "/"); sys.path.insert(0, H + "/lib"); import manifest as M
PIC = "/tmp/e54/film"; FPS = 30
LINES = [("01_leo", "New Year's resolution: finally say no to Mom.", "voice over, dry, punchy"), ("02_leo", "Your friends are sleeping in. Your family's restaurant never closes.", "voice over, deadpan"),
         ("03_mom", "Leo! Table Six needs tea!", "loud"), ("04_leo", "No.", "calm, smug"), ("05_mom", "Okay.", "quiet, cold"), ("06_leo", "Okay? Mom has never said okay.", "voice over, nervous"),
         ("07_mom", "Rest. I'll carry everything. With my bad back.", "martyr"), ("08_leo", "Stay strong. Four minutes. New family record.", "voice over, tense"),
         ("09_mom", "Two hundred people? Don't worry about me.", "sighing"), ("10_leo", "GIVE ME THE TRAY!", "screaming"), ("11_leo", "Your resolution lasted six minutes.", "voice over, defeated"),
         ("12_leo", "Midnight. She won't say thank you. She just cuts you fruit.", "voice over, soft"), ("13_leo", "So… can I get Friday off?", "hopeful"), ("14_mom", "I made a resolution too. No.", "sweet, then flat")]
#        name, line, first word after .. s, room after the last word, [(shot, cut in at this word, + s)]
BEATS = [("01 Hook", "01_leo", .05, .08, [("a1", None, 0), ("a2", "say", -.05)]), ("02 Stakes", "02_leo", .05, .12, [("b1", None, 0), ("b2", "Your#2", -.06)]), ("03 Order", "03_mom", .10, .10, [("c1", None, 0)]),
         ("04 No", "04_leo", .32, .42, [("d1", None, 0)]), ("04 Silence", None, 0, .85, [("d2", None, 0)]), ("05 Okay", "05_mom", .62, .42, [("e1", None, 0)]), ("06 Panic", "06_leo", .10, .16, [("f1", None, 0)]),
         ("07 Guilt", "07_mom", .15, .20, [("g1", None, 0), ("g2", "With", -.06)]), ("08 Record", "08_leo", .10, .15, [("h1", None, 0), ("h2", "New", -.06)]), ("09 Crowd", "09_mom", .38, .20, [("i1", None, 0), ("i2", "Don't", -.06)]),
         ("10 Breaks", "10_leo", .12, .15, [("j1", None, 0), ("j2", "TRAY", -.04)]), ("11 Six minutes", "11_leo", .22, .62, [("k1", None, 0)]), ("12 Fruit", "12_leo", .20, .40, [("l1", None, 0), ("l2", "She", -.06), ("l3", "She#2", -.06)]),
         ("13 Friday", "13_leo", .06, .10, [("m1", None, 0)]), ("14 Her resolution", "14_mom", .12, .0, [("m2", None, 0), ("m3", "No", -.80)])]
VIS = dict(a1="Leo proudly holds up his sheet: 2027 RESOLUTION, SAY NO TO MOM. Mom stands right behind him and reads it.", a2="Closer: he feels her eyes in his neck.", b1="Phone: Devon asleep.", b2="The sign OPEN NEW YEAR'S DAY, Leo dead-eyed behind it in his apron.", c1="Mom at the counter points with the teapot.", d1="Leo in Booth Four, arms crossed, smug: No.", d2="Grandpa's cup stops in mid air.", e1="Mom close, blank: Okay.", f1="Leo's smile dies.",
    g1="Mom carries a tower of plates past, slowly.", g2="Close: hand on her back, one eye on him.", h1="Leo sweats and trembles with crossed arms, Grandpa shakes his head.", h2="Close: sweat, one eye on Mom.", i1="200 guests, Mom alone in the middle.", i2="Close: she smiles bravely behind the tower.", j1="Leo screams.", j2="He tears the tray out of her hands.", k1="Leo runs with the duck through the full room.", l1="Midnight, face down on the table.", l2="Mom sets a plate down next to him.", l3="Cut fruit. He smiles.", m1="Leo asks, hopeful.", m2="Mom holds up her own sheet.", m3="SAY NO TO LEO.")
WHO = dict(a="leo mom", b1="listener", b2="leo", c="mom", d1="leo", d2="grandpa", e="mom", f="leo", g="mom", h1="leo grandpa", h2="leo", i="mom", j1="leo", j2="leo mom", k="leo", l="leo mom", m="leo mom")
pl = lambda x: "".join(c for c in x.lower() if c.isalnum())
def build():
    Q = {l[0]: dict(id=l[0], character=l[0][3:], text=l[1], delivery=l[2], voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + l[0][3:], language="English", speed="natural")) for l in LINES}; W = {}
    for i, l in Q.items(): v = M.J(f"{R}/assets/voice_cache/{M.voice_key(l)}.json"); W[i] = [(w, a - v["lead"], b - v["lead"]) for w, a, b in v["words"]], v["end"] - v["lead"]
    def ix(i, k): k, n = (k.split("#") + ["1"])[:2]; return [j for j, w in enumerate(W[i][0]) if pl(w[0]) == pl(k)][int(n) - 1]
    w = lambda i, k, e=1: W[i][0][ix(i, k)][e]; shots, at, bt, st = [], {}, {}, {}
    for name, i, lead, tail, S in BEATS:
        n = int((lead + W[i][1] + tail) * FPS + .72) if i else round(tail * FPS); c = [0] + [round((lead + w(i, k) + d) * FPS) for _, k, d in S[1:]] + [n]
        if i: at[i] = f"{S[0][0]}+{lead}"
        for (s, _, _), a, b in zip(S, c, c[1:]): shots.append(dict(id=s, beat=name, frames=b - a, visual=VIS[s])); bt[s] = {}; st[s] = (i, a / FPS - lead if i else 0)
    T = lambda s, k, d=0, e=1: round(w(st[s][0], k, e) - st[s][1] + d, 3)
    bt["d1"] = dict(no=T("d1", "No")); bt["j2"] = dict(grab=.10); bt["l2"] = dict(plate=T("l2", "thank", .10)); bt["m3"] = dict(no=T("m3", "No"))
    g = lambda D, q, z=None: D.get(q, D.get(q[0], z))
    for s in shots:
        q = s["id"]; s["room"] = "booth4"; s["who"] = g(WHO, q, "").split(); s["camera"] = False
        if not s["who"]: s.pop("who")
        s.update(prompt=s["visual"], beats=bt[q], pictures=dict(final=f"{PIC}/{q}/graded", tests=[f"{PIC}/{q}"]))
    sx = lambda s, a, g, b="sfx", **k: dict(sound=s, at=a, gain=g, bus=b, **k); hud = lambda t, c, a, b: {"title": t, "color": c, "from": a, "to": b, "xy": [.5, .16]}
    ids = [x["id"] for x in shots]
    next(x for x in shots if x["id"] == "m3")["intentional_silence"] = True; shots[0]["snap"] = ["a1+0.15"]      # only the clock ticks while everyone reads her sheet
    def tick(t0, col, a, z, shot):      # the clock runs: one more every second
        n = z - a; K = list(range(0, n, FPS)); K = K[:-1] if len(K) > 1 and n - K[-1] < 9 else K
        return [hud(f"SAID NO FOR: {(t0 + k // FPS) // 60}:{(t0 + k // FPS) % 60:02d}", col, f"{shot}+{k / FPS:.3f}", f"{shot}+{((K[i + 1] if i + 1 < len(K) else n) - .5) / FPS:.3f}") for i, k in enumerate(K)]
    d = dict(episode=54, id="ep54", title="No.", fps=FPS, size=[1080, 1920], target_seconds=41.5, max_seconds=47.0, loudness=dict(lufs=-14.0, true_peak=-1.5),
        open_loop=dict(question="How long can Leo say no to Mom?", opens="a1", second_loop="e1", answered="k1"), props=[dict(name="resolution", planted="a1", returns="m2")], shots=shots, vo_lines=[dict(Q[l[0]], at=at[l[0]]) for l in LINES],
        sfx=[sx("envelope_rustle", "a1+0.0", -6, "front"), sx("vine_boom", "a2+0.02", -4, "front"), sx("phone_ding", "b1+0.04", -6, "front"), sx("door_chime", "b2+0.05", -9), sx("thwap", "c1+0.02", -7, "front"),
             sx("thwap", "d1+0.02", -10), sx("vine_boom", "d1.no+0.02", -7, "front"), sx("record_scratch", "d2+0.0", -3, "front"), sx("gasp", "d2+0.28", -5, "front"), sx("bass_drop", "e1+0.05", -9),
             sx("whoosh", "f1+0.0", -12), sx("table_rattle", "g1+0.1", -10), sx("plate_down", "g1+1.0", -13), sx("timer_tick", "h1+0.0", -9, until="h2.end"), sx("ding_dong", "i1+0.0", -6, "front"),
             sx("whoosh", "j1+0.0", -7, "front"), sx("plates_clatter", "j2.grab", -5, "front"), sx("tray_clang", "j2.grab+0.02", -9), sx("footsteps", "k1+0.0", -11), sx("thwap", "l1+0.06", -9, "front"), sx("plate_down", "l2.plate", -3, "front"),
             sx("envelope_rustle", "m2+0.55", -6, "front"), sx("timer_tick", "m3+0.0", -3, until="m3.no"), sx("vine_boom", "m3.no", -3, "front")],
        music=[dict(style="lofi", gain=-3, **{"from": "b1+0.0", "until": "d1.no"}), dict(style="boss", gain=-6, **{"from": "g1+0.0", "until": "k1.end"}), dict(style="piano", gain=9, **{"from": "l1+0.0", "until": "m2.end"})], twist="m3", bed={}, easter_egg=dict(shot="m2", what="Mom's own resolution: SAY NO TO LEO", seconds=1.5), relief=["l3"], music_mute_windows=[],
        hud_states=[q for t0, col, a, z in ((3, "cyan", "f1", "f1"), (130, "cyan", "g1", "g2"), (240, "green", "h1", "h2"), (354, "red", "i1", "j1")) for q in tick(t0, col, sum(x["frames"] for x in shots[:ids.index(a)]), sum(x["frames"] for x in shots[:ids.index(z) + 1]), a)] + [hud("RESOLUTION: FAILED", "red", "j2+0.0", "k1.end"), hud("12:00 AM", "cyan", "l1+0.0", "l1.end")],
        graphics=[], headline="", captions=dict(style="templates/captions.json", fixed=[], overrides=[], top_shots=["a1", "a2", "b1", "b2", "l2", "l3", "m2", "m3"], breaks={"12_leo": [1, 3, 2, 2, 3], "13_leo": [1, 3, 2]}))
    json.dump(d, open(f"{R}/config/ep54.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); E = M.Episode("ep54"); print(f"{E.length:.2f} s", E.missing)
    for s in E.shots: print(f"  {s['id']:4} {s['start']:6.2f}  {s['length']:.2f}  {s['frames']}  {s['beats']}")
if __name__ == "__main__": build()
