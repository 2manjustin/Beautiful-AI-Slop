"""grade.py new OUT.json KIND WHAT BUILDER REVIEWER : empty grade form. KIND = still, motion, final, film or sound
grade.py check FILE.json [FILE.json ...]            : is it a pass? Exit code 0 = pass, 1 = no pass
A pass needs: a reviewer who did not build it, the comparison picture named, every category filled in with 8 or more. A category that does not apply gets "n/a" and a reason in "not_scored".
A figure that differs from its reference ("off_model": true) can get at most 7 for likeness, so it is no pass. The meaning of the numbers: ../RUBRIC.md"""
import sys, os, json, time
CAT = dict(still=["likeness", "light_set", "pose", "camera", "story", "clean"], motion=["likeness", "movement", "acting", "camera", "story", "clean"], final=["likeness", "light_set", "movement", "acting", "camera", "story", "clean"], film=["likeness", "light_set", "movement", "acting", "camera", "story", "clean", "captions", "sound"], sound=["voices", "words", "mix"])
def verdict(g):
    p = []; c = CAT.get(g.get("kind"))
    if not c: return [f"unknown kind {g.get('kind')!r}"]
    b, r = (str(g.get(k) or "").strip().lower() for k in ("builder", "reviewer"))
    if not b or not r: p.append("builder and reviewer must both be named")
    elif b == r: p.append("the builder graded their own work: ask somebody else")
    if not g.get("compared_with"): p.append("compared_with is empty: name the reference picture that was open beside it")
    S = g.get("scores") or {}
    for k in c:
        v = S.get(k)
        if v == "n/a":
            if not (g.get("not_scored") or {}).get(k): p.append(f"{k}: n/a without a reason in not_scored")
        elif isinstance(v, bool) or not isinstance(v, (int, float)) or not 1 <= v <= 10: p.append(f"{k}: no score from 1 to 10")
        elif v < 8: p.append(f"{k}: {v}, under 8" + ("" if (g.get("fixes") or {}).get(k) else " (and no fix written down)"))
    if all(S.get(k) == "n/a" for k in c): p.append("nothing was scored")
    if g.get("off_model") and isinstance(S.get("likeness"), (int, float)) and S["likeness"] > 7: p.append("off_model is true: likeness can be 7 at most")
    if g.get("kind") in ("film", "sound") and not g.get("listened_by"): p.append("listened_by is empty: a person has to listen, measuring is not hearing")
    return p
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 6 and a[0] == "new" and a[2] in CAT:
        if os.path.exists(a[1]): sys.exit("this file exists already, choose another name")
        json.dump(dict(kind=a[2], what=a[3], build_code="", round=1, builder=a[4], reviewer=a[5], date=time.strftime("%Y-%m-%d"), compared_with="", off_model=False, scores={k: None for k in CAT[a[2]]}, not_scored={}, fixes={}, worst_frames=[], biggest_difference="", listened_by=""), open(a[1], "w", encoding="utf-8"), indent=1); print("FORM", a[1])
    elif len(a) > 1 and a[0] == "check":
        n = 0
        for f in a[1:]: q = verdict(json.load(open(f, encoding="utf-8"))); n += bool(q); print("GRADE", "NO PASS" if q else "PASS", f); [print("  ", x) for x in q]
        sys.exit(1 if n else 0)
    else: sys.exit(__doc__)
