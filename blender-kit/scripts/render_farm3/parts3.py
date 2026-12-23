"""parts3.py : frames of a shot that come from a second, repaired build (Episodes 3 and 4). The main service (final3.py serve) keeps them out through SHOT/skip.json, so it stays the only writer of the shot's own notes.
  EP=ep03 TRY=1 parts3.py render SHOT CODE PC|Mac     renders the frames in SHOT/skip.json from the build released in _try/SHOT
  EP=ep03 TRY=1 parts3.py join SHOT CODE              only when all frames of both builds are there: copies them in, notes their code in release.json "swapped" and by.json; then: final3.py finish SHOT"""
import sys, os, shutil, time
import final3 as X
def frames(c): return X.J(f"{X.H}/{c}/skip.json", [])
def ready(c, code):
    d = f"{X.H}/_try/{c}"; s = X.J(d + "/release.json"); m = X.J(f"{X.H}/{c}/release.json"); assert os.environ.get("TRY") and X.R == X.H + "/_try", "needs TRY=1"
    assert s["code"] == code and s["frames"] == m["frames"] and s["grade_code"] == m["grade_code"] and s["look"] == m["look"], "the two builds do not fit together"; return d, s, m
def render(c, code, w):
    d, s, m = ready(c, code); F = frames(c); bad = 0; os.makedirs(d + "/final_raw", exist_ok=True); X.save(d + "/raw_code.json", code)
    while bad < 3 and not os.path.exists(d + "/HOLD"):
        O = [f for f in F if not X.good(f"{d}/final_raw/{f:04d}.png")]
        if not O: break
        if w == "PC" and X.tests_wait(): time.sleep(4); continue
        B = O[:X.step(w)]
        try: miss, _ = X.part(w, c, s, B, "final_raw")
        except X.Back: continue
        by = X.J(d + "/by.json", {}); by.update({str(f): w for f in B if f not in miss}); X.save(d + "/by.json", by); bad = bad + 1 if miss else 0; print(time.strftime("%H:%M:%S"), c, w, B[0], "-", B[-1], f"missing {miss}" if miss else "ok", flush=True)
        if w != "PC": time.sleep(6)
    print("PARTS ENDED", c, "missing", [f for f in F if not X.good(f"{d}/final_raw/{f:04d}.png")], flush=True)
def join(c, code):
    d, s, m = ready(c, code); F = frames(c); g = f"{X.H}/{c}"; rest = [f for f in range(1, m["frames"] + 1) if f not in F]
    a = [f for f in F if not X.good(f"{d}/final_raw/{f:04d}.png")]; b = [f for f in rest if not X.good(f"{g}/final_raw/{f:04d}.png")]; assert not a and not b, ("missing", a, b)
    for f in F: shutil.copyfile(f"{d}/final_raw/{f:04d}.png", f"{g}/final_raw/{f:04d}.part"); os.replace(f"{g}/final_raw/{f:04d}.part", f"{g}/final_raw/{f:04d}.png")
    by = X.J(g + "/by.json", {}); by.update({k: v for k, v in X.J(d + "/by.json", {}).items() if int(k) in F}); X.save(g + "/by.json", by); m.setdefault("swapped", {}).update({str(f): code for f in F}); X.save(g + "/release.json", m); print("JOINED", c, F[0], "-", F[-1], "from", code)
if __name__ == "__main__": {"render": render, "join": join}[sys.argv[1]](*sys.argv[2:])
