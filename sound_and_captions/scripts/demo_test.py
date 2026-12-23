"""demo_test.py WORKDIR   proves that the kit works on this computer, about a minute, no graphics card, no voices needed.
Copies the kit to WORKDIR/kit, puts humming tones in place of the voices of config/demo.json, mixes the whole sound, measures it, checks and draws the captions and boxes. The kit itself is not changed."""
import json, os, shutil, subprocess, sys
sys.dont_write_bytecode = True
if len(sys.argv) != 2: sys.exit(__doc__)
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.abspath(sys.argv[1]); C = os.path.join(WORK, "kit")
if os.path.exists(C) and not os.path.exists(os.path.join(C, "config", "demo.json")): sys.exit(f"STOP: {C} exists and is not a copy of the kit")
shutil.rmtree(C, ignore_errors=True); os.makedirs(WORK, exist_ok=True); os.environ["TMP"] = os.environ["TEMP"] = os.environ["TMPDIR"] = WORK      # the sound cache goes here too
for d in ("scripts", "templates", "config"): shutil.copytree(f"{KIT}/{d}", f"{C}/{d}")
shutil.copy2(f"{KIT}/pronunciations.json", C); [os.makedirs(f"{C}/assets/{d}") for d in ("sfx_own", "voice_cache")]
sys.path.insert(0, f"{C}/scripts/lib")
import numpy as np, manifest as M, sound_kit as K
E = M.Episode("demo", voices=False)
for l in E.d["vo_lines"]:      # a hum per word: .32 s a word, .25 s pause after a sentence
    t, W, S = .05, [], M.tokens(l["text"]); f0 = {"leo": 170, "mom": 230}.get(l["character"], 120); y = np.zeros(K._n(.1 + sum(.32 + (.25 if w[-1] in ".?!—" else 0) for w in S)))
    for w in S: n = K._n(.30); x = K.fades(K.filt(K.saw(f0 * (1 + .05 * np.sin(np.arange(n) / n * 3))), ("res", [(700, 5, 1), (1200, 7, .6), (2600, 8, .3)])), .02, .04); K.put(y, x, t, .3); W.append([w.strip(".,?!—…:"), round(t, 3), round(t + .30, 3)]); t += .32 + (.25 if w[-1] in ".?!—" else 0)
    K.save(l["wav"], K.st(y)); M.dump(l["wav"][:-4] + ".json", dict(line=l["id"], text=l["text"], lead=.05, end=W[-1][2], words=W, heard="", source="demo hum"))
run = lambda *a: subprocess.run([sys.executable, "-X", "utf8", f"{C}/scripts/{a[0]}", *a[1:]]).returncode
if run("build_audio.py", "demo"): sys.exit("FAILED: build_audio.py")
r = json.load(open(f"{C}/build/demo/audio/report.json", encoding="utf-8")); I, P = K.measure(f"{C}/build/demo/audio/mix.wav")
ok = {"loudness is -14 LUFS (within 0.5)": abs(I + 14) <= .5, "true peak at most -1 dB": P <= -1. + 1e-6, "right length": abs(r["samples"] / K.SR - E.length) < .03, "music silent where asked": all(w["music_peak"] < 1e-4 for w in r["mute_windows"]), "no voice missing": not r["missing"]}
print(f"measured again from the file: {I:.1f} LUFS, true peak {P:.1f} dB"); ok["captions and boxes follow the rules"] = run("check_captions.py", "demo", "--sheet", f"{WORK}/demo_captions.jpg") == 0
[print(f"  {'OK    ' if v else 'FAILED'}  {k}") for k, v in ok.items()]; print("listen:", f"{C}/build/demo/audio/mix.wav"); sys.exit(0 if all(ok.values()) else 1)
