"""mk_ep25b.py -> config/ep25b.json: Four Monsters, improved cut of December 30, 2026, from the pictures and voices of mk_ep25.py.
One opening idea (2 weeks to study, started now), the study guides still in plastic (wrap.py), a caption for every spoken line, "start what?" only when he says it, bigger counters."""
import os, sys
os.environ.setdefault("EP_PICTURES", "/tmp/e25b/film"); H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import mk_ep25 as B, mkkit as Z
from mkkit import hud
globals().update({k: v for k, v in vars(B).items() if k.isupper() and k not in ("B", "Z", "H")}); beats = B.beats
HEADLINE = "2 WEEKS TO STUDY. STARTED NOW."; VIS = dict(B.VIS, a1="Leo grabs his hair behind a clock (2:00 AM) on two study guides that are still wrapped in plastic; he slams the table.")
HUD = [hud("EXAM IN: 7 HOURS", "red", "b2+0.0", "b2.end"), hud("SLEEP: 0% // CAFFEINE: 400%", "red", "b3+0.0", "b3.end")] + [h for h in B.HUD if not h["title"].startswith(("EXAM IN", "SLEEP: 0%", "HEART", "CAFFEINE"))]
HUD += [hud("HEART RATE: 260 BPM ⚠", "red", "g1.crack+0.0", "i1.end"), hud("CAFFEINE: 1%", "red", "i2.drain+0.0", "i2.end"), hud("HEART RATE: 45 BPM", "cyan", "i3+0.0", "i3.end")]
NEW = {"01_leo": ("01_leo", "YOU HAD 2 WEEKS.", "YOU STARTED AT 2 AM.", "started", "a2.end", None, None, None), "04_leo": ("04_leo", "DID YOU START?", "START WHAT?", "start#2", "d4.end", None, "did", "04_leo:He-0.04")}
TAIL = {"03_leo": .12, "04_leo": .45, "05_leo": .15, "06_mom": .15, "07_leo": .45, "09_leo": .55}      # shorter gaps after a line, seconds
BEATS = [(n, i, lead, TAIL.get(i, tail), sh) for n, i, lead, tail, sh in B.BEATS]
CAPS = [NEW.get(c[0], c) for c in B.CAPS]
MORE = [m for m in B.MORE if not m[1].startswith("NOW IT'S")] + [("05_leo", "NOW 3 HOURS.", "now#2", "e2.end", None), ("05_leo", "NOW 2 HOURS.", "now#3", "e3.end", None)] + [("04_leo", "YOU TEXT YOUR FRIEND:", None, "04_leo:did-0.04", None), ("04_leo", "HE SAYS:", "He", "04_leo:start#2-0.04", None), ("09_leo", "EXACT MILLISECOND", None, "09_leo:the-0.04", None), ("09_leo", "THE TIMER STARTS…", "the", "09_leo:all-0.04", None), ("10_leo", "WHY DID I SUBMIT", "Why", "10_leo:fourteen-0.04", "yell")]
if __name__ == "__main__": Z.build("25b", sys.modules["__main__"])
