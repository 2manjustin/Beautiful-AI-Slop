"""mk_ep11.py -> config/ep11.json. Words, captions and HUD are the user's, word for word (script of 2026-12-25, opening of his file of 2026-12-26, ending of his sheet of 2026-12-26 evening with the 1.5 s relief). Voices keep their natural speed; the cuts follow the words."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H).replace("\\", "/"); sys.path.insert(0, H + "/lib"); import manifest as M
PIC = os.environ.get("EP11_PICTURES", "/tmp/e11/film"); FPS = 30
LINES = [("01_leo", "New Year's Eve puts you belt to ass…", "voice over, fast, punchy"), ("02_leo", "…with your Yale scholarship closing at midnight on two percent. Friends are partying.", "voice over, dry, urgent"),
         ("03_leo", "Mei, ten bucks! Pack these orders so I can plug in and submit!", "rushed"), ("04_mei", "All packed! I tossed that heavy white brick into Order Four-Twelve!", "cheerful, innocent"),
         ("05_leo", "THAT'S MY CHARGER! Battery's at one percent—where is Four-Twelve?!", "screaming"), ("06_mom", "He just drove off! Get back here, the wok's burning!", "panicked, sharp"),
         ("07_leo", "You sprint into traffic, slide onto his hood at a red light, rip Bag Four-Twelve, and jam your charger in.", "voice over, breathless"),
         ("08_leo", "Eleven fifty-nine! Submitted! Happy—", "triumphant, cut off"),
         ("09_leo", "Wait—why's the light green?!", "pure terror"), ("10_leo", "STOP DRIVING, I'M STILL ON YOUR HOOD!", "pure terror")]      # one sentence of the script, spoken in two shots
FILMED = dict(a1=27, a2=49, b1=92, b2=53, b3=60, g1=77, g2=50, g3=42, h1=44, h3=88, i1=78, i3=57, i4=57, i2=72)      # pictures filmed before the wording changed
WAS = dict(g3=.143, h1=.61, h3=2.141, i1=1.05, wait=1.218)      # second of the filmed shot: bag rips, plug goes in, SUBMIT is pressed, the light turns green, his mouth starts "Wait"
#        name, line, first word after .. s, room after the last word, [(shot, cut in at this word of the line, + s)]
BEATS = [("01 Hook", "01_leo", .05, .04, [("a1", None, 0), ("a2", "you", -.05)]), ("02 Stakes", "02_leo", .04, .95, [("b1", None, 0), ("b2", "Friends", -.06), ("b3", "partying", .50)]), ("03 Shortcut", "03_leo", .10, .22, [("c1", None, 0), ("c2", "Pack", -.06)]),
         ("04 Backfires", "04_mei", .10, .50, [("d1", None, 0), ("d2", "heavy", -.05), ("d3", "Order", -.05)]), ("05 Crisis Doubles", "05_leo", .30, .16, [("e1", None, 0), ("e2", "Battery's", -.05), ("e3", "where", -.08)]),
         ("06 Mom", "06_mom", .34, .22, [("f1", None, 0), ("f2", "drove", -.05), ("f3", "Get", -.08)]), ("07 Sprint", "07_leo", .70, .25, [("g1", None, 0), ("g2", "slide", -.12), ("g3", "rip", -WAS["g3"]), ("h1", "and", -.05)]),
         ("08 Relief", "08_leo", .50, 2.2, [("h3", None, 0), ("i1", "Happy", -.05)]), ("09 Fresh Disaster", None, 0, 1.8, [("i3", None, 0)]), ("09 Fresh Disaster", None, 0, 1.8, [("i4", None, 0)]), ("09 Fresh Disaster", "10_leo", .22, .04, [("i2", None, 0)]), ("10 Black", None, 0, .07, [("end", None, 0)])]
VIS = dict(a1="Extreme close-up: the gold and red OPEN NEW YEAR'S EVE window sign flashes; whip-pan.", a2="Leo up to his neck in white takeout bags, the laptop flashes red 2% BATTERY.", b1="Laptop: YALE SCHOLARSHIP CLOSES 12:00 AM, buried under white takeout bags.", b2="Phone: Devon and friends cheer under disco lights, 2027!!", b3="Fifty white bags crash down over Booth Four, fireworks in the window.",
    c1="Two-shot at the counter: Leo slaps a crisp $10 bill into Mei's hand (yellow sweater, party glasses).", c2="He points frantically at the wall of bags.", d1="Mei drops the white brick into the last brown bag (#412) and staples it.", d2="She hands it out of the door to a customer.", d3="Two thumbs up.",
    e1="Leo yanks the cord up: an empty end dangles.", e2="Laptop flashes red 1% BATTERY.", e3="Leo screams, both hands in his hair.", f1="Mom at the kitchen doorway points out of the window.", f2="Red tail lights pull on to the street.", f3="She grabs Leo's sleeve, wok flames shoot up behind her.",
    g1="Leo bursts out into the night traffic, laptop in his arms.", g2="He slides over the hood of the red sedan at the red light.", g3="Through the passenger window he rips open bag #412.", h1="The white brick goes into the dashboard outlet.", h3="The screen wakes up, his finger slams SUBMIT, SCHOLARSHIP SENT, fireworks overhead.", 
    i1="Wide intersection: Leo on the hood with both fists up; click, the light turns green.", i3="The sedan shoots off through the green light, Leo thrown flat on to the windshield, fireworks behind.", i4="Beside the car: the neon shops fly past, his legs flap in the wind.", i2="The sedan speeds down the avenue with Leo flat on the windshield, holding on to the wipers. Hard cut to black.", end="Black.")
pl = lambda x: "".join(c for c in x.lower() if c.isalnum())
def build():
    who = {"mei": "mei"}; Q = {l[0]: dict(id=l[0], character=l[0][3:], text=l[1], delivery=l[2], voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + l[0][3:], language="English", speed="natural")) for l in LINES}; W = {}
    for i, l in Q.items(): v = M.J(f"{R}/assets/voice_cache/{M.voice_key(l)}.json"); W[i] = [(w, a - v["lead"], b - v["lead"]) for w, a, b in v["words"]], v["end"] - v["lead"]
    def ix(i, k): k, n = (k.split("#") + ["1"])[:2]; return [j for j, w in enumerate(W[i][0]) if pl(w[0]) == pl(k)][int(n) - 1]
    w = lambda i, k, e=1: W[i][0][ix(i, k)][e]; shots, at, bt, st, CUT = [], {}, {}, {}, {}      # CUT = pictures left out at the beginning of a filmed shot
    for name, i, lead, tail, S in BEATS:
        n = round((lead + W[i][1] + tail) * FPS) if i else round((tail or .5) * FPS); c = [0] + [round((lead + w(i, k) + d) * FPS) for _, k, d in S[1:]] + [n]
        for j, (q, _, _) in enumerate(S): c[j + 1] = min(c[j + 1], c[j] + FILMED.get(q, 9999))      # never longer than what was filmed
        if name == "08 Relief":      # he is cut off by the click, then the same shot goes on to the end of line 9
            CUT["i1"] = max(0, round((WAS["i1"] - .05 - (w(i, "Happy", 2) - w(i, "Happy")) - .02) * FPS)); c[-1] = c[1] + round((WAS["wait"] + W["09_leo"][1]) * FPS) - CUT["i1"]; at["09_leo"] = f"i1+{WAS['wait'] - CUT['i1'] / FPS:.3f}"
            CUT["h3"] = round((WAS["h3"] - (lead + w(i, "Submitted") - .06)) * FPS)
        if name == "07 Sprint": CUT["g1"] = 77 - c[1]
        if i and c[-1] / FPS < lead + W[i][1] - .01: raise SystemExit(f"STOP {i}: the line is {lead + W[i][1] - c[-1] / FPS:.2f} s longer than its filmed pictures")
        if i: at[i] = f"{S[0][0]}+{lead}"
        for (s, _, _), a, b in zip(S, c, c[1:]): shots.append(dict(id=s, beat=name, frames=b - a, visual=VIS[s])); bt[s] = {}; st[s] = (i, a / FPS - lead if i else 0)
    T = lambda s, k, d=0, e=1: round(w(st[s][0], k, e) - st[s][1] + d, 3)      # second of the shot at which a word starts (e=2: ends)
    L = {s["id"]: s["frames"] / FPS for s in shots}
    bt["a1"] = dict(whip=round(L["a1"] - .10, 3)); bt["c1"] = dict(slap=T("c1", "ten", -.02)); bt["d1"] = {"in": T("d1", "tossed", -.10), "clack": round(max(T("d1", "tossed", -.10) + .42, L["d1"] - .32), 3)}; bt["d2"] = dict(give=.45); bt["e1"] = dict(yank=.24); bt["f3"] = dict(grab=.22); bt["g3"] = dict(rip=WAS["g3"])
    bt["h1"] = dict(plug=WAS["h1"]); bt["h3"] = dict(submit=round(WAS["h3"] - CUT["h3"] / FPS, 3)); bt["i1"] = dict(green=round(WAS["i1"] - CUT["i1"] / FPS, 3))
    for q, k in CUT.items():
        o, g = f"{PIC}/{q}/cut", f"{PIC}/{q}/graded"; os.makedirs(o, exist_ok=True); [os.remove(f"{o}/{f}") for f in os.listdir(o)]
        if L[q] * FPS + k > FILMED[q]: raise SystemExit(f"STOP {q}: {L[q] * FPS + k - FILMED[q]:.0f} pictures more than filmed")
        for f in sorted(os.listdir(g) if os.path.isdir(g) else []): int(f[:4]) > k and os.symlink(f"{g}/{f}", f"{o}/{int(f[:4]) - k:04d}.png")
    for s in shots: s.update(prompt=s["visual"], beats=bt[s["id"]], pictures=dict(final=f"{PIC}/{s['id']}/{'cut' if s['id'] in CUT else 'graded'}", tests=[f"{PIC}/{s['id']}"]))
    sx = lambda s, a, g, b="sfx", **k: dict(sound=s, at=a, gain=g, bus=b, **k); hud = lambda t, c, a, b: {"title": t, "color": c, "from": a, "to": b, "xy": [.5, .16]}
    d = dict(episode=11, id="ep11", title="Midnight Rush", fps=FPS, size=[1080, 1920], target_seconds=41.5, max_seconds=47.0, loudness=dict(lufs=-14.0, true_peak=-1.0),
        open_loop=dict(question="Will Leo submit the scholarship before midnight?", opens="a1", second_loop="e1", answered="h3.submit"), props=[dict(name="charger", planted="d1.in", returns="h1.plug")], shots=shots, vo_lines=[dict(Q[l[0]], at=at[l[0]]) for l in LINES], cut_in=CUT,
        sfx=[sx("party_horn", "a1+0.0", -5, "front", until="a1.whip"), sx("cash_slap", "a1.whip-0.02", -2, "front"), sx("whoosh", "a1.whip-0.06", -9), sx("batt_beep", "a2+0.12", -3, "front"), sx("vine_boom", "a2+0.02", -4, "front"), sx("batt_beep", "a2+0.74", -8, "front"),
             sx("printer_brrt", "b1+0.0", -9, until="b1+1.8"), sx("party", "b2+0.0", -11, until="b2.end"), sx("tray_clang", "b3+0.0", -4, "front"), sx("bags_crash", "b3+0.02", -8), sx("fireworks", "b3+0.10", -14, until="b3.end"), sx("cash_slap", "c1.slap-0.01", -2, "front"), sx("register", "c1.slap+0.12", -9), sx("whoosh", "c2+0.0", -13),
             sx("thwap", "d1.in", -8), sx("stapler", "d1.clack-0.02", -2, "front"), sx("ding_dong", "d2+0.15", -8), sx("cartoon_pop", "d3+0.12", -9),
             sx("record_scratch", "e1+0.0", -3, "front"), sx("alarm_beep", "e2+0.0", -8, "front"), sx("whoosh", "e3+0.0", -11), sx("tire_chirp", "f2+0.0", -9), sx("wok_whoosh", "f3+0.30", -6, "front"),
             sx("horn", "g1+0.30", -9, "front"), sx("whoosh", "g2+0.35", -8), sx("horn", "g2+0.9", -14), sx("paper_rip", "g3.rip-0.02", -2, "front"),
             sx("plug_ding", "h1.plug", -3, "front"), sx("button_slam", "h3.submit-0.01", -2, "front"), sx("victory_chime", "h3.submit+0.12", -8, until="i1.green"), sx("fireworks", "h3.submit+0.0", -13, until="i1.green"),
             sx("light_click", "i1.green-0.01", 0, "front"), sx("vroom", "i3+0.0", -4, "front", until="i4.end"), sx("tire_screech", "i3+0.05", -7), sx("scream_wind", "i3+0.5", -13, until="i4.end"), sx("fireworks", "i3+0.2", -15, until="i2.end"), sx("vroom", "i2+0.0", -13, until="i2.end"), sx("scream_wind", "i2+0.0", -17, until="i2.end"), sx("xp_shutdown", "end-0.30", -5),
             sx("trap_auld", "g1+0.0", -8, "music", until="h1.end"), sx("triumph", "h3+0.0", -9, "music", until="i1.green-0.2")],
        music=[], music_mute_windows=[dict(before="b1", seconds=99, why="no music in the hook"), dict(before="i3", seconds=round(L["i1"] - bt["i1"]["green"] + .2, 3), why="hard stop before the last beat")], end_fade=dict(seconds=0) if 0 else None,
        hud_states=[hud("DEC 31 // 2% BATTERY", "red", "a1+0.0", "a2.end"), hud("CLOCK: 11:55 PM // BAGS: 0/50", "red", "b1+0.0", "b3.end"), hud("BAGS: 12 / 50", "cyan", "c1+0.0", "c2.end"), hud("BAGS: 50 / 50 ✓", "green", "d1.clack", "d3.end"), hud("BATTERY: 1% ⚠️", "red", "e1+0.0", "e3.end"), hud("CLOCK: 11:58 PM", "red", "f1+0.0", "f3.end"),
                    hud("CLOCK: 11:59 PM", "red", "g1+0.0", "h1.end"), hud("SCHOLARSHIP: SENT ✓", "green", "h3.submit+0.14", "i1.green"), hud("SPEED: 45 MPH", "red", "i3+0.4", "i2.end")],
        graphics=[], headline="OPEN NEW YEAR'S EVE", captions=dict(style="templates/captions.json", fixed=[], overrides=[]))
    if d["end_fade"] is None: d.pop("end_fade")
    F = d["captions"]["fixed"]
    def two(i, a, b, k, end, ca=None, cb=None): F.extend([dict(line=i, text=a, **{"from": f"{i}.start-0.03", "to": f"{i}:{k}-0.04"}, **({"color": ca} if ca else {})), dict(line=i, text=b, **{"from": f"{i}:{k}-0.04", "to": end}, **({"color": cb} if cb else {}))])
    two("01_leo", "NEW YEAR'S EVE", "= BELT TO ASS.", "belt", "a2.end"); F[-2]["to"] = "a1.end"; two("02_leo", "FRIENDS: PARTYING.", "YOU: 50 BAGS + 2%.", "partying", "b3.end"); F[-2]["from"] = "02_leo:Friends-0.04"; two("03_leo", "TEN BUCKS TO MEI.", "PACK THESE BAGS!", "Pack", "c2.end"); two("04_mei", "PACKED THAT WHITE BRICK", "INTO ORDER #412!", "into", "d3.end", "mei", "mei")
    two("05_leo", "THAT'S MY CHARGER!!", "1% BATTERY!!", "Battery's", "e3.end", "yell", "yell"); two("06_mom", "HE JUST DROVE OFF!", "WOK'S BURNING!", "Get", "f3.end", "mom", "mom"); two("07_leo", "SPRINT INTO TRAFFIC.", "JAM CHARGER IN.", "jam", "h1.end"); F[-2]["to"] = "g3+0.0"
    two("08_leo", "11:59 PM!", "SUBMITTED! HAPPY—", "Submitted", "i1.green"); two("10_leo", "STOP DRIVING!!", "STILL ON YOUR HOOD!!", "I'M", "i2.end", "yell", "yell")
    import finish_kit as K
    for q in F:
        z = 1.25
        while z > .8 and K.font(round(.0325 * 1920 * z)).getlength(q["text"]) > .755 * 1080: z = round(z - .05, 2)
        if z < 1.25: d["captions"]["overrides"].append(dict(line=q["line"], text=[q["text"]], size=z, w=.76))
    d["captions"]["overrides"].append(dict(line="01_leo", text=["= BELT TO ASS."], y=.545))      # above the laptop, so that 2% BATTERY can be read
    save = lambda: json.dump(d, open(f"{R}/config/ep11.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); save(); E = M.Episode("ep11")
    for z in d["music_mute_windows"]: z["seconds"] = min(z["seconds"], int(E.t(z["before"]) * 1000) / 1000)
    save(); print(f"{E.length:.2f} s"); [print(f"  {s['id']:4} {s['start']:6.2f}  {s['length']:.2f}  {s['frames']}  {s['beats']}") for s in E.shots]
if __name__ == "__main__": build()
