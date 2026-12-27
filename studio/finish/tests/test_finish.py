"""test_finish.py: the text rules and the blocking checks, with a made-up film (no voices, no ffmpeg). Run: python3 studio/finish/tests/test_finish.py"""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); W = tempfile.mkdtemp(); subprocess.run([sys.executable, H + "/../install.py", W], check=True, stdout=subprocess.DEVNULL); sys.dont_write_bytecode = True; sys.path[:0] = [W + "/scripts", W + "/scripts/lib"]
import manifest as M, qa_check as Q, rules as R
def film(**change):
    """9 s: Leo, relief, Mom. Words are spread evenly"""
    say = [("01_leo", "One sweaty thumb slip ruins everything", "voice over", 0, 3.), ("02_cru", "Pretty smooth see you", "amused", 4., 1.4), ("03_mom", "LEO why are forty kids here", "yelling", 5.5, 3.4)]; V = []
    for i, t, d, at, n in say:
        l = dict(id=i, character=i[3:], text=change.get(i, t), delivery=d, at=at); w = M.tokens(l["text"]); k = M.voice_key(l); f = f"{W}/assets/voice_cache/{k}"; open(f + ".wav", "w").close(); M.dump(f + ".json", dict(lead=0, end=n, words=[[x, n * j / len(w), n * (j + 1) / len(w)] for j, x in enumerate(w)])); V.append(l)
    S = [dict(id=i, frames=n, who=w) for i, n, w in (("a", 60, ["leo"]), ("b", 60, ["leo"]), ("h", 45, ["cru"]), ("i", 102, ["mom"]))]; [s.update(change.get("shot_" + s["id"], {})) for s in S]
    d = dict(fps=30, max_seconds=47, shots=S, vo_lines=V, sfx=[dict(sound="ding_dong", at="i+0.0")], hud_states=[{"title": "AURA: -5000", "color": "red", "from": 0, "to": 5}], headline="SENT TO THE WRONG CHAT.", twist="i", relief=["h"], captions=dict(fixed=[]), open_loop=None); d.update({k: v for k, v in change.items() if k in d}); M.dump(W + "/config/t.json", d); return M.Episode("t")
def faults(**change): E = film(**change); L = []; add = lambda ok, what, info="", hard=True: L.append(what) if hard and not ok else None; Q.texts(E, add); Q.zones(E, add); Q.story(E, add); return L
def expect(name, got, want): ok = any(want in g for g in got) if want else not got; print("ok  " if ok else "FAIL", name, "" if ok else got); return ok
cap = lambda t: dict(captions=dict(fixed=[{"line": "03_mom", "text": t, "from": 6, "to": 8.9}])); hud = lambda t, a, b: dict(hud_states=[{"title": t, "color": "red", "from": a, "to": b}])
OK = [expect("clean film passes", faults(), ""), expect("follow screen", faults(**hud("FOLLOW FOR MORE", 5, 7)), "no Follow"), expect("subscribe, even when spoken", faults(**{"03_mom": "LEO subscribe now please you"}), "no Follow"), expect("spoken 'like' is fine", faults(**{"01_leo": "You look like a dumpling today"}), ""),
    expect("end card after the last word", faults(**hud("DIG OUT OR EAT IT?", 8.89, 8.9)), "end card"), expect("rewind", faults(**{"01_leo": "Ten seconds earlier it was fine"}), "rewind"), expect("speaker not in the picture", faults(shot_i=dict(who=["leo"])), "who speaks"), expect("listener is fine", faults(shot_i=dict(who=["leo", "listener"])), ""),
    expect("disaster seen too early", faults(twist="h"), "last disaster"), expect("too long headline", faults(headline="THIS HEADLINE HAS FAR TOO MANY WORDS IN IT"), "headline"), expect("three counters at once", faults(hud_states=[{"title": f"A{i}", "color": "red", "from": 4, "to": 5} for i in range(3)]), "zones")]
E = film(**cap("f—[BLEEP]—ing dumplings [PAUSE] for every hungry kid here")); T = [q["text"] for q in E.captions() if q["line"] == "03_mom"]; OK += [expect("no tags, short bursts, capitals", [t for t in T if "[" in t or R.nwords(t) > 4 or t != t.upper()], ""), expect("bleeped word", T, "F***")]
OK.append(expect("caption is gone at the cut", [c["id"] for c in E.shots[1:] for q in E.captions() if q["t0"] < c["start"] - .05 and c["start"] <= q["t1"] < c["start"] + .02], "")); OK.append(expect("music windows", [] if [w[:2] for w in E.windows()] == [(0., 2.), (E.twist() - .2, E.length)] else E.windows(), ""))
print(f"{sum(OK)} of {len(OK)} tests passed"); sys.exit(not all(OK))
