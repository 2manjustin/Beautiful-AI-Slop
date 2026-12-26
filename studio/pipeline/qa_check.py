"""qa_check.py EP [--before-final] [--file VIDEO]   automatic check before publishing. FAIL stops the final, WARN does not. Result also in build/SERIES/EP/qa.json
Measures; it cannot judge whether a joke is funny or a voice sounds natural."""
import os, sys, subprocess, re
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib"); import machine, manifest as M; from manifest import ROOT, J, dump
machine.activate()
import finish_kit as K; from render_episode import caption_layer, pictures
def silent_gap(x, sr, most=3.0, floor=-50):
    """longest stretch in which the whole mix stays below floor dB"""
    import numpy as np; h = sr // 20; e = np.sqrt(np.mean(x[:len(x) // h * h].reshape(-1, h * x.shape[1]) ** 2, 1)); best = run = at = 0
    for i, v in enumerate(e): run = run + 1 if v < 10 ** (floor / 20) else 0; best, at = (run, i + 1 - run) if run > best else (best, at)
    return best / 20 <= most, f"no silent gap over {most:.0f} s", f"longest {best / 20:.2f} s at {at / 20:.1f} s"
def main(ep, before, video):
    E = M.Episode(ep); D = E.d; R = []; add = lambda ok, what, info="", hard=True: R.append(("OK" if ok else "FAIL" if hard else "WARN", what, info)); W, Ht = E.d["size"]; cuts = [c["start"] for c in E.shots[1:]]
    add(E.length <= D["max_seconds"] + 1e-6, "length", f"{E.length:.2f} s of at most {D['max_seconds']:.1f}")
    n = [c for c in cuts if c <= 3.0 + 1e-6]; add(len(n) >= 2, "two cuts in the first 3 s", f"cuts at {', '.join(f'{c:.2f}' for c in cuts[:3])} s", False)
    long = [(c["id"], round(min(c["length"], 10 - c["start"]), 2)) for c in E.shots if c["start"] < 10 and min(c["length"], 10 - c["start"]) > 2.5 + 1e-6 and not c.get("cuts_inside")]; add(not long, "new picture every 2.5 s in the first 10 s", str(long or ""), False)
    o = D.get("open_loop") or {}
    if o: a, m, z = E.t(o["opens"]), E.t(o["second_loop"]), E.t(o["answered"]); add(a <= 3, "opening question in the first 3 s", f"{a:.1f} s"); add(z >= E.length * .55, "answer not too early", f"answered at {z:.1f} s = {z / E.length:.0%} of the film (goal: final third)", z < E.length * .4); add(15 <= m <= 25, "second question around 20 s", f"{m:.1f} s", False)
    else: add(False, "open loop described", "open_loop is missing in the settings file")
    for p in D.get("props", []): a, z = E.t(p["planted"]), E.t(p["returns"]); add(a <= 6 and z >= E.length * .66, f"prop comes back: {p['name']}", f"{a:.1f} s -> {z:.1f} s", False)
    spoken = sorted((l for l in E.d["vo_lines"] if l["words"]), key=lambda l: l["start"])
    for l in spoken: l["end"] > E.length + .02 and add(False, "every line ends before the film ends", f"line {l['id']} ends at {l['end']:.2f} s, the film at {E.length:.2f} s")
    for k, l in enumerate(spoken):
        for m in spoken[k + 1:]:
            if l["end"] - m["start"] > .05: add(False, "lines do not talk over each other", f"{l['id']} and {m['id']} overlap by {min(l['end'], m['end']) - m['start']:.2f} s", l["character"] == m["character"])
    reg = J(ROOT + "/templates/sfx.json"); miss = sorted({s["sound"] for s in D["sfx"]} - set(reg) - {f[:-4] for f in M.own_sounds(E.project)}); add(not miss, "all sounds exist", " ".join(miss))
    add(not E.missing, "all voices exist", " ".join(E.missing)); mix = E.build + "/audio/mix.wav"; rep = E.build + "/audio/report.json"
    if os.path.exists(rep) and os.path.exists(mix):
        import sound_kit as S; I, P = S.measure(mix); r = J(rep); add(P <= -1.0 + 1e-6, "no clipping", f"true peak {P:.1f} dBTP"); add(abs(I + 14) <= 1, "loudness", f"{I:.1f} LUFS", False); add(abs(r["samples"] / 48000 - E.length) < .03, "sound as long as the picture", f"{r['samples'] / 48000:.2f} / {E.length:.2f} s"); [add(w["music_peak"] < 1e-4, f"music silent before: {w['why'] or w['before']}", f"{w['t']:.2f} s") for w in r["mute_windows"]]; add(not r["clicks"], "no clicks in the voices", f"{r['clicks']}", False); add(*silent_gap(S.load(mix), S.SR))
    else: add(False, "sound made", "run build_audio.py first")
    Z = {k: v for k, v in M.merged("safe_zones", E.project).items() if k != "_"}; hit = lambda b, z: min(b[2], z[2]) - max(b[0], z[0]) > .002 and min(b[3], z[3]) - max(b[1], z[1]) > .002; C = E.captions(); B = []
    for q in C:
        L, x, y = caption_layer(q, W, Ht); b = L.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox(); b = ((x + b[0]) / W, (y + b[1]) / Ht, (x + b[2]) / W, (y + b[3]) / Ht); B.append((q["t0"], q["t1"], b, "caption: " + q["text"])); z = [k for k, v in Z.items() if hit(b, v)]; z and add(False, "caption free of the app's buttons", f"{q['text']} <- {', '.join(z)}")
        if q["t1"] - q["t0"] < .45: add(False, "caption long enough to read", f"{q['text']} {q['t1'] - q['t0']:.2f} s", False)
    for p in E.hud():
        L, g = K.panel_at(p, p["t0"] + .3, W, Ht); x, y = K._spot(p, L, g, W, Ht); b = ((x + g) / W, (y + g) / Ht, (x + L.width - g) / W, (y + L.height - g) / Ht); z = [k for k, v in Z.items() if hit(b, v)]; z and add(False, "HUD free of the app's buttons", f"{p['title']} <- {', '.join(z)}"); [add(False, "HUD and caption apart", f"{p['title']} / {n}") for a0, a1, bb, n in B if min(a1, p["t1"]) - max(a0, p["t0"]) > .02 and hit(b, bb)]
    if not any("buttons" in r[1] for r in R): add(True, "captions and HUD inside the safe zones", f"{len(C)} captions, {len(E.hud())} panels")
    kinds = {c["id"]: pictures(c, False)[1] for c in E.shots}; open_ = [k for k, v in kinds.items() if not v.startswith("final")]; add(not open_, "all pictures finished", f"{len(kinds) - len(open_)} of {len(kinds)}; open: {' '.join(open_)}" if open_ else "", before or bool(video))
    unchecked = [c["id"] for c in E.shots if kinds[c["id"]].startswith("final") and not os.path.exists(os.path.dirname(c["pictures"]["final"]) + "/check.json")]; add(not unchecked, "finished pictures have a passed check.json", " ".join(unchecked), False)
    fam = " ".join(K.font(40).getname()); add(fam.startswith("Segoe UI"), "approved caption font", fam, False)
    if video:
        w_, h_, r_, a_ = (subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",") + [""] * 4)[:4]; u, v = map(int, (a_ or "0/1").split("/")); add([w_, h_, r_] == [str(W), str(Ht), f"{E.fps}/1"] and abs(u / max(v, 1) - E.fps) < .05, "size and picture rate of the file", f"{w_}x{h_}, {u / max(v, 1):.2f} per second")      # the shots are joined with times rounded to 1 ms, so the average is 24.0x
        q = lambda *a: subprocess.run(a, capture_output=True, text=True); s = q("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_frames", "-of", "csv=p=0", video).stdout.strip(); add(s.endswith(f",{E.frames}"), "every frame in the file", s); e = q("ffmpeg", "-v", "info", "-nostdin", "-i", video, "-vf", "blackdetect=d=0.04:pix_th=0.05", "-af", "ebur128=peak=true", "-f", "null", "-").stderr; add("black_start" not in e, "no black pictures", " ".join(re.findall(r"black_start:[\d.]+", e))); P = float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1]); add(P <= -.5, "finished file does not clip", f"true peak {P:.1f} dBTP")
    for s, w, i in R: print(f"  {s:4}  {w}" + (f": {i}" if i else ""))
    F = sum(r[0] == "FAIL" for r in R); Wn = sum(r[0] == "WARN" for r in R); dump(E.build + "/qa.json", [dict(result=a, check=b, info=c) for a, b, c in R]); print(f"CHECK {ep}: {'FAIL' if F else 'OK'}, {F} faults, {Wn} warnings"); return 1 if F else 0
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    sys.exit(main(a[0], "--before-final" in a, a[a.index("--file") + 1] if "--file" in a else None))
