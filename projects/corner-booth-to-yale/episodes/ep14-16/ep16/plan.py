"""length, line start and beats of every shot, written from ../config by the episode tools (plan.json)"""
import json, os, sys
_D = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/plan.json")); FPS = _D["fps"]
LIFE = os.environ.get("LIFE", "1") == "1"      # acted movement between the poses: studio/scenes/library/acting.py
def info(s): return tuple(_D["shots"][s])
if __name__ == "__main__":
    for s in sys.argv[1:] or _D["shots"]: n, o, _ = info(s); print(f"{s}:{n}:{o:.3f}")
