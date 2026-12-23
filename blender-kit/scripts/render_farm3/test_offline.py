"""checks farm3.py without touching any computer: every ssh/scp command is caught"""
import json, os, shutil, contextlib, farm3 as W
calls = []; T = W.C + "/_dry/offline"; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/shot/pack"); S = W.settings()
fake = json.loads(json.dumps(S)); fake["Mac2"].update(enabled=True, address="tester@<REDACTED:MAC_ADDRESS>"); W.settings = lambda: fake; locks = []
@contextlib.contextmanager
def lock(p, m): locks.append(p); yield
W.A.locked = lock
def cmd(c, t=None):
    calls.append(c); a = " ".join(c)
    if c[0].endswith("scp.exe") and "final_raw" in a: os.makedirs(T + "/shot/final_raw", exist_ok=True); [open(f"{T}/shot/final_raw/{f:04d}.png", "w").close() for f in (1, 2)]
    return 0, ["FARM aaaaaaaaaa done 2 frames, 14.20s per frame"] if "worker.py --" in a else []
W.A.cmd = cmd; j = lambda: dict(shot=T + "/shot", name="aaaaaaaaaa", label="t", out="final_raw", frames=[1, 2], res=[1080, 1920], spp=48, camera="moving")
print("usable", W.usable()); spf = W.one("Mac2", j(), T + "/tmp"); txt = [" ".join(c) for c in calls]; print(*txt, sep="\n"); old = W.A.CF["mac"]
assert spf == 14.2 and all("tester@<REDACTED:MAC_ADDRESS>" in x for x in txt) and not any(old in x for x in txt) and locks == [W.L4 + "/mac2.lock"]
shutil.rmtree(T + "/shot/final_raw"); calls.clear(); locks.clear(); W.one("Mac", j(), T + "/tmp"); assert all(old in " ".join(c) for c in calls) and locks == [W.A.CF["mac_lock"]]
for bad in ("x; rm -rf ~@h", "a@b c"):
    fake["Mac2"]["address"] = bad; n = len(calls); W.A.missing = lambda j: [1]; W.one("Mac2", j(), T + "/tmp"); assert len(calls) == n
print("OFFLINE TEST OK | real settings usable:", [w for w, x in S.items() if isinstance(x, dict) and x.get("enabled")])
