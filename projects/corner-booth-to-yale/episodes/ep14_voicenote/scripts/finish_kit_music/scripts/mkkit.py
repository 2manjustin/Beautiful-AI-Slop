"""mkkit.py: turns one episode's table (mk_epNN.py) into config/epNN.json. Voices keep their natural speed; the cuts follow the words.
Optional names in the table, all from the user's guide of 2026-12-27:
  TWIST = "i1"                      shot in which the last disaster starts (music is off from 0.2 s before it)
  ROOMS = dict(f="school", e1="kitchen")   place of a shot, or of all shots with that first letter: booth4 (default) kitchen counter school street none
  WHO = dict(e1="mom", g1="dev leo")       who is seen in a shot (reaction shots: write "listener" too); the check compares it with who speaks
  SNAP = ["i2+0.1"], FOCUS = dict(a1=[.5, .3]), STILL = ["d1"]     own punchline zooms, what a zoom aims at, shots without added camera moves;  CAMERA = False when all moves are filmed already
  SILENT = ["h2"]                   shots whose silence is the punchline
  EGG = dict(shot="f2", what="14 MISSED CALLS", seconds=1.0)       the hidden joke for people who watch again
  BED = dict(style="lofi", gain=0) or False       the music under the whole film: lofi (default) boss piano violin drive;  MUSIC = [{"style": "boss", "from": "d1", "until": "e2", "gain": 0}]  another piece for one stretch;  MUTE = [dict({"from": "g1", "to": "g1.end"}, why="..")]
A negative lead in BEATS is a J-cut: ("09 Mom", "09_mom", -.22, ..) lets her voice start .22 s before her picture. The film ends on the last word; a black shot at the end is left out."""
import os, re, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H).replace("\\", "/"); sys.path[:0] = [H, H + "/lib"]; import manifest as M
FPS = 30; pl = lambda x: "".join(c for c in x.lower() if c.isalnum())
import types; sys.modules["headline"] = types.SimpleNamespace(draw=lambda ep, *a, **k: f"headline_{ep}.png")      # older tables still ask for a drawn headline; the kit draws HEADLINE itself, so that picture is left out
sx = lambda s, a, g, b="sfx", **k: dict(sound=s, at=a, gain=g, bus=b, **k); hud = lambda t, c, a, b: {"title": t, "color": c, "from": a, "to": b, "xy": [.5, .16]}
CHAR = dict(cus="other", aun="other", gpa="grandpa", yal="other", drv="other", tea="other", cru="other")
def build(ep, K):
    n_ = f"ep{ep}"; PIC = os.environ.get("EP_PICTURES", f"/tmp/e{ep}/film")
    Q = {i: dict(id=i, character=i[3:], text=t, delivery=d, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")) for i, t, d in K.LINES}; W = {}
    for i, l in Q.items(): v = M.J(f"{R}/assets/voice_cache/{M.voice_key(l)}.json"); W[i] = [(w, a - v["lead"], b - v["lead"]) for w, a, b in v["words"]], v["end"] - v["lead"]
    def ix(i, k): k, n = (k.split("#") + ["1"])[:2]; return [j for j, w in enumerate(W[i][0]) if pl(w[0]) == pl(k)][int(n) - 1]
    w = lambda i, k, e=1: W[i][0][ix(i, k)][e]; shots, at, bt, st = [], {}, {}, {}
    last = [b for b in K.BEATS if b[1]][-1]
    for name, i, lead, tail, S in K.BEATS:
        if not i: continue
        n = -int(-(lead + W[i][1] + 1e-4) * FPS // 1) if name == last[0] else round((lead + W[i][1] + tail) * FPS); c = [0] + [round((lead + w(i, k) + d) * FPS) for _, k, d in S[1:]] + [n]
        at[i] = f"{S[0][0]}{lead:+}"
        for (s, _, _), a, b in zip(S, c, c[1:]): shots.append(dict(id=s, beat=name, frames=b - a, visual=K.VIS[s])); bt[s] = {}; st[s] = (i, a / FPS - lead if i else 0)
    T = lambda s, k, d=0, e=1: round(w(st[s][0], k, e) - st[s][1] + d, 3); L = {s["id"]: s["frames"] / FPS for s in shots}
    for s, v in K.beats(T, L).items(): bt[s] = v
    for s in shots: s.update(prompt=s["visual"], beats=bt[s["id"]], pictures=dict(final=f"{PIC}/{s['id']}/graded", tests=[f"{PIC}/{s['id']}"]))
    for k, s in enumerate(shots):
        g = lambda n, z=None: (lambda D: D.get(s["id"], D.get(s["id"][0], z)))(getattr(K, n, {})); s["room"] = g("ROOMS", "booth4");
        if g("WHO"): s["who"] = g("WHO").split()
        if g("FOCUS"): s["focus"] = g("FOCUS")
        if getattr(K, "CAMERA", True) is False or s["id"] in getattr(K, "STILL", []): s["camera"] = False
        if s["id"] in getattr(K, "SILENT", []): s["intentional_silence"] = True
        z = [x for x in getattr(K, "SNAP", []) if re.split(r"[.+-]", x)[0] == s["id"]]
        if z: s["snap"] = z
    def cut(x):      # tables that still name the black shot at the end: the film is over there
        return shots[-1]["id"] + ".end" if isinstance(x, str) and re.split(r"[.+-]", x)[0] == "end" else x
    G = [dict(g) for g in getattr(K, "GRAPHICS", []) if "headline" not in os.path.basename(g["file"])]      # the headline is drawn by the kit now
    d = dict(episode=ep, id=n_, title=K.TITLE, fps=FPS, size=[1080, 1920], target_seconds=41.0, max_seconds=47.0, loudness=dict(lufs=-14.0, true_peak=-1.5), open_loop=K.LOOP, props=K.PROPS, shots=shots, vo_lines=[dict(Q[l[0]], at=at[l[0]]) for l in K.LINES], sfx=[dict(q, **({"until": cut(q["until"])} if "until" in q else {})) for q in K.SFX if not q["at"].startswith("end")], music=[dict(q, until=cut(q["until"])) for q in getattr(K, "MUSIC", [])], room_sound=getattr(K, "ROOM_SOUND", False),
        twist=getattr(K, "TWIST", "i1"), bed=getattr(K, "BED", {}), easter_egg=getattr(K, "EGG", None), relief=[b[4][0][0] for b in K.BEATS if "relief" in b[0].lower()], music_mute_windows=getattr(K, "MUTE", []), hud_states=[dict(h, **{"to": cut(h["to"])}) for h in K.HUD if not h["from"].startswith("end")], graphics=G, headline=K.HEADLINE, captions=dict(fixed=[]))
    F = d["captions"]["fixed"]
    for i, a, b, k, end, col, start, mid in K.CAPS:      # line, first text, second text, word where the second starts, end, colour, word where the first starts, end of the first
        c = {"color": col} if col else {}; k_ = f"{i}:{k}-0.04"
        F.extend([dict(line=i, text=a, **{"from": f"{i}:{start}-0.04" if start else f"{i}.start-0.03", "to": mid or k_}, **c), dict(line=i, text=b, **{"from": k_, "to": cut(end)}, **c)])
    for i, tx, w0, to, col in getattr(K, "MORE", []): F.append(dict(line=i, text=tx, **{"from": f"{i}:{w0}-0.04" if w0 else f"{i}.start-0.03", "to": cut(to)}, **({"color": col} if col else {})))      # further spoken words, so that the film reads without sound: line, text, word where it starts, end, colour
    F.sort(key=lambda q: q["line"])
    M.dump(f"{R}/config/{n_}.json", d); E = M.Episode(n_); print(f"{E.length:.2f} s"); [print(f"  {s['id']:4} {s['start']:6.2f}  {s['length']:.2f}  {s['frames']}  {s['beats']}") for s in E.shots]
