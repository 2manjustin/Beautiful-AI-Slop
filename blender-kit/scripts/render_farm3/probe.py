"""probe.py set SHOT 12,40 : only these frames of a shot are rendered at first (coordinator's rule 22:56: riskiest arm frames first)
   probe.py go SHOT        : seen at full size and good -> the rest of the shot starts
   probe.py show"""
import json, os, sys, glob
F = f"D:/AI slop for claude/render_work/swarm/look4/E{os.environ.get('EP','ep03')[3]}_v3/finals"
J = lambda p, d=None: json.load(open(p)) if os.path.exists(p) else d
def W(p, x): json.dump(x, open(p + ".new", "w")); os.replace(p + ".new", p)
a = sys.argv[1]
if a == "show":
    for p in sorted(glob.glob(F + "/*/probe.json")): d = os.path.dirname(p); P = J(p); print(os.path.basename(d), "waits after", P["frames"], "| rendered:", [f for f in P["frames"] if os.path.exists(f"{d}/final_raw/{f:04d}.png")])
else:
    d = f"{F}/{sys.argv[2]}"; p = d + "/probe.json"
    if a == "set":
        n = J(d + "/release.json")["frames"]; old = J(p, {}).get("skip", J(d + "/skip.json", [])); fr = [int(x) for x in sys.argv[3].split(",")]
        assert all(1 <= f <= n and f not in old for f in fr), "frame not wanted from this build"
        W(p, dict(frames=fr, skip=old)); W(d + "/skip.json", [f for f in range(1, n + 1) if f not in fr]); print(sys.argv[2], "first only", fr)
    if a == "go":
        P = J(p); W(d + "/skip.json", P["skip"]); os.replace(p, d + "/probe_seen.json"); print(sys.argv[2], "rest released, still left out:", len(P["skip"]))
