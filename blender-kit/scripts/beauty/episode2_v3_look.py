"""look.py : THE one place for light and grade of all shots of Episode 2 V3. Same form as ../E2_v2/look.py; ../E2_v3/look.json picks the entry (or the environment variable LOOK).
"beauty_v3" = the locked look of the old version (BEAUTY/beauty.py) with the burnt shoulder and the violet patch on the booth back repaired: beauty_v3.py. Grade: BEAUTY/post.py, unchanged."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
def _v3(sc, shot):
    B = os.path.dirname(H) + "/BEAUTY"; [p in sys.path or sys.path.append(p) for p in (H, B)]; import beauty_v3; beauty_v3.finish(sc, shot)
LOOKS = {"beauty_v3": dict(scene=None, finish=_v3, grade="post:look")}
def name(): return os.environ.get("LOOK") or json.load(open(H + "/look.json"))["look"]
def apply(sc, shot, FIG, PROP):
    n = name(); L = LOOKS[n]
    if L["scene"]: L["scene"](sc, shot, FIG, PROP)
    return n
def finish(sc, shot):
    g = LOOKS[name()].get("finish")
    if g: g(sc, shot)
