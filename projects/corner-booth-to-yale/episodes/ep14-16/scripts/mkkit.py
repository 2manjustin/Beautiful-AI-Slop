"""mkkit.py: turns one episode's table (mk_ep12.py, mk_ep13.py) into config/epNN.json. Voices keep their natural speed; the cuts follow the words."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H).replace("\\", "/"); sys.path[:0] = [H, H + "/lib"]; import manifest as M
FPS = 30; pl = lambda x: "".join(c for c in x.lower() if c.isalnum())
sx = lambda s, a, g, b="sfx", **k: dict(sound=s, at=a, gain=g, bus=b, **k); hud = lambda t, c, a, b: {"title": t, "color": c, "from": a, "to": b, "xy": [.5, .16]}
CHAR = dict(cus="other", aun="other", gpa="grandpa", yal="other", drv="other", tea="other", cru="other")
def build(ep, K):
    n_ = f"ep{ep}"; PIC = os.environ.get("EP_PICTURES", f"/tmp/e{ep}/film")
    Q = {i: dict(id=i, character=i[3:], text=t, delivery=d, voice_settings=dict(engine="Qwen3-TTS local", voice="VoiceStudio/voices/" + i[3:], language="English", speed="natural")) for i, t, d in K.LINES}; W = {}
    for i, l in Q.items(): v = M.J(f"{R}/assets/voice_cache/{M.voice_key(l)}.json"); W[i] = [(w, a - v["lead"], b - v["lead"]) for w, a, b in v["words"]], v["end"] - v["lead"]
    def ix(i, k): k, n = (k.split("#") + ["1"])[:2]; return [j for j, w in enumerate(W[i][0]) if pl(w[0]) == pl(k)][int(n) - 1]
    w = lambda i, k, e=1: W[i][0][ix(i, k)][e]; shots, at, bt, st = [], {}, {}, {}
    for name, i, lead, tail, S in K.BEATS:
        n = round((lead + W[i][1] + tail) * FPS) if i else round(.5 * FPS); c = [0] + [round((lead + w(i, k) + d) * FPS) for _, k, d in S[1:]] + [n]
        if i: at[i] = f"{S[0][0]}+{lead}"
        for (s, _, _), a, b in zip(S, c, c[1:]): shots.append(dict(id=s, beat=name, frames=b - a, visual=K.VIS[s])); bt[s] = {}; st[s] = (i, a / FPS - lead if i else 0)
    T = lambda s, k, d=0, e=1: round(w(st[s][0], k, e) - st[s][1] + d, 3); L = {s["id"]: s["frames"] / FPS for s in shots}
    for s, v in K.beats(T, L).items(): bt[s] = v
    for s in shots: s.update(prompt=s["visual"], beats=bt[s["id"]], pictures=dict(final=f"{PIC}/{s['id']}/graded", tests=[f"{PIC}/{s['id']}"]))
    d = dict(episode=ep, id=n_, title=K.TITLE, fps=FPS, size=[1080, 1920], target_seconds=41.0, max_seconds=47.0, loudness=dict(lufs=-14.0, true_peak=-1.0), open_loop=K.LOOP, props=K.PROPS, shots=shots, vo_lines=[dict(Q[l[0]], at=at[l[0]]) for l in K.LINES], sfx=K.SFX, music=[],
        music_mute_windows=[dict(before="b1", seconds=99, why="no music in the hook"), dict(before=getattr(K, "TWIST", "i1"), seconds=.2, why="hard stop before the last beat")], hud_states=K.HUD, graphics=getattr(K, "GRAPHICS", []), headline=K.HEADLINE, captions=dict(style="templates/captions.json", fixed=[], overrides=[]))
    F = d["captions"]["fixed"]
    for i, a, b, k, end, col, start, mid in K.CAPS:      # line, first text, second text, word where the second starts, end, colour, word where the first starts, end of the first
        c = {"color": col} if col else {}; k_ = f"{i}:{k}-0.04"
        F.extend([dict(line=i, text=a, **{"from": f"{i}:{start}-0.04" if start else f"{i}.start-0.03", "to": mid or k_}, **c), dict(line=i, text=b, **{"from": k_, "to": end}, **c)])
    for i, tx, w0, to, col in getattr(K, "MORE", []): F.append(dict(line=i, text=tx, **{"from": f"{i}:{w0}-0.04" if w0 else f"{i}.start-0.03", "to": to}, **({"color": col} if col else {})))      # further spoken words, so that the film reads without sound: line, text, word where it starts, end, colour
    F.sort(key=lambda q: q["line"])
    import finish_kit as FK
    for q in F:
        z = 1.25
        while z > .8 and FK.font(round(.0325 * 1920 * z)).getlength(q["text"]) > .755 * 1080: z = round(z - .05, 2)
        if z < 1.25: d["captions"]["overrides"].append(dict(line=q["line"], text=[q["text"]], size=z, w=.76))
    save = lambda: json.dump(d, open(f"{R}/config/{n_}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False); save(); E = M.Episode(n_)
    for z in d["music_mute_windows"]: z["seconds"] = min(z["seconds"], int(E.t(z["before"]) * 1000) / 1000)
    save(); print(f"{E.length:.2f} s"); [print(f"  {s['id']:4} {s['start']:6.2f}  {s['length']:.2f}  {s['frames']}  {s['beats']}") for s in E.shots]
