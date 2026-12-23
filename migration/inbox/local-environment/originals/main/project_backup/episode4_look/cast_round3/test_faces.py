"""test_faces.py : face sheet of the Episode 4 people + does the studio's motion chain ask our painter, and are the approved customers still painted as before"""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path[:0] = [H, H + "/kit", H + "/kit/skill/scripts"]
import studio_build as SB; KT = SB.kits(); import bpy, brick_engine as E, figure_sculpt as FS, move_kit as mk, cast_kit as CK, cast_faces as CF, numpy as np
from PIL import Image; E.reset_scene((100, 100)); FS.reset(); cu = [CK.make(f"customer{i}", None, None, False, ["smile"]) for i in range(1, 6)] ; ask = lambda c, e, mo: np.asarray(mk._paint(c, "smile", 0., (0, 0), mo, 0., ((e, 1.),), 0.))
T = [(c, e, mo) for c in [f.cid for f in cu] + ["TEEN", "MOM", "GRANDPA"] for e in ("smile", "angry", "shouting", "deadpan") for mo in (None, (.5, .3, .2))]; old = [ask(*t) for t in T]
import cast_ep4 as C4
print("others changed:", sum(int((ask(*t) != o).any()) for t, o in zip(T, old)), "of", len(T)); n = 0; X = ["smile", "scroll", "angry", "shouting", "deadpan", "shock"]; F = [C4.make(p, None, False, ["smile"]) for p in C4.PEOPLE]; C = Image.new("RGB", (6 * 260, 7 * 236), (200, 150, 120))
for r, f in enumerate(F + [C4.baby()]):
    for c, e in enumerate(X if r < 6 else ["baby_calm", "baby_scream", "baby_scream_far", "blink", "shock", "smile"]): im = C4.paint(f.cid, e); n += int((ask(f.cid, e, None) != np.asarray(im)).any()); bg = Image.new("RGB", im.size, CF.hx(f.skinhex)); bg.paste(im, (0, 0), im); C.paste(bg.resize((256, 232)), (c * 260, r * 236))
C.save(H + "/out/faces.png"); print("motion chain differs from still painter:", n, "of 42")
