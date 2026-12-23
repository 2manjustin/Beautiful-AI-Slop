"""set_words.py CLIP words.json [write] : puts measured word times into cues.json.  words.json = [["Wait", 0.21, 0.40], ...], seconds from the CLIP's start (24 fps), every word of the line in the script's order.
Without "write" it only checks and prints.  The old cues.json is kept as cues_before_<clip>.json.  CUES=file: work on that file instead."""
import sys, os, json, re, shutil
H = os.path.dirname(os.path.abspath(__file__)); p = os.environ.get("CUES") or os.path.join(H, "..", "cues.json"); c, wf = sys.argv[1:3]; C = json.load(open(p, encoding="utf-8")); k = C["clips"][c]; l = k["lines"][0]; new = json.load(open(wf, encoding="utf-8")); n = lambda w: re.sub(r"[^a-z']", "", w.lower().replace("\u2019", "'")).strip("'")
old = [q[0] for q in l["words"]]; bad = []
if [n(q[0]) for q in new] != [n(w) for w in old]: bad.append(f"words differ from the script: needs {old}")
bad += [f"bad times at {q}" for q in new if not 0 <= q[1] < q[2]] + [f"{b} starts before {a} ends" for a, b in zip(new, new[1:]) if b[1] < a[2] - .001]
end = k["length"] + k.get("hold", 0)
if new and new[-1][2] > end - .1: bad.append(f"last word ends at {new[-1][2]}, clip is {end} s long: raise length or shorten the take")
for b in bad: print("PROBLEM", b)
if bad: sys.exit(1)
print(c, "words ok, line", new[0][1], "-", new[-1][2], "| was", l["t0"], "-", l["t1"], "| beats", k["beats"])
if sys.argv[-1] == "write": shutil.copy(p, os.path.join(os.path.dirname(p), f"cues_before_{c}.json")); l["words"] = [[w, float(q[1]), float(q[2])] for w, q in zip(old, new)]; l["t0"], l["t1"] = float(new[0][1]), float(new[-1][2]); json.dump(C, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("WRITTEN", p)
