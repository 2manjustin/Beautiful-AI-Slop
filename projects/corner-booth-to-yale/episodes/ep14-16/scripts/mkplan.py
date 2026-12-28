"""mkplan.py N FOLDER [ID:SECOND:ZOOM:X,Y,Z ..]   config/epN.json -> FOLDER/plan.json: frames, second at which the line starts inside the shot, beats"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]; import manifest as M
n, D = sys.argv[1], sys.argv[2]; E = M.Episode(f"ep{n}"); C = json.load(open(f"{M.ROOT}/config/ep{n}.json", encoding="utf-8")); B = {}; S = {s["id"]: s for s in E.shots}; line = {}; beat = {}
for l in C["vo_lines"]: first, d = re.fullmatch(r"(\w+)([+-][\d.]+)", l["at"]).groups(); b = S[first]["beat"]; line[b] = S[first]["start"] + float(d)
for s in E.shots:
    if s["id"] == "end": continue
    B[s["id"]] = [s["frames"], round(line[s["beat"]] - s["start"], 4), dict(s["beats"])]
json.dump(dict(fps=C["fps"], shots=B), open(D + "/plan.json", "w"), indent=0); print(len(B), "shots")
