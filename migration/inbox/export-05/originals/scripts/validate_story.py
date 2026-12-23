import json, math, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "scripts"))
from generate_clips import sanitize_prompt  # noqa: E402

BANNED = ["blocky", "yale", "ivy league", "student", "high school", "classmate", "textbook",
          "pennant", "minecraft", "roblox", "lego"]
SFX = {p.name for p in (ROOT / "assets" / "sfx").glob("*.wav")}
kfs = json.loads((ROOT / "config" / "keyframes.json").read_text(encoding="utf-8"))["keyframes"]
KF = {k["name"]: k for k in kfs}
errs = []
for k in kfs:
    if not (k["source"].startswith("ref_") or k["source"] in KF):
        errs.append(f"{k['name']} bad source")
    if not k["used_by"]:
        errs.append(f"{k['name']} unused")
all_ids = set()
for n in range(1, 5):
    ep = json.loads((ROOT / "config" / f"part{n}.json").read_text(encoding="utf-8"))
    print(f"== Part {n}: {ep['title']}")
    prev_end = 0.0
    for c in ep["clips"]:
        cid = c["id"]; all_ids.add(cid)
        a, b = map(float, c["time_range"].rstrip("s").split("-"))
        if abs(a - prev_end) > 1e-6: errs.append(f"{cid} gap")
        prev_end = b
        words = len(re.findall(r"[A-Za-z0-9']+", c["voiceover"]))
        seg = max(b - a, words / 2.8 + 0.4)
        prompts = [c["video_prompt"]] + c.get("alt_prompts", [])
        shots = len(prompts)
        need = math.ceil(seg / 4.5)
        if not c.get("source") and shots < need:
            errs.append(f"{cid}: shots {shots} < {need}")
        if len(c.get("alt_prompts", [])) != len(c.get("alt_inits", [])):
            errs.append(f"{cid} alt_inits mismatch")
        for p in prompts:
            if not p.startswith("Stylized low-poly 3D animation,"): errs.append(f"{cid} prefix")
            wc = len(p.split())
            if wc > 60: errs.append(f"{cid} prompt {wc} words")
            s = sanitize_prompt(p, ep["style_prefix"]).lower()
            for w in BANNED:
                if re.search(r"\b" + w, s) or re.search(r"\b" + w, p.lower()):
                    errs.append(f"{cid} banned '{w}'")
            if re.search(r"\bap\b", p, re.I): errs.append(f"{cid} AP")
            if s != (p + ", smooth cinematic camera motion, consistent character, high detail").lower():
                errs.append(f"{cid} sanitize changed prompt")
        for i in [c.get("init")] + c.get("alt_inits", []):
            if i and i.startswith("kf_") and i not in KF: errs.append(f"{cid} missing keyframe {i}")
            if i and i.startswith("kf_") and cid not in KF[i]["used_by"]: errs.append(f"{cid} not in used_by {i}")
        for s_ in c["sfx"]:
            if s_["file"] not in SFX: errs.append(f"{cid} sfx {s_['file']}")
            if s_["at"] > b - a: errs.append(f"{cid} sfx {s_['file']} at {s_['at']} > seg")
        h = c["hud"]
        for key in ("popup_at", "alert_at"):
            if key in h and h[key] > b - a: errs.append(f"{cid} {key} beyond seg")
        if "orders" in h and not isinstance(h["orders"], int): errs.append(f"{cid} orders")
        print(f"  {cid:7s} {c['time_range']:>11s} spk={words/2.8:4.1f}s shots={shots} need={need} "
              f"{(b-a)/shots:.2f}s/shot | {c['voiceover']}")
    print(f"  total {prev_end}s")
# non-kf inits that are clip ids must exist earlier
print("ERRORS:" if errs else "ALL OK", *errs, sep="\n  ")
sys.exit(1 if errs else 0)
