"""fin.py RAWDIR OUTDIR TRACK MOOD : S3's grade and hard check"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import finish_kit as FK
if __name__ == "__main__":
    r, o, t, m = sys.argv[1:5]; pn = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else []; FK.finish(r, o, look=m, fps=24, track=t, panels=pn, formats=("full",), workers=3); q = FK.check(o + "/full", track=t, mood=m, fps=24, panels=pn, workers=3, sheet=o + "/qc.jpg")
    print("CHECK ok", q["ok"], "floor", q.get("floor")); d = {}
    for p in q["problems"]: d.setdefault((p["what"], p["hard"]), []).append((p["frame"], p["value"], p["limit"]))
    for k, v in d.items(): print(" ", "HARD" if k[1] else "soft", k[0], len(v), "frames, e.g.", v[:3])
