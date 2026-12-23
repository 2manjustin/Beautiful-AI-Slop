"""python sync_kit.py : copies the current kit modules from the helpers' folders into this one (reads there, writes only here). Not needed once the kit is merged."""
import filecmp, glob, os, re, shutil
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.dirname(H)
OWN = [('sub_base=.752', 'sub_base=.83'), ('face_low=.66', 'face_low=.74'), ('im.paste(L, (0, y), L)', 'L, y = _boxed(s, im, L, y); im.paste(L, (round((s.get("x", .5) - .5) * im.width), y), L)'), ('def overlay(', 'def _boxed(s, im, L, y):\n    """a caption with a place of its own: y = lower edge, x = middle, w = widest line (parts of the picture)"""\n    if "w" in s: keep = SAFE["sub_width"]; SAFE["sub_width"] = s["w"]; L, y = sub_layer.__wrapped__(s["text"], im.width, im.height, s.get("color", "#FFFFFF"), s.get("who")); SAFE["sub_width"] = keep\n    return L, y + (round((s["y"] - SAFE["sub_base"]) * im.height) if "y" in s else 0)\n\n\ndef overlay(')]
def own(t):
    """the studio's own changes to finish_kit: where captions sit"""
    for x, y in OWN: t = t if y in t else t.replace(x, y)
    return t
for d, names in {"N": ("figure_e", "newhair", "hairshell", "texb", "hair_black/hair", "hair_grey/hair"), "S1": ("set_*",), "S2": ("cast_*",), "S3": ("cam_kit", "finish_kit"), "S6": ("places_*",), "S4": ("props_*", "act_kit"), "S7": ("sound_*", "music_*", "sfx_*"), "N_mo": ("move_kit", "speech", "teafx", "lipsync", "phonevoice")}.items():
    for n in names:
        for sub in ("", "skill/scripts/"):
            for a in glob.glob(f"{L}/{d}/{sub}{n}.py"):
                b = f"{H}/{sub}{os.path.dirname(n) + '/' if '/' in n else ''}{os.path.basename(a)}"
                if os.path.basename(a) == "finish_kit.py" and os.path.exists(b) and own(open(a, encoding="utf-8").read()) == open(b, encoding="utf-8").read(): continue
                if os.path.basename(a) == "cast_faces.py" and os.path.exists(f"{L}/N2/deliver/cast_faces.py"): continue      # the newer one follows below
                if "coplanar" in a or os.path.basename(a) == "props_a.py" or os.path.exists(b) and filecmp.cmp(a, b, False): continue
                try: compile(open(a, encoding="utf-8").read(), a, "exec")
                except SyntaxError as e: print("skipped, being edited:", a, e); continue
                shutil.copyfile(a, b); print("copied", d, os.path.basename(a))
# captions: always one line, in one place just above the app's bar, so they stay clear of hands and props (difference from S3's file)
fk = f"{H}/finish_kit.py"; s = open(fk, encoding="utf-8").read(); s2 = own(s)
if s2 != s: open(fk, "w", encoding="utf-8").write(s2)
for w, sub, pat in (("S2", "skill/scripts/cast_cache", "*"), ("S2", "skill/assets/texb", "*"), ("N", "skill/assets/texb", "face_*"), ("N", "skill/assets/texb", "knit_*"), ("N", "skill/assets/texb", "rib_*"), ("N2/w/s5copy", "skill/scripts", "facepaint.py"), ("N2", "deliver", "cast_faces.py")):      # ready-made hair shapes and cloth pictures of the cast, then the original five's newest faces
    sub != "deliver" and os.makedirs(f"{H}/{sub}", exist_ok=True)
    for a in glob.glob(f"{L}/{w}/{sub}/{pat}"):
        b = f"{H}/{'skill/scripts' if sub == 'deliver' else sub}/{os.path.basename(a)}"
        if w == "S2" and re.match(r"(face_(TEEN|MOM|GIRL|GRANDMA|GRANDPA)_|knit_|rib_)", os.path.basename(a)) and os.path.exists(f"{L}/N/{sub}/{os.path.basename(a)}"): continue
        if os.path.isfile(a) and not (os.path.exists(b) and filecmp.cmp(a, b, False)): shutil.copyfile(a, b); print("copied", w, os.path.basename(a))
