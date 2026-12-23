"""parts3b.py : shots made from two or more builds. Each further build is a folder SHOT_CODE beside the shot, rendered by the same service (parts.json); skip.json = frames not wanted from a build.
  EP=ep03 TRY=1 parts3b.py add SHOT FOLDER RANGES "note"    RANGES like 1-17,37-74 (the build's own frame numbers)
  EP=ep03 parts3b.py join SHOT CODE:RANGES[@SHIFT] ...      RANGES = shot frames, own frame + SHIFT = shot frame; when every frame is there. Then: final3.py finish SHOT"""
import sys, os, shutil, time
import final3 as X
rng = lambda r: [f for q in r.split(",") for f in range(int(q.split("-")[0]), int(q.split("-")[-1]) + 1)]
def ready(c, code):
    k = f"{c}_{code}"; d = f"{X.H}/{k}"; s = X.J(d + "/release.json"); m = X.J(f"{X.H}/{c}/release.json"); assert s and s["code"] == code and all(s[q] == m[q] for q in ("frames", "grade_code", "look")), "the builds do not fit together"; return k, d, s, m
def add(c, src, r, note):
    """TRY=1; r = the build's own frames that are wanted. The main service renders them as shot SHOT_CODE"""
    assert X.R == X.H + "/_try" and not os.path.exists(f"{X.R}/{c}"), "needs TRY=1 and no older _try/" + c; X.release(c, src, note); s = X.J(f"{X.R}/{c}/release.json"); k = f"{c}_{s['code']}"; X.save(f"{X.R}/{c}/skip.json", [f for f in range(1, s["frames"] + 1) if f not in rng(r)]); os.rename(f"{X.R}/{c}", f"{X.H}/{k}"); X.save(X.H + "/parts.json", X.J(X.H + "/parts.json", []) + [k])
def join(c, *parts):
    g = f"{X.H}/{c}"; m = X.J(g + "/release.json"); K = [(p.split(":")[0], rng(p.split(":")[1].split("@")[0]), int((p.split("@") + ["0"])[1])) for p in parts]; A = sorted(f for _, F, _ in K for f in F); assert A == sorted(X.J(g + "/skip.json", [])), "the parts are not exactly the frames in skip.json"
    miss = [f for f in range(1, m["frames"] + 1) if f not in A and not X.good(f"{g}/final_raw/{f:04d}.png")] + [(q, f) for q, F, o in K for f in F if not X.good(f"{X.H}/{c}_{q}/final_raw/{f - o:04d}.png")]; assert not miss, ("missing", miss)
    by = X.J(g + "/by.json", {}); m.setdefault("swapped", {})
    for q, F, o in K:
        k, d, s, _ = ready(c, q); b = X.J(d + "/by.json", {})
        for f in F: shutil.copyfile(f"{d}/final_raw/{f - o:04d}.png", f"{g}/final_raw/{f:04d}.part"); os.replace(f"{g}/final_raw/{f:04d}.part", f"{g}/final_raw/{f:04d}.png"); by[str(f)] = b[str(f - o)]; m["swapped"][str(f)] = q
    X.save(g + "/by.json", by); X.save(g + "/release.json", m); print("JOINED", c, *parts)
if __name__ == "__main__": {"add": add, "join": join}[sys.argv[1]](*sys.argv[2:])
