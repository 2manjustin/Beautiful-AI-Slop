"""install.py WORK_FOLDER   puts the finish kit into the work folder of an episode (the folder with scripts/, config/, assets/). Episode 11 and later.
Tables (mk_epNN.py), own sounds (sounds*.py), voices and pictures stay. A tool that would be replaced is kept once as scripts/before_finish/NAME."""
import os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(H, "..", "pipeline", "lib"); KEEP = ("sound_kit.py", "fx3.py", "fx4.py", "words.py")
def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True); new = open(src, "rb").read()
    if os.path.exists(dst):
        old = open(dst, "rb").read()
        if old == new: return 0
        k = os.path.join(T, "scripts", "before_finish", os.path.basename(dst)); os.makedirs(os.path.dirname(k), exist_ok=True)
        if not os.path.exists(k): open(k, "wb").write(old)
    shutil.copyfile(src, dst); return 1
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    T = sys.argv[1]; n = 0
    if not os.path.isdir(LIB): sys.exit("STOP: studio/pipeline/lib is missing. Run install.py from a full copy of the repository, not from the finish folder alone")
    for d, sub in ((H + "/scripts", "scripts"), (H + "/scripts/lib", "scripts/lib"), (H + "/fonts", "fonts"), (H + "/rooms", "assets/rooms")): n += sum(put(os.path.join(d, f), os.path.join(T, sub, f)) for f in sorted(os.listdir(d)) if f.endswith((".py", ".otf", ".ogg")))
    n += sum(put(os.path.join(LIB, f), os.path.join(T, "scripts/lib", f)) for f in KEEP); n += put(H + "/pronunciations.json", T + "/pronunciations.json") + put(H + "/voice_settings.json", T + "/voice_settings.json"); os.makedirs(T + "/assets/sfx_own", exist_ok=True); os.makedirs(T + "/assets/voice_cache", exist_ok=True)
    S = os.path.join(H, "..", "..", "projects", "corner-booth-to-yale", "sounds")      # sounds of the series: only the ones this folder does not have yet
    for f in sorted(os.listdir(S)) if os.path.isdir(S) else []:
        if f.endswith(".wav") and not os.path.exists(f"{T}/assets/sfx_own/{f}"): shutil.copyfile(os.path.join(S, f), f"{T}/assets/sfx_own/{f}"); n += 1
    import json; f = T + "/templates/sfx.json"; new = json.load(open(H + "/templates/sfx.json", encoding="utf-8")); old = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}; os.makedirs(T + "/templates", exist_ok=True); json.dump({**old, **new}, open(f, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{n} files new or changed in {T}. How to go on: studio/finish/README.md")
