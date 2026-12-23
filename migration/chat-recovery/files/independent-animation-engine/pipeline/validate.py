"""Scene definition validation (dependency-free). Returns a list of human-readable errors."""
import json, os

REQUIRED = ["scene_id", "episode_id", "duration_s", "characters", "shots"]


def scene(s, root):
    from pipeline import audio  # noqa
    E = []
    for k in REQUIRED:
        if k not in s: E.append(f"missing '{k}'")
    if E: return E
    canon = json.load(open(os.path.join(root, "canon", "characters.json")))["characters"]
    motions = json.load(open(os.path.join(root, "animations", "library.json")))["motions"]
    exprs = json.load(open(os.path.join(root, "assets", "characters", "CHAR_01", "face", "atlas_index.json")))["upper"]
    cams = json.load(open(os.path.join(root, "cameras", "presets.json")))
    lights = json.load(open(os.path.join(root, "lighting", "presets.json")))
    ids = [c["id"] for c in s["characters"]]
    for c in s["characters"]:
        if c["id"] not in canon: E.append(f"unknown character {c['id']} (only canon IDs are allowed)")
        if c.get("expression", "neutral") not in exprs: E.append(f"{c['id']}: unknown expression {c.get('expression')}")
    if len(set(ids)) != len(ids): E.append("a character appears twice")
    env = s.get("environment")
    if env:
        lay = os.path.join(root, "assets", "environments", env, "layout.json")
        if not os.path.exists(lay): E.append(f"unknown environment {env}")
        else:
            L = json.load(open(lay))
            for c in s["characters"]:
                if "mark" in c and c["mark"] not in L["marks"]: E.append(f"{c['id']}: unknown mark {c['mark']}")
    if s.get("lighting", "warm_restaurant") not in lights["lighting"]: E.append(f"unknown lighting preset {s.get('lighting')}")
    for i, ev in enumerate(s.get("performance", [])):
        if ev.get("char") not in ids: E.append(f"performance[{i}]: character {ev.get('char')} not in scene")
        if "motion" in ev and ev["motion"] not in motions: E.append(f"performance[{i}]: unknown motion {ev['motion']}")
        for k in ("face", "expression"):
            if k in ev and ev[k] not in exprs: E.append(f"performance[{i}]: unknown expression {ev[k]}")
        if ev.get("t", 0) > s["duration_s"]: E.append(f"performance[{i}]: t beyond scene duration")
    t = 0
    for sh in s["shots"]:
        if abs(sh["start_s"] - t) > 1e-6: E.append(f"shot {sh['id']}: starts at {sh['start_s']} but previous ended at {t} (gaps/overlaps not allowed)")
        t = sh["end_s"]; cam = sh.get("camera", {})
        if "preset" in cam and cam["preset"] not in cams["presets"]: E.append(f"shot {sh['id']}: unknown camera preset {cam['preset']}")
        if cam.get("move", "static") not in cams["moves"]: E.append(f"shot {sh['id']}: unknown move {cam.get('move')}")
    if abs(t - s["duration_s"]) > 1e-6: E.append(f"shots end at {t}s but duration_s is {s['duration_s']}")
    for d in s.get("dialogue", []):
        if d["char"] not in ids: E.append(f"dialogue by {d['char']} who is not in the scene")
    return E


if __name__ == "__main__":
    import sys
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
    errs = scene(json.load(open(sys.argv[1])), ROOT)
    for e in errs: print("INVALID:", e)
    print("VALID" if not errs else f"{len(errs)} problem(s)"); sys.exit(2 if errs else 0)
