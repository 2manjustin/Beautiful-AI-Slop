"""mk_ep11.py -> config/ep11.json. Words, captions and HUD are the user's, word for word: the rewrite ("Leo rewrites: four yeses and at least 8") that Justin approved on 2026-12-28 ("these are all good"): a midnight call with his crush instead of the scholarship. The older version is mk_ep11_scholarship.py. Voices keep their natural speed; the cuts follow the words."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H).replace("\\", "/"); sys.path.insert(0, H + "/lib"); import manifest as M
PIC = os.environ.get("EP11_PICTURES", "/tmp/e11/film"); FPS = 30
LINES = [("01_leo", "Everyone's at a New Year's party except you.", "voice over, dry, punchy"), ("02_leo", "Your crush is calling at midnight. You're on two percent.", "voice over, urgent"),
         ("03_leo", "Mei, ten bucks! Pack these orders so I can plug in!", "rushed"), ("04_mei", "All packed! I tossed that heavy white brick into Order Four-Twelve!", "cheerful, innocent"),
         ("05_leo", "THAT'S MY CHARGER! Battery's at one percent—where is Four-Twelve?!", "screaming"), ("06_mom", "He just drove off! Get back here, the wok's burning!", "panicked, sharp"),
         ("07_leo", "You sprint into traffic, slide onto his hood at a red light, rip Bag Four-Twelve, and jam your charger in.", "voice over, breathless"),
         ("08_leo", "Eleven fifty-nine! Happy—", "triumphant, cut off"), ("11_crush", "Leo? Are you on a CAR?", "confused"),
         ("09_leo", "Wait—why's the light green?!", "pure terror"), ("10_leo", "STOP DRIVING, I'M STILL ON YOUR HOOD!", "pure terror")]      # one sentence of the script, spoken in two shots
FILMED = dict(b2=53, e2=52)      # pictures filmed already; every other shot is filmed for these voices
WAS = dict(g3=.143, h3=1.17)      # second of the shot: bag rips; ANSWER is pressed
#        name, line, first word after .. s, room after the last word, [(shot, cut in at this word of the line, + s)]
BEATS = [("01 Hook", "01_leo", .05, .06, [("a1", None, 0), ("b2", "New", -.05), ("a2", "except", -.05)]), ("02 Stakes", "02_leo", .06, .19, [("b1", None, 0)]), ("03 Shortcut", "03_leo", .10, .12, [("c1", None, 0), ("c2", "Pack", -.06)]),
         ("04 Backfires", "04_mei", .10, .50, [("d1", None, 0), ("d2", "heavy", -.05), ("d3", "Order", -.05)]), ("05 Crisis Doubles", "05_leo", .30, .16, [("e1", None, 0), ("e2", "Battery's", -.05), ("e3", "where", -.08)]),
         ("06 Mom", "06_mom", .34, .22, [("f1", None, 0), ("f2", "drove", -.05), ("f3", "Get", -.08)]), ("07 Sprint", "07_leo", .50, .25, [("g1", None, 0), ("g2", "slide", -.12), ("g3", "rip", -WAS["g3"]), ("h1", "and", -.05)]),
         ("08 Relief", "08_leo", .35, .62, [("h3", None, 0), ("i0", "Happy", .0)]), ("08 Call", "11_crush", .12, .10, [("j1", None, 0)]), ("09 Fresh Disaster", "09_leo", .40, .0, [("i1", None, 0)]), ("09 Fresh Disaster", "10_leo", .72, .0, [("i3", None, 0), ("i4", "STOP", -.10), ("i2", "I'M", -.12)])]
MUSIC = [dict(style="boss", gain=-5, **{"from": "g1+0.0", "until": "h1.end"})]      # Justin, 27 Dec: the music of the past videos, no chatting customers
TWIST = "i1"; EGG = dict(shot="c2", what="note on the kitchen wall: LEO'S DAYS OFF, all crossed out", seconds=1.2)
ROOMS = dict(a="booth4", b="booth4", c="counter", d="counter", d2="street", d3="street", e="booth4", f="kitchen", f2="street", g="street", h="street", i="street", j="street")
WHO = dict(a="leo", b1="leo", b2="listener", j="crush", c="leo mei", d="mei", e1="leo", e2="listener", e3="leo", f1="mom", f2="listener", f3="mom leo", g="leo", h="leo", i="leo")
STILL = "a1 a2 j1 c1 d1 e1 e3 f3 i0 i1 i2 i3 i4".split()      # filmed with their own zooms and shakes
VIS = dict(a1="First picture: a takeout bag lands on Leo's head behind the laptop with 2% BATTERY, fireworks in the window.", a2="Closer, from the other side: bags rain down around him, the screen flashes 2%.", b1="Buried behind bags he holds the laptop over his head: his crush asks: Midnight call?; a bag knocks it, then 2% BATTERY.", b2="Phone: Devon and friends cheer under disco lights, 2027!!",
    c1="Two-shot at the counter: Leo slaps a crisp $10 bill into Mei's hand (yellow sweater, party glasses).", c2="He points frantically at the wall of bags.", d1="Mei drops the white brick into the last brown bag (#412) and staples it.", d2="She hands it out of the door to a customer.", d3="Two thumbs up.",
    e1="Leo yanks the cord up: an empty end dangles.", e2="Laptop flashes red 1% BATTERY.", e3="Leo screams, both hands in his hair.", f1="Mom at the kitchen doorway points out of the window.", f2="Red tail lights pull on to the street.", f3="She grabs Leo's sleeve, wok flames shoot up behind her.",
    g1="Leo bursts out into the night traffic, laptop in his arms.", g2="He slides over the hood of the red sedan at the red light.", g3="Through the passenger window he rips open bag #412.", h1="The white brick goes into the dashboard outlet.", h3="The screen wakes up: MIDNIGHT CALL, his finger slams ANSWER, his crush appears at her party.", j1="Closer on the laptop: his crush leans in, confused; in the corner of the call Leo stands on the hood.", 
    i0="Beside the red light Leo jumps from the street back on to the hood, fists up.", i1="Wide intersection: Leo on the hood with both fists up; click, the light turns green.", i3="The sedan shoots off through the green light, Leo thrown flat on to the windshield, fireworks behind.", i4="Beside the car: the neon shops fly past, his legs flap in the wind.", i2="The sedan speeds down the avenue with Leo flat on the windshield, holding on to the wipers. Hard cut to black.", end="Black.")
pl = lambda x: "".join(c for c in x.lower() if c.isalnum())
def build():
    who = {"mei": "mei"}; Q = {l[0]: dict(id=l[0], character=l[0][3:], text=l[1], delivery=l[2], voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + l[0][3:], language="English", speed="natural")) for l in LINES}; W = {}
    for i, l in Q.items(): v = M.J(f"{R}/assets/voice_cache/{M.voice_key(l)}.json"); W[i] = [(w, a - v["lead"], b - v["lead"]) for w, a, b in v["words"]], v["end"] - v["lead"]
    def ix(i, k): k, n = (k.split("#") + ["1"])[:2]; return [j for j, w in enumerate(W[i][0]) if pl(w[0]) == pl(k)][int(n) - 1]
    w = lambda i, k, e=1: W[i][0][ix(i, k)][e]; shots, at, bt, st, CUT = [], {}, {}, {}, {}      # CUT = pictures left out at the beginning of a filmed shot
    for name, i, lead, tail, S in BEATS:
        n = int((lead + W[i][1] + tail) * FPS + .72) if i else round((tail or .5) * FPS); c = [0] + [round((lead + w(i, k) + d) * FPS) for _, k, d in S[1:]] + [n]
        for j, (q, _, _) in enumerate(S): c[j + 1] = min(c[j + 1], c[j] + FILMED.get(q, 9999))      # never longer than what was filmed
        if name == "08 Relief": WAS["h3"] = 1.17      # ANSWER is pressed, as filmed
        if i and c[-1] / FPS < lead + W[i][1] - .01: raise SystemExit(f"STOP {i}: the line is {lead + W[i][1] - c[-1] / FPS:.2f} s longer than its filmed pictures")
        if i: at[i] = f"{S[0][0]}+{lead}"
        for (s, _, _), a, b in zip(S, c, c[1:]): shots.append(dict(id=s, beat=name, frames=b - a, visual=VIS[s])); bt[s] = {}; st[s] = (i, a / FPS - lead if i else 0)
    T = lambda s, k, d=0, e=1: round(w(st[s][0], k, e) - st[s][1] + d, 3)      # second of the shot at which a word starts (e=2: ends)
    L = {s["id"]: s["frames"] / FPS for s in shots}
    bt["c1"] = dict(slap=T("c1", "ten", -.02)); bt["d1"] = {"in": T("d1", "tossed", -.10), "clack": round(max(T("d1", "tossed", -.10) + .42, L["d1"] - .32), 3)}; bt["d2"] = dict(give=.45); bt["e1"] = dict(yank=.24); bt["f3"] = dict(grab=.22); bt["g3"] = dict(rip=WAS["g3"])
    bt["h1"] = dict(plug=T("h1", "charger", .0)); bt["h3"] = dict(submit=round(WAS["h3"], 3)); bt["i0"] = dict(land=.49); bt["i1"] = dict(green=.38)      # red long enough to be seen, green just before "Wait"
    for q, k in CUT.items():
        o, g = f"{PIC}/{q}/cut", f"{PIC}/{q}/graded"; os.makedirs(o, exist_ok=True); [os.remove(f"{o}/{f}") for f in os.listdir(o)]
        if L[q] * FPS + k > FILMED[q] + .01: raise SystemExit(f"STOP {q}: {L[q] * FPS + k - FILMED[q]:.0f} pictures more than filmed")
        for f in sorted(os.listdir(g) if os.path.isdir(g) else []): int(f[:4]) > k and os.symlink(f"{g}/{f}", f"{o}/{int(f[:4]) - k:04d}.png")
    g = lambda D, q, z=None: D.get(q, D.get(q[0], z))
    for s in shots:
        s["room"] = g(ROOMS, s["id"], "booth4"); s["who"] = g(WHO, s["id"], "").split()
        if not s["who"]: s.pop("who")
        if s["id"] in STILL: s["camera"] = False
    for s in shots: s.update(prompt=s["visual"], beats=bt[s["id"]], pictures=dict(final=f"{PIC}/{s['id']}/{'cut' if s['id'] in CUT else 'graded'}", tests=[f"{PIC}/{s['id']}"]))
    sx = lambda s, a, g, b="sfx", **k: dict(sound=s, at=a, gain=g, bus=b, **k); hud = lambda t, c, a, b: {"title": t, "color": c, "from": a, "to": b, "xy": [.5, .16]}
    d = dict(episode=11, id="ep11", title="Midnight Rush", fps=FPS, size=[1080, 1920], target_seconds=41.5, max_seconds=47.0, loudness=dict(lufs=-14.0, true_peak=-1.5),
        open_loop=dict(question="Will Leo make the midnight call with his crush?", opens="a1", second_loop="e1", answered="h3.submit"), props=[dict(name="charger", planted="d1.in", returns="h1.plug")], shots=shots, vo_lines=[dict(Q[l[0]], at=at[l[0]]) for l in LINES], cut_in=CUT,
        sfx=[sx("thwap", "a1+0.0", -3, "front"), sx("bags_crash", "a1+0.12", -6, "front"), sx("batt_beep", "a2+0.12", -3, "front"), sx("vine_boom", "a2+0.02", -4, "front"), sx("batt_beep", "a2+0.74", -8, "front"),
             sx("phone_ding", "b1+0.04", -5, "front"), sx("thwap", "b1+0.98", -6, "front"), sx("thwap", "b1+2.18", -7, "front"), sx("batt_beep", "b1+2.30", -5, "front"), sx("batt_beep", "b1+2.80", -9, "front"), sx("party", "b2+0.0", -11, until="b2.end"), sx("cash_slap", "c1.slap-0.01", -2, "front"), sx("register", "c1.slap+0.12", -9), sx("whoosh", "c2+0.0", -13),
             sx("thwap", "d1.in", -8), sx("stapler", "d1.clack-0.02", -2, "front"), sx("ding_dong", "d2+0.15", -8), sx("cartoon_pop", "d3+0.12", -9),
             sx("record_scratch", "e1+0.0", -3, "front"), sx("alarm_beep", "e2+0.0", -8, "front"), sx("whoosh", "e3+0.0", -11), sx("tire_chirp", "f2+0.0", -9), sx("wok_whoosh", "f3+0.30", -6, "front"),
             sx("horn", "g1+0.30", -9, "front"), sx("whoosh", "g2+0.35", -8), sx("horn", "g2+0.9", -14), sx("paper_rip", "g3.rip-0.02", -2, "front"),
             sx("plug_ding", "h1.plug", -3, "front"), sx("button_slam", "h3.submit-0.01", -2, "front"), sx("party", "h3.submit+0.10", -13, until="j1.end"), sx("fireworks", "h3.submit+0.0", -15, until="j1.end"),
             sx("whoosh", "i0+0.0", -7), sx("binder_thud", "i0.land-0.02", -4), sx("light_click", "i1.green-0.03", 0, "front"), sx("vroom", "i3+0.0", -4, "front", until="i4.end"), sx("tire_screech", "i3+0.05", -7), sx("scream_wind", "i3+0.3", -13, until="i4.end"), sx("fireworks", "i3+0.2", -15, until="i2.end"), sx("vroom", "i2+0.0", -13, until="i2.end"), sx("scream_wind", "i2+0.0", -17, until="i2.end"), sx("xp_shutdown", "i2.end-0.45", -9)],
        music=MUSIC, twist=TWIST, bed={}, easter_egg=EGG, relief=["h3"], music_mute_windows=[] if 1 else [dict(before="b1", seconds=99, why="no music in the hook"), dict(before="i3", seconds=round(L["i1"] - bt["i1"]["green"] + .2, 3), why="hard stop before the last beat")], 
        hud_states=[hud("BAGS: 12 / 50", "cyan", "c1+0.0", "c2.end"), hud("BAGS: 50 / 50 ✓", "green", "d1.clack", "d3.end"), hud("BATTERY: 1% ⚠️", "red", "e1+0.0", "e3.end"), hud("CLOCK: 11:58 PM", "red", "f1+0.0", "f3.end"),
                    hud("CLOCK: 11:59 PM", "red", "g1+0.0", "g1.end"), hud("CLOCK: 11:59 PM", "red", "g3+0.0", "h1.end"), hud("SPEED: 45 MPH", "red", "i3+0.1", "i2.end")],
        graphics=[], headline="", captions=dict(style="templates/captions.json", fixed=[], overrides=[]))
    F = d["captions"]["fixed"]
    def two(i, a, b, k, end, ca=None, cb=None): F.extend([dict(line=i, text=a, **{"from": f"{i}.start-0.03", "to": f"{i}:{k}-0.04"}, **({"color": ca} if ca else {})), dict(line=i, text=b, **{"from": f"{i}:{k}-0.04", "to": end}, **({"color": cb} if cb else {}))])
    two("01_leo", "EVERYONE'S PARTYING.", "YOU'RE WORKING.", "except", "a2.end"); [q.update(box=[90, 210, 990, 330]) for q in F[-2:]]; F[-2]["from"] = "a1+0.0"      # his new title
    two("02_leo", "YOUR CRUSH IS CALLING", "AT MIDNIGHT.", "at", "02_leo:You're-0.04"); F.append(dict(line="02_leo", text="YOU'RE ON TWO PERCENT.", **{"from": "02_leo:You're-0.04", "to": "b1.end"})); two("03_leo", "TEN BUCKS TO MEI.", "PACK THESE BAGS!", "Pack", "c2.end"); two("04_mei", "PACKED THAT WHITE BRICK", "INTO ORDER #412!", "into", "d3.end", "mei", "mei")
    two("05_leo", "THAT'S MY CHARGER!!", "1% BATTERY!!", "Battery's", "e3.end", "yell", "yell"); two("06_mom", "HE JUST DROVE OFF!", "WOK'S BURNING!", "Get", "f3.end", "mom", "mom"); two("07_leo", "SPRINT INTO TRAFFIC.", "JAM CHARGER IN.", "jam", "h1.end"); F[-2]["to"] = "07_leo:slide-0.04"
    for tx, w0, to in (("SLIDE ONTO HIS HOOD", "slide", "07_leo:at-0.04"), ("AT A RED LIGHT,", "at", "07_leo:rip-0.04"), ("RIP BAG FOUR-TWELVE,", "rip", "07_leo:jam-0.04")): F.append(dict(line="07_leo", text=tx, **{"from": f"07_leo:{w0}-0.04", "to": to}))      # his spoken words, so that the climax reads without sound
    two("08_leo", "11:59 PM!", "HAPPY—", "Happy", "i0.end"); two("11_crush", "LEO?", "ARE YOU ON A CAR?", "Are", "j1.end", "other", "other"); two("10_leo", "STOP DRIVING!!", "STILL ON YOUR HOOD!!", "I'M", "i2.end")
    save = lambda: json.dump(d, open(f"{R}/config/ep11.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); save(); E = M.Episode("ep11")
    save(); print(f"{E.length:.2f} s"); [print(f"  {s['id']:4} {s['start']:6.2f}  {s['length']:.2f}  {s['frames']}  {s['beats']}") for s in E.shots]
if __name__ == "__main__": build()
