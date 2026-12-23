"""look.py : THE one place for light and grade of all Episode 2 shots.  ../look.json {"look": "approved"} picks it (or the environment variable LOOK).
LOOKS[name] = dict(scene=function(sc, shot, FIG, PROP) or None, grade=name of the grade the finals tool should use).  scene runs once after the approved room, light and camera stand and before anything moves; it may change lamps, world, materials, view settings, never poses or timing.
"approved" changes nothing. A new look = one more entry here; then rebuild (motion/go.sh)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
def _beauty(sc, shot):
    """the richer look (BEAUTY/beauty.py + dress.py, grade BEAUTY/post.py): works on the finished shot"""
    import sys; B = os.path.dirname(H) + "/BEAUTY"; B in sys.path or sys.path.append(B); import beauty; beauty.finish(sc, shot)
LOOKS = {"approved": dict(scene=None, grade="grade_a"), "beauty": dict(scene=None, finish=_beauty, grade="post:look")}
def name(): return os.environ.get("LOOK") or json.load(open(H + "/look.json"))["look"]
def apply(sc, shot, FIG, PROP):
    n = name(); L = LOOKS[n]
    if L["scene"]: L["scene"](sc, shot, FIG, PROP)
    return n
def finish(sc, shot):
    """runs once on the finished shot, just before the contact check and saving"""
    g = LOOKS[name()].get("finish")
    if g: g(sc, shot)
